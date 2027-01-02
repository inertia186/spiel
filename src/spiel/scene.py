"""Compile SPIEL scenes to data and assemble a native Spieler sketch."""
from dataclasses import dataclass, field
import json
from pathlib import Path
import re
import textwrap

ROOT = Path(__file__).resolve().parent
EXAMPLES = ROOT / "examples"
DEMOS = {
    "ride": ["ride/riverbank.spiel", "ride/kitchen.spiel", "ride/bridge.spiel"],
    "station": ["station/station.spiel"],
    "lamp": ["lamp/lamp.spiel"],
    "moonpost": ["moonpost/moonpost.spiel"],
}
ENGINE = ROOT / "runtime/pico8/spieler.lua"
TOKEN = re.compile(r'(?:[a-z][a-z0-9_]*|[0-9]+|"(?:[^"\\]|\\["\\])*")(?= |#|$)')


@dataclass
class Line:
    where: str
    words: list
    children: list = field(default_factory=list)

    def require(self, condition, reason):
        if not condition:
            raise ValueError(f"{self.where}: {reason} in {' '.join(self.words)}")

    def name(self, value):
        self.require(re.fullmatch("[a-z][a-z0-9_]*", value), f"expected name, got {value}")
        return value

    def number(self, word, limit=32767, low=1):
        value = word.lstrip("0") or "0"
        self.require(value.isdecimal() and len(value) <= 5 and low <= int(value) <= limit,
                     f"expected {low}..{limit}")
        return int(value)

    def point(self, x, y):
        return [self.number(n, 120, 0) for n in (x, y)]

    def text(self, word):
        self.require(word.startswith('"'), "expected quoted text")
        text = json.loads(word)
        self.require(text.strip() and re.fullmatch("[ -~]+", text), "expected printable ASCII text")
        self.require(text == text.lower(), "use lowercase dialogue for the PICO-8 font")
        return text


def parse(paths):
    lines = []
    for path in paths:
        levels = [lines]
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            node = Line(f"{path}:{n}", [])
            node.require("\t" not in line, "tabs are not allowed")
            rest = line.lstrip(" ")
            if not rest or rest.startswith("#"):
                continue
            depth, extra = divmod(len(line) - len(rest), 2)
            node.require(not extra and depth < len(levels), "bad indentation")
            while rest and not rest.startswith("#"):
                match = TOKEN.match(rest)
                node.require(match, f"invalid token {rest!r}")
                node.words.append(match[0])
                rest = rest[match.end():].lstrip(" ")
            levels = levels[:depth + 1]
            levels[-1].append(node)
            levels.append(node.children)
    return lines


def declarations(paths):
    """Imports refer only to bundled SPIEL. Never search beside a story."""
    imported = set()
    for line in parse(paths):
        if line.words[0] != "import":
            yield line
            continue
        line.require(line.words == ["import", "inventory"] and not line.children,
                     "expected import inventory")
        name = line.words[1]
        line.require(name not in imported, "duplicate import")
        imported.add(name)
        yield from parse([EXAMPLES / "library" / f"{name}.spiel"])


def check_definition(line):
    line.require(line.children, "expected an item definition body")
    for step in line.children:
        step.require(not step.children, "unexpected block")
        match step.words:
            case ["give" | "remove", "it"]:
                pass
            case ["notice", key, "of", "it"] | ["say", "player", key, "of", "it"]:
                step.name(key)
            case _:
                step.require(False, "expected give/remove it or notice/say player PROPERTY of it")


def bind(step, call, properties):
    """Resolve the item and its text without substituting in names or strings."""
    item = call.words[2]
    if step.words[0] in ("give", "remove"):
        words = [step.words[0], item]
    else:
        key = step.words[-3]
        call.require(key in properties[item], f"item {item} needs property {key} for {step.where}")
        words = [*step.words[:-3], properties[item][key]]
    return Line(f"{step.where} via {call.where}", words)


