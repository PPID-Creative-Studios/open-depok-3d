import json
import urllib.request
import urllib.parse

# Ambil hanya jalan utama (motorway, trunk, primary, secondary) di Kota Depok biar enteng di browser
query = """
[out:json][timeout:60];
area["name"="Depok"]["admin_level"="5"]->.searchArea;
(
  way["highway"~"^(primary|secondary|trunk|primary_link|secondary_link)$"](area.searchArea);
);
out geom;
"""

url = "https://overpass-api.de/api/interpreter"
data = urllib.parse.urlencode({"data": query}).encode("utf-8")

print("Menarik jaringan jalan arteri & kolektor Kota Depok dari OSM...")
req = urllib.request.Request(url, data=data, headers={"User-Agent": "OpenDepok3D/1.0"})
with urllib.request.urlopen(req) as resp:
    res = json.loads(resp.read().decode("utf-8"))

features = []
for el in res.get("elements", []):
    if el.get("type") == "way" and "geometry" in el:
        coords = [[p["lon"], p["lat"]] for p in el["geometry"]]
        tags = el.get("tags", {})
        features.append({
            "type": "Feature",
            "properties": {
                "id": el["id"],
                "name": tags.get("name", "Ruas Tanpa Nama"),
                "highway": tags.get("highway", "secondary"),
                "oneway": tags.get("oneway", "no"),
                "capacity": 100 if tags.get("highway") in ("primary", "trunk") else 65
            },
            "geometry": {"type": "LineString", "coordinates": coords}
        })

geojson = {"type": "FeatureCollection", "features": features}
with open("data/depok_arterial.geojson", "w", encoding="utf-8") as f:
    json.dump(geojson, f)

print(f"Selesai! {len(features)} ruas jalan disimpan ke data/depok_arterial.geojson")
