import geopandas as gpd
import os

# -----------------------------
# Project Root
# -----------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# -----------------------------
# Input Shapefile
# -----------------------------
shp_file = os.path.join(
    BASE_DIR,
    "maps",
    "Districts",
    "Census_2011",
    "2011_Dist.shp"
)

# -----------------------------
# Output GeoJSON
# -----------------------------
output_file = os.path.join(
    BASE_DIR,
    "frontend",
    "src",
    "maps",
    "tamilnadu.geojson"
)

print("Reading shapefile...")
gdf = gpd.read_file(shp_file)

print("\nColumns:")
print(list(gdf.columns))

# -----------------------------
# Filter Tamil Nadu
# -----------------------------
tn = gdf[gdf["ST_NM"].str.strip().str.lower() == "tamil nadu"]

print(f"\nTamil Nadu Districts: {len(tn)}")

if len(tn) == 0:
    raise Exception("No Tamil Nadu districts found!")

# -----------------------------
# Convert to GeoJSON
# -----------------------------
tn.to_file(output_file, driver="GeoJSON")

print("\n✅ GeoJSON created successfully!")
print(output_file)