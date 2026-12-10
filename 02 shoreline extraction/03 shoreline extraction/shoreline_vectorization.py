
from pathlib import Path

import geopandas as gpd
import pandas as pd

# Project structure:
# Project/
# ├── Data/
# │   ├── Shoreline_Candidates/
# │   └── ...
# └── Notebooks/
#     ├── shoreline_candidate_selection.py
#     └── shoreline_vectorization.py

PROJECT_DIR = Path(__file__).resolve().parents[1]

YEARS = [2018, 2020, 2022, 2024, 2026]

CANDIDATE_DIR = PROJECT_DIR / "Data" / "Shoreline_Candidates"
OUTPUT_DIR = PROJECT_DIR / "Data" / "Shoreline_Extraction"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "shorelines_by_sector_2018_2026.gpkg"

SECTOR_FILES = [
    PROJECT_DIR / "sectors.gpkg",
    PROJECT_DIR / "reference_sectors.gpkg",
    PROJECT_DIR / "Data" / "sectors.gpkg",
    PROJECT_DIR / "Data" / "reference_sectors.gpkg",
]


def find_sector_file():
    for path in SECTOR_FILES:
        if path.exists():
            return path

    raise FileNotFoundError(
        "Sector file not found. Put sectors.gpkg or "
        "reference_sectors.gpkg in the project root or Data folder."
    )


def find_sector_column(gdf):
    possible_names = [
        "sector", "sector_name", "name",
        "Name", "Sector", "SECTOR"
    ]

    for column in possible_names:
        if column in gdf.columns:
            return column

    raise ValueError(
        f"Cannot identify sector-name column. "
        f"Available columns: {list(gdf.columns)}"
    )


def main():

    sector_path = find_sector_file()

    print("Reading sectors:", sector_path)

    sectors = gpd.read_file(sector_path)

    if sectors.crs is None:
        raise ValueError("Sector file has no CRS.")

    sector_column = find_sector_column(sectors)

    sectors = sectors[
        [sector_column, sectors.geometry.name]
    ].copy()

    sectors = sectors.rename(
        columns={sector_column: "sector"}
    )

    all_results = []

    for year in YEARS:

        candidate_file = (
            CANDIDATE_DIR /
            f"shoreline_candidates_{year}.gpkg"
        )

        if not candidate_file.exists():
            print(f"WARNING: Missing candidates for {year}")
            continue

        print(f"\nProcessing {year}...")

        candidates = gpd.read_file(candidate_file)

        if candidates.crs is None:
            raise ValueError(
                f"Candidate file has no CRS: {candidate_file}"
            )

        if candidates.empty:
            print(f"No candidates for {year}")
            continue

        year_sectors = sectors.to_crs(candidates.crs)

        candidates = candidates[
            candidates.geometry.notna()
            & ~candidates.geometry.is_empty
        ].copy()

        candidates["year"] = year

        clipped = gpd.overlay(
            candidates,
            year_sectors,
            how="intersection",
            keep_geom_type=False
        )

        clipped = clipped[
            clipped.geometry.notna()
            & ~clipped.geometry.is_empty
        ].copy()

        clipped = clipped[
            clipped.geometry.geom_type.isin(
                ["LineString", "MultiLineString"]
            )
        ].copy()

        if clipped.empty:
            print(f"No shoreline lines found in sectors for {year}")
            continue

        clipped["year"] = year
        clipped["source_file"] = candidate_file.name

        all_results.append(clipped)

        print(
            f"{year}: {len(clipped)} line features retained"
        )

    if not all_results:
        raise RuntimeError(
            "No output generated. Check candidate files "
            "and sector polygons."
        )

    result = gpd.GeoDataFrame(
        pd.concat(all_results, ignore_index=True),
        geometry="geometry",
        crs=all_results[0].crs
    )

    result = result[
        result.geometry.length > 0
    ].copy()

    result.insert(
        0,
        "shoreline_id",
        [f"SH{i:05d}" for i in range(1, len(result) + 1)]
    )

    if OUTPUT_FILE.exists():
        OUTPUT_FILE.unlink()

    result.to_file(
        OUTPUT_FILE,
        layer="shorelines_by_sector",
        driver="GPKG"
    )

    print("\n========== RESULTS ==========")
    print("Output:", OUTPUT_FILE)
    print("CRS:", result.crs)
    print("Total features:", len(result))

    print("\nFeatures by year and sector:")

    summary = (
        result.groupby(["year", "sector"])
        .size()
        .reset_index(name="feature_count")
    )

    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
