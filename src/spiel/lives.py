"""Record and replay Spieler Monkey Lives in native PICO-8."""
import hashlib
import json
import os
from pathlib import Path
import random
import subprocess
import tempfile

from .scene import DEMOS, ENGINE, EXAMPLES, cartridge, from_sources, parse

DRIVER = ENGINE.with_name("spieler-lives.lua")
PICO8 = os.getenv("PICO8_BIN", "/Applications/PICO-8.app/Contents/MacOS/pico8")
BUTTONS = ("left", "right", "up", "down", "z", "x")
MAX_TICKS = 4096
OPTIONAL_FIELDS = {"target", "verb", "item", "speaker", "choice", "saved_choice", "ambient_speaker", "notice_left"}


def lives(path):
    """Compile test-only SPIEL into button masks and end-of-tick observations."""
    routes = {}
    for life in parse([path]):
        life.require(len(life.words) == 2 and life.words[0] == "life", "expected life NAME")
        name = life.name(life.words[1])
        life.require(name not in routes and name != "monkey", "duplicate or reserved life")
        inputs, checks = [], []
        for line in life.children:
            line.require(not line.children, "unexpected block")
            match line.words:
                case ["hold" | "press", *keys, _, "ticks"] | ["tap" | "press", *keys] if keys:
                    line.require(len(set(keys)) == len(keys) and set(keys) <= set(BUTTONS),
                                 "expected distinct buttons")
                    ticks = line.number(line.words[-2], MAX_TICKS) if line.words[-1] == "ticks" else 1
                    inputs.extend([sum(1 << BUTTONS.index(k) for k in keys)] * ticks)
                    if line.words[0] != "press":
                        inputs.append(0)
                case ["wait", ticks, "ticks"]:
                    inputs.extend([0] * line.number(ticks, MAX_TICKS))
                case ["expect", *fields]:
                    line.require(inputs, "expect needs an earlier input or wait")
                    match fields:
                        case ["at", who, x, y]:
                            key = "at." + line.name(who)
                            value = ",".join(f"0x{n:04x}.0000" for n in line.point(x, y))
                        case ["absent", key] if key in OPTIONAL_FIELDS:
                            value = None
                        case ["absent", *_]:
                            line.require(False, "expected absent and an optional field")
                        case ["at", *_]:
                            line.require(False, "expected at NAME X Y")
                        case [*keys, value] if len(keys) in (1, 2):
                            key = ".".join(keys)
                        case _:
                            line.require(False, "expected field and value")
                    checks.append([len(inputs), key, value, line.where])
                case _:
                    line.require(False, "expected tap, press, hold, wait or expect")
            line.require(len(inputs) <= MAX_TICKS, "life too long")
        life.require(checks, "life needs an expectation")
        routes[name] = inputs, checks
    if not routes:
        raise ValueError(f"{path}: no lives")
    return routes


def monkey(seed, frames):
    # Keep the input stream independent of the cartridge's random draws.
    rng = random.Random(51000 + seed)
    tape = []
    while len(tape) < frames:
        mask = 1 << rng.randrange(6)
        if rng.randrange(4) == 0:
            mask |= 1 << rng.randrange(6)
        tape.extend([mask] * rng.randint(1, 6) + [0] * rng.randint(1, 4))
    return tape[:frames]


def validate_tape(seed, inputs):
    if type(seed) is not int or not 1 <= seed <= 32767:
        raise ValueError("Expected seed 1..32767")
    if (not isinstance(inputs, list) or not 1 <= len(inputs) <= MAX_TICKS
            or any(type(m) is not int or not 0 <= m < 64 for m in inputs)):
        raise ValueError("Invalid button tape")


def replay_cart(cart, seed, inputs, *, capture=False, trace=False):
    """Instrument a temporary copy for replay or budget measurement."""
    validate_tape(seed, inputs)
    code, art = cart.replace("\r\n", "\n").split("\n__gfx__\n", 1)
    setup = f'\nlocal seed,tape={seed},"{bytes(inputs).hex()}"\n'
    driver = DRIVER.read_text()
    if trace:
        dispatch = "  t.pc+=1\n"
        if code.count(dispatch) != 1:
            raise ValueError("Expected one Spieler instruction dispatch for tracing")
        code = code.replace(dispatch, "  _spiel_trace(t,op,a)\n" + dispatch)
        driver = driver.replace("-- optional trace", DRIVER.with_name("spieler-trace.lua").read_text())
    code += setup + driver
    if capture:
        code += "\n" + DRIVER.with_name("spieler-frame.lua").read_text()
    return code + "\n__gfx__\n" + art


