"""Compare the two story formats with optional native PICO-8 measurements."""
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from .lives import PICO8, replay_cart


def compressed_size(script):
    # Read the code header of the actual exported cartridge, excluding the player.
    match = re.search(r"\b_cartdat\s*=\s*\[([\d,\s]+)\]", script)
    if not match:
        raise ValueError("Missing PICO-8 cartridge data in temporary HTML export")
    data = bytes(int(x) for x in match[1].split(",") if x.strip())
    if len(data) < 32768 or data[0x4300:0x4304] != b"\0pxa":
        raise ValueError("Expected a complete PICO-8 export with a PXA code header")
    return int.from_bytes(data[0x4306:0x4308], "big")


def native_sizes(cart):
    # A too-large program prints the native token count before running any code.
    # Each extra assignment contributes three tokens. Use a separate pristine
    # copy for the size of the compressed program.
    padding = 2731
    with TemporaryDirectory(prefix="spiel-budget-") as tmp:
        path = Path(tmp) / "budget.p8"
        code, art = cart.split("\n__gfx__\n", 1)
        path.write_text(code + "\n" + "x=1\n" * padding + "__gfx__\n" + art, encoding="utf-8")
        try:
            output = subprocess.run([PICO8, "-x", path], cwd=tmp, stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT, timeout=5).stdout
        except subprocess.TimeoutExpired as exc:
            # Some versions keep the diagnostic on screen until dismissed.
            output = exc.stdout or b""
        match = re.search(rb"program too large\s+(\d+) / 8192 tokens", output)
        if not match or int(match[1]) < 3 * padding:
            raise RuntimeError("PICO-8 did not report a usable token count")
        tokens = int(match[1]) - 3 * padding

        if tokens > 8192:
            return tokens, None

        # Native HTML export requires a label. Never modify the source template.
        if "\n__label__\n" not in cart:
            cart = cart.rstrip() + "\n__label__\n" + ("1" * 128 + "\n") * 128
        path.write_text(cart, encoding="utf-8")
        try:
            proc = subprocess.run([PICO8, path, "-export", "-f budget.html"], cwd=tmp,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=30)
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError("PICO-8 timed out exporting the temporary cartridge") from exc
        js = Path(tmp) / "budget_html/budget.js"
        if proc.returncode or not js.is_file():
            raise RuntimeError("PICO-8 export failed. " + proc.stdout.decode(errors="replace")[-300:])
        return tokens, compressed_size(js.read_text(encoding="utf-8"))


def report(build, native, *, replay=False):
    if replay:
        print("Monkey Lives with trace and frame capture, 1 tick. Each extra tick adds 2 Lua characters.")
    print("Build      Lua characters" + ("      Tokens        Free    Compressed bytes" if native else ""))
    for compact, label in ((False, "regular"), (True, "compact")):
        cart = build(compact)
        if replay:
            cart = replay_cart(cart, 1, [0], capture=True, trace=True)
        source = cart.split("__lua__\n", 1)[1].split("\n__gfx__\n", 1)[0]
        line = f"{label:<10} {len(source):5} / 65535"
        if native:
            used, size = native_sizes(cart)
            line += f"    {used:5} / 8192  {8192-used:6}    "
            line += f"{size:6}" if size is not None else "over token limit"
        print(line, flush=True)
    if not native:
        print("Add --native to measure tokens and compressed bytes in PICO-8.")