def entity(node, sprite, size, properties):
    frames = {"idle": node.number(sprite, 255, 0)}
    animations = {}
    for line in node.children:
        if line.words[0] == "property":
            line.require(node.words[0] == "item" and len(line.words) == 3 and not line.children,
                         "expected property NAME TEXT on an item")
            key = line.name(line.words[1])
            line.require(key not in properties, f"duplicate property {key}")
            line.text(line.words[2])
            properties[key] = line.words[2]
            continue
        line.require(not line.children and len(line.words) >= 2, "invalid sprite declaration")
        name = line.name(line.words[1])
        line.require(name not in frames and name not in animations, f"duplicate pose {name}")
        match line.words:
            case ["frame", _, value]:
                frames[name] = line.number(value, 255, 0)
            case ["animation", _, "every", ticks, "ticks", "frames", *values] if values:
                animations[name] = [line.number(ticks), [line.number(v, 255, 0) for v in values]]
            case _:
                line.require(False, "expected frame or animation")
    data = {"frames": frames, "animations": animations}
    if size:
        node.require(len(size) == 3 and size[0] == "size" and node.words[0] != "item",
                     "expected size WIDTH HEIGHT on an actor or object")
        w, h = (node.number(n, 16) for n in size[1:])
        for index in [*frames.values(), *(i for _, seq in animations.values() for i in seq)]:
            node.require(index % 16 + w <= 16 and index // 16 + h <= 16,
                         f"sprite {index} extends past the sprite sheet")
        data.update(w=w, h=h)
    return data


def _inside(bounds, position):
    x, y = position
    return bounds[0] <= x <= bounds[1] and (len(bounds) == 2 or bounds[2] <= y <= bounds[3])


