#!/usr/bin/env python3
"""Generate the social-preview (og:image) map image.

Text-free map of the fourteen territorial units from the same
dissolved candidate geometry the site map uses
(website/data/region_boundaries.json; provenance and licence in
that file and in About #sources: ODbL derivative of
OpenStreetMap data with HDX COD-AB / pdlpad inserts, Aral
outlines Natural Earth public domain). Uniform fill: the image
encodes no data value and assigns no colour to any group.

Outputs website/assets/og-map.png (1200x630, the og:image /
twitter:image referenced by every page) and
website/assets/og-map.svg (same drawing as vector fallback;
og:image SVG support is poor, so the PNG is primary and the
SVG is not referenced in meta tags).

NOTE: the PNG is a binary file. The repository push route used
for this project is UTF-8 text only, so the PNG must be pushed
through a binary-capable route; until it is live the meta tags
point at a not-yet-served URL. Regenerate with:
  python3 website/scripts/make_og_image.py   (needs Pillow)
"""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent   # website/
W, H = 1200, 630
BG = "#F7F9FC"
FILL = "#BFE0DE"
STROKE = "#102A43"
ARAL_WATER = "#7FBFBF"
ARAL_BED = "#E8DCC3"
GOLD = "#B88942"


def project(lon, lat, box):
    lon0, lon1, lat0, lat1, x0, y0, x1, y1 = box
    kx = math.cos(math.radians(41.5))
    scale = min((x1 - x0) / ((lon1 - lon0) * kx),
                (y1 - y0) / (lat1 - lat0))
    ox = x0 + ((x1 - x0) - (lon1 - lon0) * kx * scale) / 2
    oy = y0 + ((y1 - y0) - (lat1 - lat0) * scale) / 2
    return (ox + (lon - lon0) * kx * scale,
            oy + (lat1 - lat) * scale)


def rings_of(geom):
    out = []
    for region in geom["regions"].values():
        out += [(ring, FILL) for ring in region["rings"]]
    for kind, colour in (("bed", ARAL_BED), ("water", ARAL_WATER)):
        for ring in geom["aral"].get(kind, []):
            out.append((ring, colour))
    return out


def main():
    geom = json.loads((ROOT / "data" / "region_boundaries.json")
                      .read_text(encoding="utf-8"))
    pts = [pt for ring, _ in rings_of(geom) for pt in ring]
    lons = [p[0] for p in pts]
    lats = [p[1] for p in pts]
    box = (min(lons), max(lons), min(lats), max(lats),
           70, 60, W - 70, H - 90)

    # SVG fallback (text-free, same geometry)
    paths = []
    for ring, colour in rings_of(geom):
        d = "M" + "L".join(f"{project(lon, lat, box)[0]:.1f},"
                           f"{project(lon, lat, box)[1]:.1f}"
                           for lon, lat in ring) + "Z"
        paths.append(f'<path d="{d}" fill="{colour}" '
                     f'stroke="{STROKE}" stroke-width="2"/>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" '
           f'viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" '
           f'fill="{BG}"/>' + "".join(paths) +
           f'<rect x="0" y="{H - 14}" width="{W}" height="14" '
           f'fill="{GOLD}"/></svg>\n')
    (ROOT / "assets" / "og-map.svg").write_text(svg, encoding="utf-8")

    from PIL import Image, ImageDraw
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    for ring, colour in rings_of(geom):
        poly = [project(lon, lat, box) for lon, lat in ring]
        if len(poly) >= 3:
            draw.polygon(poly, fill=colour, outline=STROKE, width=2)
    draw.rectangle([0, H - 14, W, H], fill=GOLD)
    out = ROOT / "assets" / "og-map.png"
    img.save(out, optimize=True)
    print(f"wrote {out} ({out.stat().st_size} bytes) and og-map.svg")


if __name__ == "__main__":
    main()
