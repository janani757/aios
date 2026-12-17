import geopandas as gpd

# Read the shapefile
gdf = gpd.read_file("States/Admin2.shp")

# Filter only Tamil Nadu districts
tn = gdf[gdf["stname"].str.upper() == "TAMIL NADU"]

# Save as GeoJSON
tn.to_file(
    "frontend/src/maps/tamilnadu.geojson",
    driver="GeoJSON"
)

print("✅ Tamil Nadu GeoJSON created successfully!")