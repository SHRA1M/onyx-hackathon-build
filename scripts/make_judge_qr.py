"""Final order 50 v2 (Fable, 2026-12-04): the judges' QR picture. Run, from the repo folder:

    uv run --no-project --with segno==1.6.6 python scripts/make_judge_qr.py --url https://mizan.dp-technologies.net --out <a folder outside the repo>

It takes ONYX_JUDGE_KEY from the repo's .env, or makes one (32 random characters) and writes it there, backing the
file up first. It builds the address <url>/j/<key> and writes mizan-judges-qr.svg and mizan-judges-qr.png (at least
1200 px wide, dark on white) into --out. It prints the two paths, the address with the key as stars, and its own check
of the picture: the module grid read back from the PNG's pixels and the SVG's bytes, each against the grid the library
makes for the address. The key is never printed. It refuses to write inside the repo's folder.

segno (pure Python, no further dependency) is used by this script only, through uv's --with: nothing is added to
pyproject.toml or uv.lock. The server reads the key the same way (onyx/server.py, judge_key)."""

from __future__ import annotations

import argparse
import math
import secrets
import shutil
import struct
import sys
import zlib
from datetime import datetime, timezone
from pathlib import Path

import segno

REPO = Path(__file__).resolve().parents[1]
KEY_NAME = "ONYX_JUDGE_KEY"
KEY_CHARS = 32
PNG_MIN_PX = 1200
BORDER = 4  # the quiet zone the QR standard asks for, in modules
NAMES = ("mizan-judges-qr.svg", "mizan-judges-qr.png")
DARK, LIGHT = "#000", "#fff"


def read_key(env: Path) -> str | None:
    """The key's value in the .env file, as the server reads a line NAME=value; None when it has none."""
    if not env.exists():
        return None
    for line in env.read_text(encoding="utf-8").splitlines():
        name, sep, value = line.strip().partition("=")
        if sep and name.strip() == KEY_NAME and value.strip().strip('"').strip("'"):
            return value.strip().strip('"').strip("'")
    return None


def make_key(env: Path) -> str:
    """A new key of 32 URL-safe random characters, appended to .env after a dated copy of the file is made."""
    key = secrets.token_urlsafe(24)
    assert len(key) == KEY_CHARS
    if env.exists():
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        shutil.copy2(env, env.with_name(f"{env.name}.bak-{stamp}"))
        text = env.read_text(encoding="utf-8")
    else:
        text = ""
    if text and not text.endswith("\n"):
        text += "\n"
    env.write_bytes((text + f"{KEY_NAME}={key}\n").encode("utf-8"))
    return key


def inside(path: Path, folder: Path) -> bool:
    path, folder = path.resolve(), folder.resolve()
    return path == folder or folder in path.parents


def png_grid(png: bytes, scale: int, border: int, modules: int) -> list[list[bool]]:
    """The module grid read back from a PNG's pixels: one sample at each module's centre, dark is True. Greyscale or
    palette, bit depth 1 to 8, the five row filters; enough for the file segno writes."""
    assert png[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    pos, idat, palette = 8, b"", None
    while pos < len(png):
        length, kind = struct.unpack(">I4s", png[pos:pos + 8])
        chunk = png[pos + 8:pos + 8 + length]
        if kind == b"IHDR":
            width, height, depth, colour = struct.unpack(">IIBB", chunk[:10])
        elif kind == b"PLTE":
            palette = [chunk[i:i + 3] for i in range(0, len(chunk), 3)]
        elif kind == b"IDAT":
            idat += chunk
        pos += 12 + length
    assert colour in (0, 3), f"PNG colour type {colour} not read here"
    raw = zlib.decompress(idat)
    stride = math.ceil(width * depth / 8)
    rows, prev, i = [], bytearray(stride), 0
    for _ in range(height):
        f, line = raw[i], bytearray(raw[i + 1:i + 1 + stride])
        i += 1 + stride
        for x in range(stride):
            a = line[x - 1] if x else 0
            b, c = prev[x], (prev[x - 1] if x else 0)
            if f == 1:
                line[x] = (line[x] + a) & 255
            elif f == 2:
                line[x] = (line[x] + b) & 255
            elif f == 3:
                line[x] = (line[x] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(bytes(line))
        prev = line

    def value(x: int, y: int) -> int:
        bit = x * depth
        v = (rows[y][bit // 8] >> (8 - depth - bit % 8)) & ((1 << depth) - 1)
        if colour == 3:
            return sum(palette[v]) // 3
        return v * 255 // ((1 << depth) - 1)

    assert width == height == (modules + 2 * border) * scale, "the PNG's size is not the grid's"
    half = scale // 2
    return [[value((border + c) * scale + half, (border + r) * scale + half) < 128 for c in range(modules)]
            for r in range(modules)]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="the judges' QR picture (final order 50 v2)")
    parser.add_argument("--url", required=True, help="the site's address, https:// or http://")
    parser.add_argument("--out", required=True, help="a folder outside the repo")
    parser.add_argument("--env", default=str(REPO / ".env"), help=argparse.SUPPRESS)  # tests: a .env of their own
    args = parser.parse_args(argv)
    url = args.url.rstrip("/")
    if not url.startswith(("https://", "http://")) or "://" == url[-3:]:
        print("--url must start with https:// or http://; nothing written")
        return 2
    out = Path(args.out)
    if inside(out, REPO):
        print("--out is inside the repo's folder: the picture is a secret and stays out of the repo; nothing written")
        return 2
    env = Path(args.env)
    key = read_key(env) or make_key(env)
    address = f"{url}/j/{key}"
    qr = segno.make(address, error="m", micro=False)
    modules = qr.symbol_size(scale=1, border=0)[0]
    scale = math.ceil(PNG_MIN_PX / (modules + 2 * BORDER))
    out.mkdir(parents=True, exist_ok=True)
    svg, png = out / NAMES[0], out / NAMES[1]
    qr.save(str(svg), kind="svg", scale=scale, border=BORDER, dark=DARK, light=LIGHT)
    qr.save(str(png), kind="png", scale=scale, border=BORDER, dark=DARK, light=LIGHT)
    # its own check: the picture's grid against the library's grid for the address (never printing the address)
    want = [[bool(m & 1) for m in row] for row in segno.make(address, error="m", micro=False).matrix]
    from_png = png_grid(png.read_bytes(), scale, BORDER, modules)
    again = out / ".check.svg"
    segno.make(address, error="m", micro=False).save(str(again), kind="svg", scale=scale, border=BORDER,
                                                       dark=DARK, light=LIGHT)
    same_svg = again.read_bytes() == svg.read_bytes()
    again.unlink()
    print(svg.resolve())
    print(png.resolve())
    print(f"{url}/j/{'*' * len(key)}")
    print("address in the picture: equal" if from_png == want and same_svg else "address in the picture: NOT equal")
    return 0 if from_png == want and same_svg else 1


if __name__ == "__main__":
    sys.exit(main())
