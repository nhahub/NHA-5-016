
from pathlib import Path
import numpy as np
import rasterio

# ==========================================
# Alexandria Shoreline Monitoring
# Water Mask Generation
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parents[1]

INPUT_DIR = PROJECT_DIR / "Data" / "NDWI_Recalculated"
OUTPUT_DIR = PROJECT_DIR / "Data" / "Water_Masks_Recalculated"

YEARS = [2018, 2020, 2022, 2024, 2026]
NDWI_THRESHOLD = 0.0

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("Alexandria Shoreline Monitoring")
print("Water Mask Generation")
print("=" * 50)

print(f"NDWI input: {INPUT_DIR}")
print(f"Output: {OUTPUT_DIR}")

for year in YEARS:

    input_file = INPUT_DIR / f"ndwi_{year}.tif"
    output_file = OUTPUT_DIR / f"water_mask_{year}.tif"

    print(f"\nProcessing year: {year}")

    if not input_file.exists():
        print(f"ERROR: NDWI file not found: {input_file}")
        continue

    with rasterio.open(input_file) as src:

        ndwi = src.read(1)
        profile = src.profile.copy()
        nodata = src.nodata

        # Identify valid pixels
        valid_pixels = np.isfinite(ndwi)

        if nodata is not None:
            valid_pixels &= ndwi != nodata

        # Generate water mask:
        # 1 = Water
        # 0 = Land
        # 255 = NoData

        water_mask = np.full(
            ndwi.shape,
            255,
            dtype=np.uint8
        )

        water_mask[valid_pixels & (ndwi > NDWI_THRESHOLD)] = 1
        water_mask[valid_pixels & (ndwi <= NDWI_THRESHOLD)] = 0

        profile.update(
            dtype=rasterio.uint8,
            count=1,
            nodata=255,
            compress="lzw"
        )

        with rasterio.open(output_file, "w", **profile) as dst:
            dst.write(water_mask, 1)

    print(f"Water Mask saved successfully: {output_file}")

print("\n" + "=" * 50)
print("Water Mask Generation Completed!")
