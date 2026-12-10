
from pathlib import Path

import numpy as np
import rasterio
from rasterio.features import shapes
from shapely.geometry import shape, LineString
from shapely.validation import make_valid

# ==========================================
# Alexandria Shoreline Monitoring
# Shoreline Candidate Selection
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parents[1]

MASK_DIR = PROJECT_DIR / "Data" / "Water_Masks_Recalculated"

OUTPUT_DIR = PROJECT_DIR / "Data" / "Shoreline_Candidates"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

YEARS = [2018, 2020, 2022, 2024, 2026]

WATER_VALUE = 1
LAND_VALUE = 0

# Minimum candidate length in meters.
# This is a filtering parameter, not a validated project threshold.
MIN_LENGTH_M = 50

print("Alexandria Shoreline Monitoring")
print("Shoreline Candidate Selection")
print("=" * 55)


def select_candidates(mask, transform):
    """
    Identify boundaries between connected water and land regions.

    Returns candidate shoreline geometries in raster CRS.
    """

    valid = (mask == WATER_VALUE) | (mask == LAND_VALUE)
    water = (mask == WATER_VALUE).astype(np.uint8)
    land = (mask == LAND_VALUE).astype(np.uint8)

    # Extract boundaries of water regions.
    water_shapes = shapes(
        water,
        mask=(water == 1) & valid,
        transform=transform,
        connectivity=8
    )

    candidates = []

    for geom, value in water_shapes:

        polygon = make_valid(shape(geom))

        if polygon.is_empty:
            continue

        # Water polygon boundaries are candidate lines.
        boundary = polygon.boundary

        if boundary.geom_type == "LineString":
            lines = [boundary]

        elif boundary.geom_type == "MultiLineString":
            lines = list(boundary.geoms)

        else:
            lines = []

        for line in lines:

            if line.length >= MIN_LENGTH_M:
                candidates.append(line)

    return candidates


for year in YEARS:

    print(f"\nProcessing year: {year}")

    mask_path = MASK_DIR / f"water_mask_{year}.tif"

    if not mask_path.exists():
        print(f"Missing input: {mask_path}")
        continue

    with rasterio.open(mask_path) as src:

        mask = src.read(1)
        transform = src.transform
        crs = src.crs

        if crs is None:
            raise ValueError(f"Missing CRS for year {year}")

        candidates = select_candidates(mask, transform)

    output_path = OUTPUT_DIR / f"shoreline_candidates_{year}.gpkg"

    import geopandas as gpd

    if candidates:

        gdf = gpd.GeoDataFrame(
            {
                "year": [year] * len(candidates),
                "candidate_id": [
                    f"{year}_{i:05d}"
                    for i in range(1, len(candidates) + 1)
                ],
                "length_m": [line.length for line in candidates]
            },
            geometry=candidates,
            crs=crs
        )

        gdf.to_file(
            output_path,
            driver="GPKG"
        )

        print(f"Candidates extracted: {len(gdf)}")
        print(f"Saved: {output_path}")

    else:
        print("No candidates passed the minimum length filter.")

print("\n" + "=" * 55)
print("Candidate selection completed.")
