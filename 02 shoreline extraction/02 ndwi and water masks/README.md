# NDWI and Water Masks

## Overview

This directory contains the NDWI rasters and corresponding water masks generated during the preprocessing stage of the Alexandria Shoreline Monitoring project.

The outputs cover five selected years: **2018, 2020, 2022, 2024, and 2026**.

## 1. NDWI Outputs

The Normalized Difference Water Index (NDWI) is calculated using Sentinel-2 Green (B03) and Near-Infrared (B08) bands.

**Formula:**

\[
NDWI = \frac{Green - NIR}{Green + NIR}
\]

NDWI helps distinguish water surfaces from land based on their spectral characteristics.

### Generated Files

| Year | Output File |
|---|---|
| 2018 | `ndwi_2018.tif` |
| 2020 | `ndwi_2020.tif` |
| 2022 | `ndwi_2022.tif` |
| 2024 | `ndwi_2024.tif` |
| 2026 | `ndwi_2026.tif` |

**Storage Location:** [Access NDWI Rasters](https://drive.google.com/drive/folders/1svZDvh5AJgvnWA__30KFC2wo7l_dpOma?usp=sharing)

## 2. Water Mask Outputs

The NDWI rasters are converted into binary water masks using a threshold of **0.0**.

### Classification

| Pixel Value | Meaning |
|---|---|
| 1 | Water (NDWI > 0.0) |
| 0 | Land (NDWI ≤ 0.0) |
| 255 | NoData |

### Generated Files

| Year | Output File |
|---|---|
| 2018 | `water_mask_2018.tif` |
| 2020 | `water_mask_2020.tif` |
| 2022 | `water_mask_2022.tif` |
| 2024 | `water_mask_2024.tif` |
| 2026 | `water_mask_2026.tif` |

**Storage Location:** [Access Water Mask Rasters](https://drive.google.com/drive/folders/1EGEwZgrnRc6_qXb_8u5oXivSsg8Sm0yH?usp=sharing)

## 3. Raster Specifications

| Property | Value |
|---|---|
| Coordinate Reference System | EPSG:32636 |
| Raster Dimensions | 10980 × 10980 |
| Spatial Resolution | 10 m |
| Input Bands | Sentinel-2 B03 and B08 |
| Selected Years | 2018, 2020, 2022, 2024, 2026 |

## 4. Quality Check Results

The generated NDWI and water mask rasters passed the spatial consistency checks for all five selected years.

The quality check confirmed:

- All expected Green, NIR, NDWI, and Water Mask files exist.
- All rasters use EPSG:32636.
- All rasters have matching dimensions of 10980 × 10980.
- All rasters have a spatial resolution of 10 m.
- All checked raster grids are aligned.

The detailed report is generated as:

`raster_quality_check_report.csv`

## 5. Storage Location

Due to the large size of GeoTIFF raster files, the original and processed raster datasets are maintained in Google Drive.

**Complete Project Raster Data:** [Access Google Drive Storage](https://drive.google.com/drive/folders/1UQKcyfJe8R2YeF907vMNBKznWVL9tH_i?usp=sharing)

## 6. Next Stage

The water masks will be used as input for shoreline extraction, followed by shoreline change analysis across the selected study years.

**Note:** Passing spatial quality checks confirms raster alignment and consistency, but does not independently establish the accuracy of water classification. Visual validation should be reviewed separately.
