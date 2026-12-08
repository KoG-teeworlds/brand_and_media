#!/usr/bin/env python3
"""Generate the environment logos from brand/logo/environments.yaml.

Requires rsvg-convert (librsvg) on the PATH for the PNG files; everything else is stdlib.
Usage: scripts/make_env_logos.py [--check]
"""
import hashlib
import json
import shutil
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOGO = ROOT / "brand" / "logo"
OUT = LOGO / "env"
CONFIG = LOGO / "environments.yaml"
SOURCES = OUT / "production"
ORIGINALS = {"KoG-Logo.eps", "logo_long_white.eps", "logo_short_black.png", "favicon_black.ai", "favicon_white.ai"}

PROD_BASE, PROD_MID, PROD_LIGHT, PROD_LETTERS = "#EB5C2B", "#ED784F", "#F2A185", "#FF5A1F"
DARK = "#0A0C0C"
SIZES = (1024, 512, 256, 128, 64, 32, 16)
ICO_SIZES = (16, 32, 48)
MIN_CVD_DELTA_E = 10.0

CVD = {
    "deuteranopia": ((0.367322, 0.860646, -0.227968), (0.280085, 0.672501, 0.047413), (-0.011820, 0.042940, 0.968881)),
    "protanopia": ((0.152286, 1.052583, -0.204868), (0.114503, 0.786281, 0.099216), (-0.003882, -0.048116, 1.051998)),
}


def read(path):
    with open(path, newline="") as f:
        return f.read()


def write(path, text):
    with open(path, "w", newline="") as f:
        f.write(text)


def parse_config(text):
    items, current = [], None
    for raw in text.splitlines():
        line = raw.split(" #")[0].rstrip() if not raw.lstrip().startswith("#") else ""
        if not line.strip() or line.strip() == "environments:":
            continue
        stripped = line.strip()
        if stripped.startswith("- "):
            current = {}
            items.append(current)
            stripped = stripped[2:]
        key, _, value = stripped.partition(":")
        value = value.strip()
        if value.startswith('"') and value.endswith('"'):
            value = value[1:-1]
        elif value.replace(".", "", 1).isdigit():
            value = float(value)
        current[key.strip()] = value
    return items


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def to_hex(c):
    return "#%02X%02X%02X" % tuple(round(x) for x in c)


def lin(c):
    c /= 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def unlin(c):
    c = max(0.0, min(1.0, c))
    return 255 * (12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055)


def luminance(c):
    r, g, b = (lin(x) for x in c)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    hi, lo = sorted((luminance(rgb(a)), luminance(rgb(b))), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def lab(c):
    r, g, b = (lin(x) for x in c)
    x = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883
    f = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    return (116 * f(y) - 16, 500 * (f(x) - f(y)), 200 * (f(y) - f(z)))


def simulate(c, kind):
    lr = [lin(x) for x in c]
    return tuple(unlin(sum(m * v for m, v in zip(row, lr))) for row in CVD[kind])


def delta_e(a, b):
    return sum((x - y) ** 2 for x, y in zip(lab(a), lab(b))) ** 0.5


def tint_ratio(base, tint):
    b, t = rgb(base), rgb(tint)
    ratios = [(t[i] - b[i]) / (255 - b[i]) for i in range(3)]
    return sum(ratios) / 3


def tint(base, ratio):
    return to_hex([c + ratio * (255 - c) for c in rgb(base)])


def validate(envs):
    names = [e["name"] for e in envs]
    assert len(set(names)) == len(names), "duplicate environment name"
    colors = {}
    for e in envs:
        base = e["base"]
        for key, bg in (("contrast_white", "#FFFFFF"), ("contrast_black", "#000000")):
            got = contrast(base, bg)
            assert abs(got - e[key]) < 0.006, f"{e['name']}: {key} is {got:.2f}, file says {e[key]}"
        assert contrast(base, e["badge_text"]) >= 4.5, f"{e['name']}: badge text contrast below 4.5"
        colors[e["name"]] = rgb(base)
    for kind in ("none", *CVD):
        for i, a in enumerate(colors):
            for b in list(colors)[i + 1:]:
                ca, cb = colors[a], colors[b]
                if kind != "none":
                    ca, cb = simulate(ca, kind), simulate(cb, kind)
                assert delta_e(ca, cb) >= MIN_CVD_DELTA_E, f"{a} and {b} too close for {kind}"


def recolor(svg, env):
    base = env["base"]
    mid = env.get("mid") or tint(base, tint_ratio(PROD_BASE, PROD_MID))
    light = env.get("light") or tint(base, tint_ratio(PROD_BASE, PROD_LIGHT))
    letters = env.get("letters", base)
    for old, new in ((PROD_BASE, base), (PROD_MID, mid), (PROD_LIGHT, light), (PROD_LETTERS, letters)):
        count = svg.upper().count(old)
        if old != PROD_LETTERS:
            assert count, f"{old} not found in source"
        svg = svg.replace(old, new).replace(old.lower(), new)
    return svg


def inner(svg):
    start = svg.index(">", svg.index("<svg")) + 1
    return svg[start:svg.rindex("</svg>")]


def square(mark, size, bg, scale, radius=0):
    off = size * (1 - scale) / 2
    rect = f'<rect width="{size}" height="{size}" rx="{radius}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{size}" height="{size}" viewBox="0 0 {size} {size}">{rect}'
            f'<svg x="{off:g}" y="{off:g}" width="{size * scale:g}" height="{size * scale:g}" viewBox="0 0 32 32">'
            f'{inner(mark)}</svg></svg>\n')


