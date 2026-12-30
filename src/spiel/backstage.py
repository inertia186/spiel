"""Read a recorded Monkey Life offline or reproduce one frame in PICO-8."""
import json
import struct
import zlib

from .lives import BUTTONS, checkpoint_errors, display_value, original_cart, reproduce, validate_record


def frame_png(rows):
    """Encode the PICO-8 framebuffer as an indexed PNG with the default palette."""
    if len(rows) != 128 or any(len(row) != 128 or not row.isalnum() for row in rows):
        raise ValueError("Incomplete PICO-8 framebuffer")

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))

    palette = bytes.fromhex("000000 1d2b53 7e2553 008751 ab5236 5f574f c2c3c7 fff1e8 "
                            "ff004d ffa300 ffec27 00e436 29adff 83769c ff77a8 ffccaa")
    header = struct.pack(">IIBBBBB", 128, 128, 4, 3, 0, 0, 0)
    pixels = b"".join(b"\0" + bytes.fromhex(row) for row in rows)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"PLTE", palette)
            + chunk(b"IDAT", zlib.compress(pixels)) + chunk(b"IEND", b""))


def source_lines(record):
    """Group the recorded instructions by tick, leaving out generated jumps and stops."""
    if "steps" not in record:
        raise ValueError("Record this life with spiel test --trace to see its SPIEL instructions")
    lines = {}
    for tick, pc, lane, *outcome in record["steps"]:
        statement = record["source_map"].get(pc)
        if statement:
            branch = f"  [{outcome[0]}]" if outcome else ""
            lines.setdefault(tick, []).append(f"      {lane:<10}  {statement}{branch}")
    return lines


def inspect(path, at=None, watch=None, png=None, cart=None, *, trace=False):
    if cart and not png:
        raise ValueError("--cart is only needed with --png")
    if png and (at is None or png.suffix.lower() != ".png"):
        raise ValueError("--png requires --at and a new .png file")
    record = json.loads(path.read_text(encoding="utf-8"))
    validate_record(record)
    inputs, states = record["inputs"], record["states"]
    steps = source_lines(record) if trace else {}
    overview = not watch and at is None
    show_all_steps = trace and not watch
    if at is not None and not 1 <= at <= len(states):
        raise ValueError(f"Tick {at} is outside the {len(states)} captured ticks")
    fields = {key for state in states for key in state}
    if watch:
        missing = set(watch) - fields
        if missing:
            raise ValueError(f"Fields never recorded: {', '.join(sorted(missing))}")
    elif at is None:
        watch = ["target", "verb", "item", "speaker", "choice", "ambient_speaker", "picker"]
        watch.extend(sorted(k for k in fields if k.startswith(("flag.", "has.", "frame."))))

    if png:
        if png.exists():
            raise ValueError(f"{png} already exists")
        image = frame_png(reproduce(original_cart(record, cart), record, at))
        png.parent.mkdir(parents=True, exist_ok=True)
        with png.open("xb") as out:
            out.write(image)
        print(f"Saved tick {at} to {png}")
    print(f"{record['demo'] or 'cart'} / {record['life']}   seed {record['seed']}   "
          f"{len(states)}/{len(inputs)} ticks captured")
    if len(states) < len(inputs):
        print(f"Incomplete recording. No state from tick {len(states) + 1} onward.")
    for error in checkpoint_errors(record):
        print(error)
    print("Tick  Room          Buttons" + ("" if at else "      Changes"))
    if not at and 0 in steps:
        print("   0  Game start")
        print(*steps[0], sep="\n")
    previous = {}
    for tick, state in enumerate(states, 1):
        if at and at != tick:
            continue
        room = state["room"]
        mask = inputs[tick-1]
        buttons = "+".join(key for i, key in enumerate(BUTTONS) if mask & 1 << i) or "-"
        prefix = f"{tick:4}  {room:<12}  {buttons:<11}"
        if at:
            print(prefix.rstrip())
            for key in watch or ([] if trace else sorted(state)):
                print(f"  {key}={display_value(key, state.get(key))}")
            if trace:
                print(*steps.get(tick, ["      No SPIEL instruction ran on this tick."]), sep="\n")
            return
        changed = []
        for key in watch:
            if key == "room" or state.get(key) == previous.get(key):
                continue
            if overview and tick == 1 and (key.startswith(("flag.", "has.")) and state[key] == "false"
                                           or key.startswith("frame.") and state[key] == "idle"):
                continue
            changed.append(f"{key}={display_value(key, state.get(key))}")
        if room != previous.get("room") or changed or (show_all_steps and tick in steps):
            print((prefix + " " + "  ".join(changed)).rstrip())
            for line in steps.get(tick, []):
                print(line)
        previous = state
    partial = len(states) + 1
    if partial in steps:
        print(f"{partial:4}  Incomplete tick")
        print(*steps[partial], sep="\n")
