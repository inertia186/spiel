"""Build and play SPIEL adventures."""
import argparse
from importlib.metadata import version
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from . import backstage, budget, lives
from .scene import DEMOS, EXAMPLES, cartridge, from_sources


def compile_game(args, *, compact=False):
    first = args.source[0]
    if len(args.source) == 1 and first in DEMOS and not args.template:
        return cartridge(first, compact=compact)
    return from_sources([Path(s) for s in args.source], args.template, compact=compact)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version="SPIEL " + version("inertia186-spiel"))
    commands = parser.add_subparsers(dest="command", required=True)
    demo = commands.add_parser("example", help="copy an editable example to a new directory")
    demo.add_argument("name", choices=DEMOS)
    demo.add_argument("directory", type=Path)
    test = commands.add_parser("test", help="record and replay Monkey Lives in native PICO-8")
    lives.add_arguments(test)
    inspect = commands.add_parser("inspect", help="examine a Monkey Lives recording offline")
    inspect.add_argument("recording", type=Path)
    inspect.add_argument("--at", type=int, metavar="TICK", help="show one tick instead of changes")
    inspect.add_argument("--watch", nargs="+", metavar="FIELD",
                         help="follow fields such as flag.invited or has.photo")
    inspect.add_argument("--trace", action="store_true", help="show the recorded SPIEL instructions and branches")
    inspect.add_argument("--png", type=Path, help="replay through --at in PICO-8 and save a new 128x128 PNG")
    inspect.add_argument("--cart", type=Path, help="original compiled cart for --png on a custom game")
    for name, desc in (("budget", "compare regular and compact cartridge sizes"),
                       ("check", "compile without writing"), ("build", "write a standalone cart"),
                       ("run", "play a temporary build in native PICO-8")):
        sub = commands.add_parser(name, help=desc)
        sub.add_argument("source", nargs="+", help=", ".join(DEMOS) + " or ordered .spiel files")
        if name == "budget":
            sub.add_argument("--replay", action="store_true",
                             help="measure a one-tick Monkey Lives cart with trace and frame capture")
            sub.add_argument("--native", action="store_true", help="also measure tokens and compressed bytes in PICO-8")
        else:
            sub.add_argument("--compact", action="store_true", help="trade startup work for fewer Lua tokens")
        sub.add_argument("--template", type=Path, help="art cart (default: first source with .p8 suffix)")
        if name == "build":
            sub.add_argument("-o", "--output", type=Path, help="destination .p8 (default: build/NAME.p8)")
    args = parser.parse_args()
    try:
        if args.command == "example":
            shutil.copytree(EXAMPLES / args.name, args.directory)
            return
        if args.command == "inspect":
            backstage.inspect(args.recording, args.at, args.watch, args.png, args.cart, trace=args.trace)
            return
        if args.command == "test":
            lives.run(args, test)
            return
        if args.command == "budget":
            budget.report(lambda compact: compile_game(args, compact=compact), args.native, replay=args.replay)
            return
        cart = compile_game(args, compact=args.compact)
        if args.command == "check":
            print("Checked", *args.source)
            return
        stem = Path(args.source[0]).stem
        if args.command == "run":
            with TemporaryDirectory(prefix="spiel-") as tmp:
                game = Path(tmp) / f"{stem}.p8"
                game.write_text(cart, encoding="utf-8")
                raise SystemExit(subprocess.call([lives.PICO8, "-run", str(game)]))
        out = args.output or Path("build") / f"{stem}.p8"
        template = args.template or Path(args.source[0]).with_suffix(".p8")
        if out.suffix != ".p8" or (template.exists() and out.resolve() == template.resolve()):
            parser.error("Choose an output .p8 different from the source template")
        out.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=out.parent) as stage:
            pending = Path(stage) / out.name
            pending.write_text(cart, encoding="utf-8")
            pending.replace(out)
        print("Built", out)
    except KeyboardInterrupt:
        parser.exit(130, "Interrupted.\n")
    except (OSError, RuntimeError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
