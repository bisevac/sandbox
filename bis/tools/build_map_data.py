#!/usr/bin/env python3
"""GeoJSON (81 il) -> map-data.js : SVG path + il merkez koordinati."""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "data", "tr-cities.json")
OUT = os.path.join(HERE, "..", "map-data.js")

WIDTH = 1000.0          # SVG viewBox genisligi
PRECISION = 1           # path koordinat ondalik basamak sayisi

# Kaynak veride eski/kisa yazilan il adlari -> guncel resmi ad
NAME_FIXES = {
    "Afyon": "Afyonkarahisar",
    "Icel": "Mersin",
    "İçel": "Mersin",
    "Kmaras": "Kahramanmaraş",
    "K.maras": "Kahramanmaraş",
    "Urfa": "Şanlıurfa",
    "Zinguldak": "Zonguldak",
}


def rings(geom):
    """Polygon ve MultiPolygon icin halka (ring) listesi dondurur."""
    if geom["type"] == "Polygon":
        return geom["coordinates"]
    out = []
    for poly in geom["coordinates"]:
        out.extend(poly)
    return out


def ring_area_centroid(ring):
    """Bir halkanin alani (mutlak) ve agirlik merkezi (shoelace)."""
    a = cx = cy = 0.0
    n = len(ring)
    for i in range(n):
        x0, y0 = ring[i][0], ring[i][1]
        x1, y1 = ring[(i + 1) % n][0], ring[(i + 1) % n][1]
        cross = x0 * y1 - x1 * y0
        a += cross
        cx += (x0 + x1) * cross
        cy += (y0 + y1) * cross
    a *= 0.5
    if abs(a) < 1e-12:                       # dejenere halka: nokta ortalamasi
        return 0.0, (sum(p[0] for p in ring) / n, sum(p[1] for p in ring) / n)
    return abs(a), (cx / (6 * a), cy / (6 * a))


def centroid(geom):
    """Ilin en buyuk halkasinin agirlik merkezi -> (lon, lat)."""
    best_area, best_c = -1.0, None
    for ring in rings(geom):
        area, c = ring_area_centroid(ring)
        if area > best_area:
            best_area, best_c = area, c
    return best_c


def main():
    with open(SRC, encoding="utf-8") as fh:
        data = json.load(fh)
    features = data["features"]

    # Projeksiyon parametreleri: tum noktalarin sinirlarindan hesaplanir
    all_pts = [p for f in features for r in rings(f["geometry"]) for p in r]
    lons = [p[0] for p in all_pts]
    lats = [p[1] for p in all_pts]
    lon0, lon1 = min(lons), max(lons)
    lat0, lat1 = min(lats), max(lats)
    # Esdikdortgen projeksiyon + orta enlem duzeltmesi (Turkiye olceginde yeterli)
    k = math.cos(math.radians((lat0 + lat1) / 2))
    scale = WIDTH / ((lon1 - lon0) * k)
    height = (lat1 - lat0) * scale

    def project(lon, lat):
        x = (lon - lon0) * k * scale
        y = (lat1 - lat) * scale           # SVG'de y asagi dogru artar
        return round(x, PRECISION), round(y, PRECISION)

    provinces = []
    for f in features:
        parts = []
        for ring in rings(f["geometry"]):
            pts = [project(p[0], p[1]) for p in ring]
            # ardisik ayni noktalari at (yuvarlama sonrasi cogu tekrar eder)
            dedup = [pts[0]]
            for pt in pts[1:]:
                if pt != dedup[-1]:
                    dedup.append(pt)
            if len(dedup) < 3:
                continue
            parts.append("M" + "L".join(f"{x} {y}" for x, y in dedup) + "Z")
        raw_name = f["properties"]["name"]
        clon, clat = centroid(f["geometry"])
        provinces.append({
            "name": NAME_FIXES.get(raw_name, raw_name),
            "path": "".join(parts),
            "lat": round(clat, 4),
            "lon": round(clon, 4),
        })

    provinces.sort(key=lambda p: p["name"])

    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write("// Uretilmis dosya - elle duzenlemeyin.\n")
        fh.write("// Kaynak: data/tr-cities.json | Uretici: tools/build_map_data.py\n")
        fh.write(f"window.TR_VIEWBOX = '0 0 {round(WIDTH, 1)} {round(height, 1)}';\n")
        fh.write("window.TR_PROVINCES = ")
        json.dump(provinces, fh, ensure_ascii=False, separators=(",", ":"))
        fh.write(";\n")

    print(f"{len(provinces)} il yazildi -> {os.path.abspath(OUT)}")
    print(f"viewBox: 0 0 {round(WIDTH, 1)} {round(height, 1)}")


if __name__ == "__main__":
    main()