def compile_story(paths, *, source_map=None):
    """Resolve declarations first. Handler addresses are one-based Lua indices."""
    rooms, kinds, entities, flags, fallbacks = {}, {}, {}, set(), {}
    definitions, properties = {}, {}
    start = None
    for line in declarations(paths):
        match line.words:
            case ["define", name, "item"]:
                line.require(name not in definitions, f"duplicate definition {name}")
                check_definition(line)
                definitions[line.name(name)] = line
            case ["start", name]:
                line.require(not start and not line.children, "expected one start")
                start = line
            case ["flag", name]:
                line.require(name not in flags and not line.children, "invalid or duplicate flag")
                flags.add(line.name(name))
            case ["actor" | "object" | "item" as kind, name, "sprite", sprite, *size]:
                line.require(name not in kinds, "duplicate entity")
                line.require(len(name) <= 12, "entity label exceeds 12 characters")
                kinds[line.name(name)] = kind
                properties[name] = {}
                entities[name] = entity(line, sprite, size, properties[name])
            case ["room", name]:
                line.require(name not in rooms and line.children, "empty or duplicate room")
                rooms[line.name(name)] = line
            case ["fallback", verb]:
                line.require(len(verb) <= 11, "verb exceeds 11 characters")
                line.require(verb not in fallbacks and verb not in ("event", "enter", "leave"),
                             "invalid or duplicate fallback")
                fallbacks[line.name(verb)] = line
            case _:
                line.require(False, "unknown declaration")
    if not start:
        raise ValueError("expected start ROOM")
    first = start.words[1]
    start.require(first in rooms, f"unknown room {first}")
    start.require(kinds.get("player") == "actor", "expected actor player")
    code = []
    arrivals = []
    items = [k for k in kinds if kinds[k] == "item"]
    placed_items = set()
    result = {"start": first, "entities": entities, "items": items, "rooms": {}, "code": code}

    def block(parent, placed, context, call=None):
        parent.require(parent.children, "expected an indented block")
        previous = None
        for authored in parent.children:
            line = bind(authored, call, properties) if call else authored
            op = line.words[0]
            if op == "do":
                line.require(len(line.words) == 3 and not line.children, "expected do NAME ITEM")
                _, name, item = line.words
                line.require(name in definitions, f"unknown definition {name}")
                line.require(item in items, f"expected item, got {item}")
                block(definitions[name], placed, context, line)
                previous = op
                continue
            if source_map is not None and op != "else":
                # Save authored instructions, omitting compiler jumps and implicit stops.
                where = authored.where.removeprefix(str(EXAMPLES) + "/")
                statement = f"{where}  {' '.join(authored.words)}"
                if call:
                    caller = call.where.removeprefix(str(EXAMPLES) + "/")
                    statement += f"  via {caller}  {' '.join(call.words)}"
                source_map[str(len(code) + 1)] = statement
            line.require(context != "leave" or op in ("set", "clear", "if", "unless", "stop"),
                         "leave must be immediate")
            line.require(not line.children or op in ("if", "unless", "choose", "else"),
                         "unexpected block")
            if context == "background":
                line.require(op not in ("choose", "give", "remove"),
                             "background events cannot take input or change inventory")
                line.require(op not in ("move", "show", "hide", "play") or line.words[1:2] != ["player"],
                             "background events cannot control the player")
            if op in ("say", "move", "show", "hide", "play", "wait"):
                line.require(len(line.words) > 1 and line.words[1] in placed, "missing placement")
                if op == "say":
                    line.require(kinds[line.words[1]] == "actor", "expected actor")
                if op == "move":
                    line.require(kinds[line.words[1]] != "item", "expected actor or object")
            match line.words:
                case ["if" | "unless", *test]:
                    match test:
                        case [flag] if flag in flags:
                            cond = ["flag", flag]
                        case ["has", item] if item in items:
                            cond = ["has", item]
                        case [who, "is", frame] if who in entities and frame in entities[who]["frames"]:
                            cond = ["frame", who, frame]
                        case _:
                            line.require(False, "unknown condition")
                    branch = [op, cond]
                    code.append(branch)
                    block(line, placed, context)
                    branch.append(len(code) + 1)
                case ["else"]:
                    line.require(previous in ("if", "unless"), "unmatched else")
                    jump = ["jump"]
                    code.append(jump)
                    branch[-1] += 1
                    block(line, placed, context)
                    jump.append(len(code) + 1)
                case ["choose"]:
                    line.require(len(line.children) >= 2, "expected at least two choices")
                    options, jumps = [], []
                    code.append(["choose", options])
                    for option in line.children:
                        option.require(len(option.words) == 2 and option.words[0] == "option",
                                       "expected option")
                        label = option.text(option.words[1])
                        option.require(len(label) <= 28 and all(o[0] != label for o in options),
                                       "repeated or long option (28 characters max)")
                        options.append([label, len(code) + 1])
                        block(option, placed, context)
                        jumps.append(["jump"])
                        code.append(jumps[-1])
                    for jump in jumps:
                        jump.append(len(code) + 1)
                case ["notice", text]:
                    line.require(context == "action", "notice requires a player action")
                    message = line.text(text)
                    line.require(len(message) <= 30, "notice exceeds 30 characters")
                    code.append([op, message])
                case ["say", who, text]:
                    rows = textwrap.wrap(line.text(text), 29, break_on_hyphens=False)
                    code.append([op, who, [rows[i:i+3] for i in range(0, len(rows), 3)]])
                case ["move", who, "to", x, y, "over", duration, "ticks"]:
                    code.append([op, who, *line.point(x, y), line.number(duration)])
                case ["show", who, frame, *args]:
                    line.require(frame in entities[who]["frames"], f"unknown frame {who}.{frame}")
                    line.require(not args or (len(args) == 3 and args[0] == "at"), "expected at X Y")
                    code.append([op, who, frame] + (line.point(*args[1:]) if args else []))
                case ["play", who, anim]:
                    line.require(anim in entities[who]["animations"], "unknown animation")
                    code.append(line.words)
                case ["set" | "clear", flag] if flag in flags:
                    code.append(line.words)
                case ["give" | "remove", item] if item in items:
                    code.append(line.words)
                case ["go", room, *extra]:
                    line.require(room in rooms and context == "action", "invalid transition")
                    line.require(not extra or (len(extra) == 3 and extra[0] == "at"), "expected at X Y")
                    position = line.point(*extra[1:]) if extra else []
                    if position:
                        arrivals.append((line, room, position))
                    code.append([op, room, *position])
                case ["hide" | "wait", _] | ["stop"]:
                    code.append(line.words)
                case _:
                    line.require(False, "unknown action or operand")
            previous = op

    def handler(line, placed, context="action"):
        address = len(code) + 1
        block(line, placed, context)
        code.append(["stop"])
        return address

    def interaction(line, placed, extra):
        line.require(not extra or (len(extra) == 2 and extra[0] == "within"),
                     "expected within DISTANCE")
        reach = [line.number(extra[1], 120)] if extra else []
        return [handler(line, placed), *reach]

    for name, room in rooms.items():
        places, timers, events, handlers = {}, {}, {}, {}
        data = {"places": [], "timers": [], "actions": [], "uses": {}}
        result["rooms"][name] = data
        for line in room.children:
            match line.words:
                case ["place", who, "at", x, y, *extra] if extra in ([], ["hidden"]):
                    line.require(not line.children and who in kinds and who not in places
                                 and who not in placed_items, "unknown or repeated placement")
                    if who in items:
                        placed_items.add(who)
                    places[who] = line
                    data["places"].append([who, *line.point(x, y), int(bool(extra))])
                case ["walk", "from", left, "to", right]:
                    bounds = line.point(left, right)
                    line.require(not line.children and "walk" not in data and bounds[0] < bounds[1],
                                 "expected one increasing walk interval")
                    data["walk"] = bounds
                case ["walk", "from", left, top, "to", right, bottom]:
                    x, y = line.point(left, top)
                    x2, y2 = line.point(right, bottom)
                    line.require(not line.children and "walk" not in data and x < x2 and y < y2,
                                 "expected one increasing walk rectangle")
                    data["walk"] = [x, x2, y, y2]
                case ["every" | "after" as when, duration, "ticks", "emit", event]:
                    line.require(not line.children and event not in timers, "invalid timer")
                    # A negative interval encodes a single firing without an extra cart field.
                    ticks = line.number(duration)
                    timers[line.name(event)] = ticks if when == "every" else -ticks
                case ["on", *trigger] if trigger:
                    line.require(tuple(trigger) not in handlers, "duplicate handler")
                    handlers[tuple(trigger)] = line
                case _:
                    line.require(False, "expected placement, walk interval, timer or handler")
        room.require("player" in places, "missing player")
        if "walk" in data:
            player = places["player"]
            player.require(_inside(data["walk"], player.point(*player.words[3:5])),
                           "player outside walk interval")
        for trigger, line in handlers.items():
            match trigger:
                case ("enter", "background"):
                    line.require(("enter",) not in handlers, "duplicate entry handler")
                    # Equivalent to a background event after one interactive tick.
                    data["timers"].append([-1, handler(line, places, "background"), 1])
                case ("enter" | "leave" as kind,):
                    data[kind] = handler(line, places, kind)
                case ("event", event, *mode):
                    line.require(mode in ([], ["background"], ["cutscene"]), "invalid event mode")
                    line.require(event not in events, "duplicate handler")
                    background = mode == ["background"]
                    pc = handler(line, places, "background" if background else "event")
                    events[event] = [pc, 1] if background else [pc]
                case ("use", item, "with", target, *extra) if item in items and target in places:
                    key = item + ":" + target
                    line.require(key not in data["uses"], "duplicate handler")
                    data["uses"][key] = interaction(line, places, extra)
                case (verb, who, *extra) if who in places and verb not in ("use", "enter", "leave", "event"):
                    line.require(len(verb) <= 11, "verb exceeds 11 characters")
                    line.require(all(a[:2] != [who, verb] for a in data["actions"]), "duplicate handler")
                    data["actions"].append([who, line.name(verb), *interaction(line, places, extra)])
                case _:
                    line.require(False, "unknown target or invalid trigger")
        room.require(timers.keys() == events.keys(), f"unpaired events {timers.keys() ^ events.keys()}")
        data["timers"].extend([ticks, *events[event]] for event, ticks in timers.items())
    shared = set.intersection(*({p[0] for p in r["places"]} for r in result["rooms"].values()))
    result["fallbacks"] = {verb: handler(line, shared) for verb, line in fallbacks.items()}
    for line, destination, position in arrivals:
        bounds = result["rooms"][destination].get("walk")
        line.require(not bounds or _inside(bounds, position), "arrival outside walk interval")
    result["verbs"] = [v for v in fallbacks if v != "use"]
    return result


