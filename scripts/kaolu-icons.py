#!/usr/bin/env python3
"""Every Kaolu icon of this repository, drawn from one model.

The same white orb, at the same size, on the colour of each app. The list of files is in
kaolu-icons.json: path, then "colour shape size". Needs Pillow and numpy.

    python scripts/kaolu-icons.py                 writes every file of the list
    python scripts/kaolu-icons.py build/icon.png  writes only these files
    python scripts/kaolu-icons.py --check         compares them with the model, writes nothing

Shapes:
    square N        opaque square, edge to edge (App Store, Google Play, web pages that round it)
    tile N          rounded corners on nothing (Windows, Linux, browser tabs)
    round N         circle on nothing (older Android launchers)
    mac N           rounded tile on Apple's grid: 824 of 1024, no shadow
    layer N         adaptive Android layer: 108 dp, of which the phone shows the middle 72
    wide WxH P      tile centred on nothing, P of the short side
    splash WxH P C  tile centred on the plain colour C (hexadecimal)
    ico N,N,…       Windows icon, one tile per size
    icns            macOS icon, one mac picture per size
"""
import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TABLE = json.loads((HERE / "kaolu-icons.json").read_text(encoding="utf-8"))

CORNER = 0.2237                 # corner radius, share of the side
MAC_CANVAS = 1024
MAC_BODY = 824                  # Apple's grid: 100 px of margin on a 1024 px canvas
LAYER_VISIBLE = 72 / 108        # part of an adaptive layer that the phone shows
GRAIN = 1.5                     # light noise against banding, in levels of 255
ICNS_SIZES = (32, 64, 128, 256, 512, 1024)


# Share of white, in thousandths, from the centre to the middle of an edge, every 1/100 of the side.
ORB = (
    986, 986, 986, 985, 985, 981, 977, 970, 961, 948, 932, 911, 886, 856, 821, 781, 737,
    688, 636, 583, 528, 475, 424, 376, 333, 294, 260, 231, 205, 183, 164, 146, 131, 116,
    103, 90, 79, 68, 58, 49, 41, 34, 28, 22, 17, 12, 7, 3, 1, 0, 0,
)


def orb(r):
    """Share of white at the distance r from the centre (r in share of the icon's side)."""
    return np.interp(r, np.arange(len(ORB)) / 100, np.array(ORB) / 1000)


def background(colour, u, v):
    """Plain colour [r, g, b], or gradient: the coefficients of 1, u, v, u², uv and v²."""
    value = np.array(TABLE["colours"][colour], dtype=float)
    if value.ndim == 1:
        return np.broadcast_to(value, (*u.shape, 3))
    terms = np.stack([np.ones_like(u), u, v, u * u, u * v, v * v][: len(value)], axis=-1)
    return np.clip(terms @ value, 0, 255)


@lru_cache(maxsize=64)
def square(colour, n, visible=1.0):
    y, x = np.mgrid[0:n, 0:n]
    u, v = ((x - (n - 1) / 2) / n / visible, (y - (n - 1) / 2) / n / visible)
    white = orb(np.hypot(u, v))[..., None]
    back = background(colour, np.clip(u, -0.5, 0.5), np.clip(v, -0.5, 0.5))
    noise = np.random.default_rng(824).uniform(-1, 1, (n, n, 1)) * GRAIN * min(1, n / 512)
    out = back + (255 - back) * white + noise * (1 - 0.85 * white ** 2)
    return Image.fromarray(np.clip(np.rint(out), 0, 255).astype(np.uint8))


@lru_cache(maxsize=64)
def tile(colour, n, corner=CORNER):
    k = 8 if n <= 256 else 4
    mask = Image.new("L", (n * k, n * k), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, n * k - 1, n * k - 1), radius=n * k * corner, fill=255)
    out = square(colour, n).convert("RGBA")
    out.putalpha(mask.resize((n, n), Image.BOX))
    return out


