# Shoreline Extraction

## Overview

This directory contains the scripts, notebook, spatial reference files, and extracted shoreline outputs for the Alexandria Shoreline Monitoring project.

The shoreline extraction workflow uses the processed NDWI rasters and water masks to identify and generate shoreline vectors for five selected years: **2018, 2020, 2022, 2024, and 2026**.

## Study Area

The study area is divided into three coastal sectors:

1. Eastern Harbour
2. Corniche Infill
3. Montaza Bay

The sector boundaries are stored in GeoPackage format and are used to organize and analyze shoreline features by sector.

## Files and Scripts

### 1. Main Extraction Notebook

`shoreline_extraction_2018_2026.ipynb`

The main notebook coordinates the shoreline extraction workflow across the five selected years.

### 2. Shoreline Candidate Selection

`shoreline_candidate_selection.py`

Contains the candidate selection step used to identify potential shoreline locations from the processed water-related raster data.

### 3. Shoreline Vectorization

`shoreline_vectorization.py`

Converts the selected shoreline candidates into vector geometries for spatial analysis and storage.

## Spatial Reference Files

| File | Description |
|---|---|
| `sectors.gpkg` | Spatial boundaries of the three study sectors. |
| `reference_sectors.gpkg` | Reference sector boundaries used in the extraction workflow. |

## Extracted Shoreline Output

`shorelines_by_sector_ANALYSIS_2018_2026_v2.gpkg`

Contains the extracted shoreline vector data organized by study sector and selected year.

The output supports subsequent transect-based shoreline change analysis.

## Analysis Period

| Year | Included |
|---|---|
| 2018 | Yes |
| 2020 | Yes |
| 2022 | Yes |
| 2024 | Yes |
| 2026 | Yes |

The project follows a biennial five-year analysis design rather than an annual time series.

## Coordinate Reference System

The spatial datasets use:

- **CRS:** EPSG:32636
- **Coordinate system:** WGS 84 / UTM Zone 36N

## Workflow Position

This stage follows preprocessing and water mask generation.

**Input:** Processed NDWI rasters and water masks.

**Output:** Shoreline vector geometries for the selected years and study sectors.

The extracted shorelines are subsequently used in transect generation, shoreline position measurement, and shoreline change analysis.
