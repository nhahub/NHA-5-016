
from pathlib import Path

import numpy as np
import rasterio


# ==================================================
# 1. Project Configuration
# ==================================================

YEARS = [2018, 2020, 2022, 2024, 2026]

PROJECT_DIR = Path(__file__).resolve().parents[1]

# Input raster directories
GREEN_DIR = PROJECT_DIR / "Data" / "Raw Rasters" / "Green"
NIR_DIR = PROJECT_DIR / "Data" / "Raw Rasters" / "NIR"

# Output directory
OUTPUT_DIR = PROJECT_DIR / "Data" / "NDWI_Recalculated"

NODATA_VALUE = -9999.0


# ==================================================
# 2. NDWI Calculation
# ==================================================

def calculate_ndwi(year):

    green_path = GREEN_DIR / f"green_band_{year}.tif"
    nir_path = NIR_DIR / f"nir_band_{year}.tif"

    output_path = OUTPUT_DIR / f"ndwi_{year}.tif"

    print(f"\nProcessing year: {year}")

    # Check input files
    if not green_path.exists():
        raise FileNotFoundError(
            f"Green raster not found: {green_path}"
        )

    if not nir_path.exists():
        raise FileNotFoundError(
            f"NIR raster not found: {nir_path}"
        )

    # Create output directory if necessary
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Open input rasters
    with rasterio.open(green_path) as green_src, \
         rasterio.open(nir_path) as nir_src:

        # Check spatial alignment
        if (
            green_src.shape != nir_src.shape
            or green_src.transform != nir_src.transform
            or green_src.crs != nir_src.crs
        ):
            raise ValueError(
                f"Green and NIR rasters are not aligned for {year}."
            )

        # Read raster data
        green = green_src.read(1).astype("float32")
        nir = nir_src.read(1).astype("float32")

        # Identify valid pixels
        valid = np.isfinite(green) & np.isfinite(nir)

        if green_src.nodata is not None:
            valid &= green != green_src.nodata

        if nir_src.nodata is not None:
            valid &= nir != nir_src.nodata

        # Avoid division by zero
        denominator = green + nir
        valid &= denominator != 0

        # Initialize NDWI output
        ndwi = np.full(
            green.shape,
            NODATA_VALUE,
            dtype="float32"
        )

        # Calculate NDWI
        ndwi[valid] = (
            (green[valid] - nir[valid]) /
            denominator[valid]
        )

        # Prepare output metadata
        profile = green_src.profile.copy()

        profile.update(
            dtype="float32",
            count=1,
            nodata=NODATA_VALUE,
            compress="deflate"
        )

        # Save NDWI raster
        with rasterio.open(output_path, "w", **profile) as dst:
            dst.write(ndwi, 1)

    print(f"NDWI saved successfully: {output_path}")


# ==================================================
# 3. Process Selected Years
# ==================================================

if __name__ == "__main__":

    print("Alexandria Shoreline Monitoring")
    print("NDWI Calculation")
    print("=" * 50)

    print(f"Green input: {GREEN_DIR}")
    print(f"NIR input: {NIR_DIR}")
    print(f"Output: {OUTPUT_DIR}")

    for year in YEARS:
        calculate_ndwi(year)

    print("\nAll selected-year NDWI calculations completed.")