# Bare field syntax saves one token per key. Keep arbitrary author names
# (including Lua keywords) and combined item:target keys quoted.
LUA_FIELDS = frozenset("""
    start entities items rooms code fallbacks verbs frames animations idle walk
    w h places timers actions uses enter leave
""".split())


def lua(value):
    """Only emit literal data. Story names and text never become Lua expressions."""
    if isinstance(value, dict):
        fields = []
        for key, item in value.items():
            name = key if key in LUA_FIELDS else f"[{lua(key)}]"
            fields.append(f"{name}={lua(item)}")
        return "{" + ",\n".join(fields) + "}"
    if isinstance(value, list):
        sep = ",\n" if value and isinstance(value[0], list) else ","
        return "{" + sep.join(map(lua, value)) + "}"
    return json.dumps(value)


def _fields(value):
    """Flatten a story in order. PICO-8 split converts untagged integers."""
    if isinstance(value, dict):
        yield f"m{len(value)}"
        for key, item in value.items():
            yield "s" + key
            yield from _fields(item)
    elif isinstance(value, list):
        yield f"a{len(value)}"
        for item in value:
            yield from _fields(item)
    elif isinstance(value, str):
        yield "s" + value
    elif type(value) is int:
        yield str(value)
    else:
        raise TypeError(f"Unsupported story value {value!r}")


