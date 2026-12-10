# Preprocessing

## Overview

This stage prepares Sentinel-2 satellite imagery for shoreline extraction in the Alexandria Shoreline Monitoring project.

The preprocessing workflow calculates the Normalized Difference Water Index (NDWI), generates binary water masks, and checks raster consistency across the selected study years.

## Study Period

The analysis uses five selected years:

- 2018
- 2020
- 2022
- 2024
- 2026

Only these five years are included in the current biennial analysis.

## Input Data

The preprocessing scripts use the following Sentinel-2 bands:

- **B03 (Green):** Green spectral band.
- **B08 (NIR):** Near-Infrared spectral band.

The original raster files are stored separately in the `Raw Rasters` directory.

## Processing Workflow

### 1. Raster Quality Check

Script: `raster_quality_check.py`

Checks the availability and spatial consistency of the Green, NIR, NDWI, and Water Mask rasters for each selected year.

The checks include:

- File existence.
- Coordinate Reference System (CRS).
- Raster dimensions.
- Pixel resolution.
- Grid alignment using the raster transform.

**Output:** `raster_quality_check_report.csv`

### 2. NDWI Calculation

Script: `ndwi_calculation.py`

Calculates the Normalized Difference Water Index using:

\[
NDWI = \frac{Green - NIR}{Green + NIR}
\]

The calculation uses the Green (B03) and NIR (B08) bands.

**Output:** `ndwi_YEAR.tif` for each selected year.

### 3. Water Mask Generation

Script: `water_mask_generation.py`

Converts the NDWI rasters into binary water masks using a threshold of **0.0**.

Pixel classification:

| Value | Class |
|---|---|
| 1 | Water (NDWI > 0.0) |
| 0 | Land (NDWI ≤ 0.0) |
| 255 | NoData |

**Output:** `water_mask_YEAR.tif` for each selected year.

### 4. Visual Validation

Script: `water_mask_visual_validation.py`

Generates a visual comparison of the five water masks to support inspection of water and land classification.

**Output:** `water_mask_visual_validation.png`

Visual validation should be reviewed before the masks are considered final.

## Raster Specifications

| Property | Value |
|---|---|
| CRS | EPSG:32636 |
| Raster dimensions | 10980 × 10980 |
| Spatial resolution | 10 m |
| Selected years | 2018, 2020, 2022, 2024, 2026 |

## Software and Libraries

- Python
- NumPy
- Rasterio
- Pandas
- Matplotlib

## Execution Order

Run the scripts in the following order:

1. `raster_quality_check.py`
2. `ndwi_calculation.py`
3. `water_mask_generation.py`
4. `water_mask_visual_validation.py`

## Current Quality Check Results

The raster quality check was successfully completed for all five selected years.

- All Green, NIR, NDWI, and Water Mask files were found.
- All rasters use EPSG:32636.
- All rasters have dimensions of 10980 × 10980.
- All rasters have a spatial resolution of 10 m.
- All checked grids are aligned.

**Note:** Passing the raster quality checks confirms spatial consistency. It does not, by itself, confirm the accuracy of water classification. Visual inspection is a separate validation step.

## Next Stage

The validated water masks will be used as input for shoreline extraction and subsequent shoreline change analysis.
