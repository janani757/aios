import geopandas as gpd

print("Reading shapefile...")

# Read the shapefile
gdf = gpd.read_file("States/Admin2.shp")

print("Columns:")
print(gdf.columns)

# Filter Tamil Nadu
tn = gdf[gdf["stname"].str.upper() == "TAMIL NADU"]

print(f"Found {len(tn)} districts")

# Save GeoJSON
tn.to_file(
    "frontend/src/maps/tamilnadu.geojson",
    driver="GeoJSON"
)

print("Tamil Nadu GeoJSON created successfully!")