def play(cart, seed, inputs, states, *, capture=False, steps=None):
    game = replay_cart(cart, seed, inputs, capture=capture, trace=steps is not None)
    if len(game.split("__lua__\n", 1)[1].split("\n__gfx__\n", 1)[0]) > 65535:
        raise ValueError("Test cart exceeds the PICO-8 source budget")
    with tempfile.TemporaryDirectory(prefix="spieler-life-") as tmp:
        path = Path(tmp) / "life.p8"
        path.write_text(game)
        try:
            proc = subprocess.run([PICO8, "-x", path], stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, timeout=90)
            output, failed = proc.stdout, proc.returncode != 0
        except subprocess.TimeoutExpired as exc:
            output, failed = exc.stdout or b"", True
    lines = output.decode(errors="replace").splitlines()
    for line in lines:
        if steps is not None and line.startswith("step "):
            _, tick, pc, lane, *outcome = line.split()
            steps.append([int(tick), pc, lane, *outcome])
        if line.startswith("life "):
            _, tick, buttons, *fields = line.split()
            i = len(states)
            if i >= len(inputs) or int(tick) != i + 1 or int(buttons) != inputs[i]:
                raise RuntimeError(f"Input mismatch on tick {i + 1}")
            states.append(dict(field.split("=", 1) for field in fields))
    if failed or "spieler lives complete" not in lines or len(states) != len(inputs):
        raise RuntimeError(f"Seed {seed} failed after {len(states)} ticks\n" + "\n".join(lines[-5:]))
    if capture:
        return [line[7:] for line in lines if line.startswith("pixels ")]


def validate_record(record):
    inputs, states = record["inputs"], record["states"]
    validate_tape(record["seed"], inputs)
    if (not isinstance(states, list) or len(states) > len(inputs)
            or not all(isinstance(s, dict) and "room" in s
                       and all(isinstance(v, str) for v in s.values()) for s in states)):
        raise ValueError("Invalid state trace")
    if "steps" in record or "source_map" in record:
        mapping, steps = record["source_map"], record["steps"]
        if not isinstance(mapping, dict) or not all(isinstance(v, str) for v in mapping.values()):
            raise ValueError("Invalid SPIEL source map")
        if not isinstance(steps, list):
            raise ValueError("Invalid SPIEL trace")
        previous = 0
        for tick, pc, lane, *outcome in steps:
            if (type(tick) is not int or not previous <= tick <= len(inputs)
                    or not isinstance(pc, str) or not pc.isdecimal()
                    or lane not in ("action", "background", "cutscene", "entry", "leave")
                    or outcome not in ([], ["entered"], ["skipped"])):
                raise ValueError("Invalid SPIEL instruction")
            previous = tick
    for tick, key, value, where in record["checks"]:
        if type(tick) is not int or not 1 <= tick <= len(inputs):
            raise ValueError("Invalid checkpoint tick")
        if not isinstance(key, str) or not isinstance(where, str):
            raise ValueError("Invalid checkpoint")
        if not isinstance(value, str) and not (value is None and key in OPTIONAL_FIELDS):
            raise ValueError("Invalid checkpoint")


def display_value(key, raw):
    if raw is None:
        return "-"
    if key.startswith("at."):
        # Keep the fixed-point words intact for comparisons. Show pixels to authors.
        return ",".join(f"{float.fromhex(word):.9g}" for word in raw.split(","))
    return raw


def checkpoint_errors(record):
    for tick, key, value, where in record["checks"]:
        if tick <= len(record["states"]):
            got = record["states"][tick-1].get(key)
            if got != value:
                yield (f"{where}: tick {tick} expected {key}={display_value(key, value)}, "
                       f"got {display_value(key, got)}")


def original_cart(record, path=None, demo=None):
    if path:
        return path.read_bytes().decode()
    if record["demo"] not in DEMOS:
        raise ValueError("supply the original compiled cart with --cart")
    return cartridge(demo or record["demo"], compact=record.get("compact", False))


def reproduce(cart, record, frame=None):
    """Check the whole trace or reproduce the frame at the end of a verified prefix."""
    if record["cart_sha256"] != hashlib.sha256(cart.encode()).hexdigest():
        raise ValueError("Recording belongs to a different Spieler cartridge")
    validate_record(record)
    actual = []
    if frame is not None and not 1 <= frame <= len(record["states"]):
        raise ValueError("Frame outside recorded ticks")
    steps = [] if "steps" in record else None
    rows = play(cart, record["seed"], record["inputs"][:frame], actual, capture=frame is not None, steps=steps)
    expected = record["states"][:frame]
    if len(expected) != len(actual):
        raise ValueError("Recording has an incomplete state trace")
    for tick, (before, after) in enumerate(zip(expected, actual), 1):
        if before != after:
            diff = [f"{key} expected {display_value(key, before.get(key))}, got {display_value(key, after.get(key))}"
                    for key in sorted(before.keys() | after.keys()) if before.get(key) != after.get(key)]
            raise ValueError(f"Replay diverged on tick {tick}\n" + "\n".join(diff))
    if steps is not None and steps != [s for s in record["steps"] if frame is None or s[0] <= frame]:
        raise ValueError("Replay diverged from the recorded SPIEL instructions")
    return rows


