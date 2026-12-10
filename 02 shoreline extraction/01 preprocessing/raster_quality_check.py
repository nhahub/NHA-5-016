
from pathlib import Path
import rasterio
import pandas as pd

# ==========================================
# Alexandria Shoreline Monitoring
# Raster Quality Check
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parents[1]

GREEN_DIR = PROJECT_DIR / "Data" / "Raw Rasters" / "Green"
NIR_DIR = PROJECT_DIR / "Data" / "Raw Rasters" / "NIR"
NDWI_DIR = PROJECT_DIR / "Data" / "NDWI_Recalculated"
MASK_DIR = PROJECT_DIR / "Data" / "Water_Masks_Recalculated"

YEARS = [2018, 2020, 2022, 2024, 2026]

print("Alexandria Shoreline Monitoring")
print("Raster Quality Check")
print("=" * 60)

results = []

for year in YEARS:

    print(f"\nChecking year: {year}")

    files = {
        "Green": GREEN_DIR / f"green_band_{year}.tif",
        "NIR": NIR_DIR / f"nir_band_{year}.tif",
        "NDWI": NDWI_DIR / f"ndwi_{year}.tif",
        "Water_Mask": MASK_DIR / f"water_mask_{year}.tif"
    }

    year_data = {"year": year}
    raster_info = {}

    for name, file_path in files.items():

        if not file_path.exists():
            print(f"{name}: FILE NOT FOUND")
            year_data[f"{name}_exists"] = False
            continue

        with rasterio.open(file_path) as src:

            raster_info[name] = {
                "crs": src.crs,
                "width": src.width,
                "height": src.height,
                "transform": src.transform,
                "resolution": src.res,
                "bounds": src.bounds,
                "nodata": src.nodata
            }

            year_data[f"{name}_exists"] = True
            year_data[f"{name}_crs"] = str(src.crs)
            year_data[f"{name}_width"] = src.width
            year_data[f"{name}_height"] = src.height
            year_data[f"{name}_resolution"] = src.res

    reference = raster_info.get("Green")

    for name in ["NIR", "NDWI", "Water_Mask"]:

        current = raster_info.get(name)

        year_data[f"{name}_grid_match"] = (
            current is not None
            and reference is not None
            and current["crs"] == reference["crs"]
            and current["width"] == reference["width"]
            and current["height"] == reference["height"]
            and current["transform"] == reference["transform"]
        )

    if reference is not None:
        print(f"Green raster: {reference['width']} x {reference['height']}")
        print(f"CRS: {reference['crs']}")
        print(f"Resolution: {reference['resolution']}")

    for name in ["NIR", "NDWI", "Water_Mask"]:
        status = year_data[f"{name}_grid_match"]
        print(f"{name} grid match: {status}")

    results.append(year_data)

# Save quality check report
report = pd.DataFrame(results)

REPORT_DIR = PROJECT_DIR / "Data" / "Quality_Checks"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

report_path = REPORT_DIR / "raster_quality_check_report.csv"
report.to_csv(report_path, index=False)

print("\n" + "=" * 60)
print("Raster Quality Check Completed!")
print(f"Report saved to: {report_path}")

print("\nSummary:")
columns = [
    "year",
    "Green_exists",
    "NIR_exists",
    "NDWI_exists",
    "Water_Mask_exists",
    "NIR_grid_match",
    "NDWI_grid_match",
    "Water_Mask_grid_match"
]

print(report[columns].to_string(index=False))