def _compact_story(story):
    fields = list(_fields(story))
    # Dialogue is printable ASCII. A newline is always available as a fallback.
    sep = next(c for c in "|~^\n" if not any(c in f for f in fields))
    payload = sep.join(fields)
    if len(payload) > 32767:
        raise ValueError("Compact story exceeds 32767 characters. Try a regular build")
    reader = ENGINE.with_name("spieler-data.lua").read_text(encoding="utf-8")
    return reader.replace("-- story data", f"local data=split({lua(payload)},{lua(sep)})")


def assemble(template, paths, *, compact=False, source_map=None):
    """Combine an art cart, explicit story inputs and the shared engine."""
    story = compile_story(paths, source_map=source_map)
    header, art = template.split("-- insert spieler\n")
    data = _compact_story(story) if compact else "story=" + lua(story) + "\n"
    scene = data + ENGINE.read_text(encoding="utf-8") + "\n"
    if len(header.partition("__lua__\n")[2]) + len(scene) + len(art.partition("\n__gfx__")[0]) > 65535:
        raise ValueError("Spieler sketch exceeds Lua source budget")
    return header + scene + art


def from_sources(paths, template=None, *, compact=False, source_map=None):
    template = template or paths[0].with_suffix(".p8")
    if template.suffix != ".p8" or any(p.suffix != ".spiel" for p in paths):
        raise ValueError("Expected a demo name or .spiel files and a .p8 template")
    return assemble(template.read_text(encoding="utf-8"), paths, compact=compact, source_map=source_map)


def cartridge(demo, *, compact=False, source_map=None):
    return from_sources([EXAMPLES / name for name in DEMOS[demo]], EXAMPLES / demo / f"{demo}.p8",
                        compact=compact, source_map=source_map)