def replay(cart, record):
    reproduce(cart, record)
    for error in checkpoint_errors(record):
        raise ValueError(error)


def record_life(path, cart, demo, name, seed, inputs, checks, *, compact=False, source_map=None):
    record = dict(cart_sha256=hashlib.sha256(cart.encode()).hexdigest(), demo=demo,
                  life=name, seed=seed, inputs=inputs, checks=checks, states=[])
    if compact:
        record["compact"] = True
    if source_map is not None:
        record.update(source_map=source_map, steps=[])
    # Preserve the tape even if the first native run crashes or times out.
    with path.open("x") as out:
        json.dump(record, out)
    try:
        play(cart, seed, inputs, record["states"], steps=record.get("steps"))
    finally:
        path.write_text(json.dumps(record, sort_keys=True) + "\n")
    replay(cart, record)
    return record


def add_arguments(parser):
    target = parser.add_mutually_exclusive_group()
    target.add_argument("--demo", choices=DEMOS)
    target.add_argument("--cart", type=Path, help="a compiled Spieler .p8")
    target.add_argument("--source", type=Path, nargs="+", help="compile these .spiel files for testing")
    parser.add_argument("--template", type=Path, help="art template for --source")
    parser.add_argument("--trace", action="store_true", help="record executed SPIEL instructions and branch results")
    parser.add_argument("--compact", action="store_true", help="use compact builds of demos or source files")
    parser.add_argument("--lives", type=Path, help="test-only .spiel file for one cart")
    parser.add_argument("--first-seed", type=int, default=1)
    parser.add_argument("--seeds", type=int, default=1, help="number of random lives per cart")
    parser.add_argument("--frames", type=int, default=360, help="ticks per random life")
    parser.add_argument("--output", type=Path, help="new directory for recordings")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--life", metavar="NAME", help="run one scripted life or only the random monkey")
    mode.add_argument("--replay", type=Path, help="verify a saved life")


def run(args, parser):
    if args.compact and (args.cart or args.replay):
        parser.error("--compact applies to demos or source. Carts and recordings already specify the build")
    if args.trace and (args.replay or args.cart):
        parser.error("--trace needs SPIEL source. Record a demo or use --source")
    if args.source and args.replay:
        parser.error("Replay a custom recording with its original compiled --cart")
    if args.template and not args.source:
        parser.error("--template requires --source")
    if args.replay:
        record = json.loads(args.replay.read_text())
        replay(original_cart(record, args.cart, args.demo), record)
        print("Verified", args.replay)
        return
    custom = args.cart or args.source
    if args.lives and not (args.demo or custom):
        parser.error("--lives requires --demo, --cart or --source")
    named = args.life not in (None, "monkey")
    if named:
        if not args.demo and not (custom and args.lives):
            parser.error("a named --life requires --demo or a custom game with --lives")
        if args.seeds != 1:
            parser.error("--seeds selects random lives. Use --first-seed to set a scripted life's seed")
    seeds = range(args.first_seed, args.first_seed + args.seeds)
    if not 1 <= args.frames <= MAX_TICKS or not seeds or not 1 <= seeds[0] <= seeds[-1] <= 32767:
        parser.error(f"choose seeds within 1..32767 and frames within 1..{MAX_TICKS}")
    dest = None
    demos = [args.demo] if args.demo or custom else DEMOS
    for demo in demos:
        source_map = {} if args.trace else None
        if args.cart:
            cart = args.cart.read_bytes().decode()
        elif args.source:
            cart = from_sources(args.source, args.template, compact=args.compact, source_map=source_map)
        else:
            cart = cartridge(demo, compact=args.compact, source_map=source_map)
        suite = args.lives or (EXAMPLES / demo / f"{demo}.lives.spiel" if demo else None)
        routes = lives(suite) if suite and args.life != "monkey" else {}
        if named:
            if args.life not in routes:
                parser.error(f"unknown life {args.life!r}. Choose from {', '.join(routes)}, monkey")
            routes = {args.life: routes[args.life]}
        if dest is None:
            dest = args.output or Path(tempfile.mkdtemp(prefix="spieler-lives-"))
            if args.output:
                dest.mkdir(parents=True)
            print("Recordings in", dest, flush=True)

        def run(name, seed, inputs, checks):
            path = dest / f"{demo or 'cart'}-{name}-{seed}.json"
            print(path.name, end=" ", flush=True)
            result = record_life(path, cart, demo, name, seed, inputs, checks, compact=args.compact,
                                 source_map=source_map)
            rooms = sorted({state["room"] for state in result["states"]})
            print(f"replayed {len(inputs)} ticks, rooms {', '.join(rooms)}, {len(checks)} checks")

        for name, (inputs, checks) in routes.items():
            run(name, args.first_seed, inputs, checks)
        if not named:
            for seed in seeds:
                run("monkey", seed, monkey(seed, args.frames), [])
