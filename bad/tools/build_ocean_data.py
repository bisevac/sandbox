#!/usr/bin/env python3
"""data/land-110m.json -> ocean-map-data.js

TopoJSON'u cozup kara halkalarini (lon, lat) dizilerine cevirir. Cikti tek bir
JS dosyasi: window.LAND_RINGS. Uygulama bu halkalari iki is icin kullanir:
kureye kiyi cizgisi cizmek ve kara/deniz maskesini rasterize etmek.

Kullanim: python3 tools/build_ocean_data.py
"""

import json
import os

SRC = os.path.join("data", "land-110m.json")
OUT = "ocean-map-data.js"

# 0.01 derece ~ 1.1 km. Maske 1440x720 (0.25 derece/piksel) uretildigi icin
# bu hassasiyet piksel altinda kaliyor.
PRECISION = 2
# Bu alanin altindaki halkalar kure olceginde piksel altinda kaliyor.
MIN_AREA_DEG2 = 0.02


def decode_arcs(topo):
    sx, sy = topo["transform"]["scale"]
    tx, ty = topo["transform"]["translate"]
    arcs = []
    for arc in topo["arcs"]:
        x = y = 0
        pts = []
        for dx, dy in arc:
            x += dx
            y += dy
            pts.append((x * sx + tx, y * sy + ty))
        arcs.append(pts)
    return arcs


def stitch(arcs, indexes):
    """Arc indekslerinden tek bir halka olusturur (negatif indeks = ters yon)."""
    out = []
    for i in indexes:
        seg = arcs[~i][::-1] if i < 0 else arcs[i]
        out.extend(seg if not out else seg[1:])
    return out


def ring_area(pts):
    s = 0.0
    for j in range(len(pts)):
        x1, y1 = pts[j]
        x2, y2 = pts[(j + 1) % len(pts)]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2.0


def unwrap(pts):
    """Antimeridyeni gecen halkalarda boylami surekli hale getirir.

    Ekvat dikdortgen (equirectangular) tuvale cizerken 179.9 -> -179.9 atlamasi
    haritayi boydan boya tarayan bir bant birakiyor. Once boylami surekli
    yapiyoruz; uygulama halkayi -360 / 0 / +360 otelemeleriyle uc kez cizerek
    sarmayi dogru hallediyor.
    """
    out = [pts[0]]
    shift = 0.0
    for j in range(1, len(pts)):
        prev_lon = pts[j - 1][0]
        lon, lat = pts[j]
        d = lon - prev_lon
        if d > 180:
            shift -= 360
        elif d < -180:
            shift += 360
        out.append((lon + shift, lat))
    return out


def main():
    with open(SRC, encoding="utf-8") as fh:
        topo = json.load(fh)

    arcs = decode_arcs(topo)
    rings = []
    for geom in topo["objects"]["land"]["geometries"]:
        polys = geom["arcs"] if geom["type"] == "MultiPolygon" else [geom["arcs"]]
        for poly in polys:
            for ring_idx in poly:
                rings.append(stitch(arcs, ring_idx))

    kept = []
    for pts in rings:
        if len(pts) < 4 or ring_area(pts) < MIN_AREA_DEG2:
            continue
        pts = unwrap(pts)
        flat = []
        last = None
        for lon, lat in pts:
            p = (round(lon, PRECISION), round(lat, PRECISION))
            if p != last:  # yuvarlama sonrasi ust uste binen noktalari at
                flat.extend(p)
                last = p
        if len(flat) >= 8:
            kept.append(flat)

    kept.sort(key=len, reverse=True)

    def fmt(v):
        return repr(round(v, PRECISION)).rstrip("0").rstrip(".") if v % 1 else str(int(v))

    body = ",\n".join("[" + ",".join(fmt(v) for v in ring) + "]" for ring in kept)
    text = (
        "// Uretilmis dosya - elle duzenlemeyin.\n"
        "// Kaynak: data/land-110m.json (Natural Earth 110m, world-atlas)\n"
        "// Uretici: tools/build_ocean_data.py\n"
        "// Bicim: her halka [lon, lat, lon, lat, ...] duz dizisi.\n"
        "window.LAND_RINGS = [\n" + body + "\n];\n"
    )
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)

    pts_total = sum(len(r) // 2 for r in kept)
    print(f"{OUT}: {len(kept)} halka, {pts_total} nokta, {len(text) / 1024:.1f} KB")


if __name__ == "__main__":
    main()