def banner(long_svg):
    w, h = 960, 540
    lw, lh = 600.3, 355.7
    ph = 380
    pw = ph * lw / lh
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" fill="{DARK}"/>'
            f'<svg x="{(w - pw) / 2:.2f}" y="{(h - ph) / 2:.2f}" width="{pw:.2f}" height="{ph}" '
            f'viewBox="0 0 {lw} {lh}">{inner(long_svg)}</svg></svg>\n')


def render(svg_text, width, height=None):
    cmd = ["rsvg-convert", "-w", str(width)] + (["-h", str(height)] if height else []) + ["-f", "png"]
    return subprocess.run(cmd, input=svg_text.encode(), check=True, capture_output=True).stdout


def ico(pngs):
    head = struct.pack("<HHH", 0, 1, len(pngs))
    entries, data, offset = b"", b"", 6 + 16 * len(pngs)
    for size, png in pngs:
        entries += struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0, 1, 32, len(png), offset)
        data += png
        offset += len(png)
    return head + entries + data


def build(envs):
    """Return (texts, rasters): texts are final file contents, rasters map a path to its SVG source."""
    texts, rasters = {}, {}
    sources = {n: read(SOURCES / f"logo_{n}.svg") for n in ("short_black", "short_white", "long_black", "long_white")}
    for e in envs:
        base = f"brand/logo/env/{e['name']}/"
        out = {n: recolor(s, e) for n, s in sources.items()}
        for n, svg in out.items():
            if e["name"] == "production":
                assert svg == sources[n], f"production colors do not reproduce logo_{n}.svg"
            else:
                texts[f"{base}logo_{n}.svg"] = svg
        for variant in ("black", "white"):
            for size in SIZES:
                rasters[f"{base}logo_short_{variant}.{size}.png"] = (out[f"short_{variant}"], size, None)
        rasters[f"{base}favicon.ico"] = (out["short_black"], 0, None)
        rasters[f"{base}favicon_white.ico"] = (out["short_white"], 0, None)
        rasters[f"{base}apple-touch-icon.180.png"] = (square(out["short_white"], 180, DARK, 0.76), 180, None)
        rasters[f"{base}discord-icon.512.png"] = (square(out["short_white"], 512, DARK, 0.70), 512, None)
        rasters[f"{base}discord-icon-preview.512.png"] = (square(out["short_white"], 512, DARK, 0.70, 112), 512, None)
        rasters[f"{base}banner.960x540.png"] = (banner(out["long_white"]), 960, 540)
    return texts, rasters


def raster_bytes(path, spec):
    svg, w, h = spec
    if path.endswith(".ico"):
        return ico([(s, render(svg, s, s)) for s in ICO_SIZES])
    return render(svg, w, h)


def manifest(texts, rasters):
    entries = {p: hashlib.sha256(s[0].encode()).hexdigest() for p, s in sorted(rasters.items())}
    config = hashlib.sha256(CONFIG.read_bytes()).hexdigest()
    return json.dumps({"config_sha256": config, "raster_sources_sha256": entries}, indent=2) + "\n"


def is_original(f):
    return f.parent == SOURCES and (f.name in ORIGINALS or (f.name.startswith("logo_") and f.suffix == ".svg"))


def png_size(data):
    return struct.unpack(">II", data[16:24])


def check(texts, rasters, mani):
    stale = []
    for p, content in texts.items():
        f = ROOT / p
        if not f.is_file() or read(f) != content:
            stale.append(p)
    mf = OUT / "manifest.json"
    if not mf.is_file() or read(mf) != mani:
        stale.append("brand/logo/env/manifest.json")
    for p, (svg, w, h) in rasters.items():
        f = ROOT / p
        if not f.is_file():
            stale.append(p)
            continue
        data = f.read_bytes()
        if p.endswith(".ico"):
            count = struct.unpack("<H", data[4:6])[0]
            if count != len(ICO_SIZES):
                stale.append(p)
        elif png_size(data) != (w, h or w):
            stale.append(p)
    expected = set(texts) | set(rasters) | {"brand/logo/env/manifest.json"}
    for f in OUT.rglob("*"):
        rel = str(f.relative_to(ROOT))
        if f.is_file() and rel not in expected and f.name != "metadata.md" and not is_original(f):
            stale.append(rel + " (unexpected)")
    return stale


def main():
    envs = parse_config(read(CONFIG))
    validate(envs)
    texts, rasters = build(envs)
    mani = manifest(texts, rasters)
    if "--check" in sys.argv:
        stale = check(texts, rasters, mani)
        if stale:
            print("stale environment logos, run scripts/make_env_logos.py:\n  " + "\n  ".join(stale))
            return 1
        print("environment logos are current")
        return 0
    if not shutil.which("rsvg-convert"):
        print("rsvg-convert (librsvg) is required")
        return 2
    for f in sorted(OUT.rglob("*"), reverse=True):
        if f.is_file() and f.name != "metadata.md" and not is_original(f):
            f.unlink()
        elif f.is_dir() and not any(f.iterdir()):
            f.rmdir()
    for p, content in texts.items():
        (ROOT / p).parent.mkdir(parents=True, exist_ok=True)
        write(ROOT / p, content)
    for p, spec in rasters.items():
        (ROOT / p).write_bytes(raster_bytes(p, spec))
    write(OUT / "manifest.json", mani)
    return 0


if __name__ == "__main__":
    sys.exit(main())
