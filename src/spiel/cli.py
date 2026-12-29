"""Build and play SPIEL adventures."""
import argparse
from importlib.metadata import version
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from . import lives
from .scene import DEMOS, EXAMPLES, assemble, cartridge


def compile_game(args):
    first = args.source[0]
    if len(args.source) == 1 and first in DEMOS and not args.template:
        return cartridge(first)
    paths = [Path(s) for s in args.source]
    template = args.template or paths[0].with_suffix(".p8")
    if template.suffix != ".p8" or any(p.suffix != ".spiel" for p in paths):
        raise ValueError("Expected a demo name or .spiel files and a .p8 template")
    return assemble(template.read_text(encoding="utf-8"), paths)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version="SPIEL " + version("inertia186-spiel"))
    commands = parser.add_subparsers(dest="command", required=True)
    demo = commands.add_parser("example", help="copy an editable example to a new directory")
    demo.add_argument("name", choices=DEMOS)
    demo.add_argument("directory", type=Path)
    test = commands.add_parser("test", help="record and replay Monkey Lives in native PICO-8")
    lives.add_arguments(test)
    for name, desc in (("check", "compile without writing"), ("build", "write a standalone cart"),
                       ("run", "play a temporary build in native PICO-8")):
        sub = commands.add_parser(name, help=desc)
        sub.add_argument("source", nargs="+", help="ride, station, lamp or ordered .spiel files")
        sub.add_argument("--template", type=Path, help="art cart (default: first source with .p8 suffix)")
        if name == "build":
            sub.add_argument("-o", "--output", type=Path, help="destination .p8 (default: build/NAME.p8)")
    args = parser.parse_args()
    try:
        if args.command == "example":
            shutil.copytree(EXAMPLES / args.name, args.directory)
            return
        if args.command == "test":
            lives.run(args, test)
            return
        cart = compile_game(args)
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
    except (OSError, RuntimeError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