def centred(icon, size, back=(0, 0, 0, 0)):
    out = Image.new("RGBA", size, back)
    out.alpha_composite(icon, ((size[0] - icon.width) // 2, (size[1] - icon.height) // 2))
    return out


def mac(colour, n):
    body = 2 * round((n * MAC_BODY / MAC_CANVAS) / 2)
    return centred(tile(colour, body), (n, n))


def draw(spec):
    """The pictures of one entry: one, or several for .ico and .icns."""
    colour, shape, *rest = spec.split()
    if shape == "icns":
        return [mac(colour, n) for n in ICNS_SIZES]
    if shape == "ico":
        return [tile(colour, int(n)) for n in rest[0].split(",")]
    if shape in ("wide", "splash"):
        w, h = map(int, rest[0].split("x"))
        icon = tile(colour, 2 * round(min(w, h) * float(rest[1]) / 2))
        if shape == "wide":
            return [centred(icon, (w, h))]
        plain = tuple(bytes.fromhex(rest[2])) + (255,)
        return [centred(icon, (w, h), plain).convert("RGB")]
    n = int(rest[0])
    return [{
        "square": lambda: square(colour, n),
        "tile": lambda: tile(colour, n),
        "round": lambda: tile(colour, n, 0.5),
        "mac": lambda: mac(colour, n),
        "layer": lambda: square(colour, n, LAYER_VISIBLE),
    }[shape]()]


def write(path, pictures):
    path.parent.mkdir(parents=True, exist_ok=True)
    biggest = max(pictures, key=lambda p: p.width)
    kind = path.suffix.lower()
    if kind == ".ico":
        biggest.save(path, sizes=[p.size for p in pictures], append_images=pictures)
    elif kind == ".icns":
        biggest.save(path, append_images=pictures)
    elif kind in (".jpg", ".jpeg"):
        biggest.convert("RGB").save(path, quality=95)
    elif kind == ".webp":
        biggest.save(path, quality=92, method=6)
    else:
        biggest.save(path, compress_level=9)


def read(path):
    """The pictures of a file, smallest first."""
    with Image.open(path) as im:
        if im.format == "ICO":
            return [im.ico.getimage(s).convert("RGBA") for s in sorted(im.ico.sizes())]
        if im.format == "ICNS":
            found = {s[0] * s[2]: s for s in im.info["sizes"]}
            return [im.icns.getimage(found[n]).convert("RGBA") for n in sorted(found)]
        return [im.copy()]


def distance(found, wanted):
    """Mean gap in levels of 255, on white so that transparency counts too."""
    if found.size != wanted.size:
        return 255.0
    flat = []
    for im in (found, wanted):
        im = im.convert("RGBA")
        flat.append(np.asarray(Image.alpha_composite(Image.new("RGBA", im.size, "white"), im))[..., :3].astype(float))
    return float(np.abs(flat[0] - flat[1]).mean())


def check(path, pictures):
    if not path.is_file():
        return "missing"
    found = read(path)
    if len(found) != len(pictures):
        return f"{len(found)} sizes, {len(pictures)} expected"
    limit = 2.0 if path.suffix.lower() in (".webp", ".jpg", ".jpeg") else 0.5
    gap = max(distance(a, b) for a, b in zip(found, sorted(pictures, key=lambda p: p.width)))
    return f"differs from the model by {gap:.1f} levels" if gap > limit else ""


def main():
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    files = {p: s for p, s in TABLE["files"].items() if not only or p in only}
    if "--check" in sys.argv:
        wrong = {p: why for p, s in files.items() if (why := check(ROOT / p, draw(s)))}
        for p, why in wrong.items():
            print(f"{p}: {why}")
        print(f"{len(files) - len(wrong)} of {len(files)} icons match the model")
        return 1 if wrong else 0
    for p, s in files.items():
        write(ROOT / p, draw(s))
    print(f"{len(files)} icons written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
