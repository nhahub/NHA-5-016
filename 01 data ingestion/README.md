# Data Ingestion

**Owner:** Asmaa Bahaa

## Purpose

This stage is responsible for collecting and preparing the satellite imagery required for the Alexandria Shoreline Monitoring project. It provides the original Sentinel-2 satellite data used in the subsequent preprocessing and shoreline extraction stages.

## Data Source

- **Platform:** Microsoft Planetary Computer
- **Dataset:** Sentinel-2 Level-2A (L2A)
- **Study Area:** Alexandria coastline, Egypt
- **Acquisition Period:** June 1 – August 31
- **Study Years:** 2018, 2020, 2022, 2024, and 2026
- **Spatial Resolution:** 10 meters

## Process

1. Access Sentinel-2 Level-2A satellite imagery through Microsoft Planetary Computer.
2. Retrieve imagery covering the Alexandria coastline for the selected study years.
3. Select the required spectral bands:
   - **B03 (Green):** Green spectral band.
   - **B08 (NIR):** Near-Infrared spectral band.
4. Download and organize the Green and NIR raster datasets for 2018, 2020, 2022, 2024, and 2026.
5. Prepare the raster datasets for the preprocessing stage and subsequent shoreline extraction.
6. Preserve the original raw satellite imagery and document the data ingestion workflow.

## Main Outputs

- Downloaded Sentinel-2 satellite imagery.
- Green Band (B03) raster datasets.
- Near-Infrared Band (B08) raster datasets.
- Data ingestion scripts.
- Technical documentation.

## Project Files

| File | Description |
|---|---|
| `Data_Ingestion.py` | Script for accessing, retrieving, and downloading the required Sentinel-2 imagery. |

## Raw Data Storage

The original satellite raster files (`.tif`) are stored externally on Google Drive because of their large file sizes, which exceed GitHub's recommended limits for regular file uploads.

**Raw data includes:**

- **Green Band (B03):** 2018, 2020, 2022, 2024, and 2026.
- **Near-Infrared Band (B08):** 2018, 2020, 2022, 2024, and 2026.

**[Storage Location](https://drive.google.com/drive/folders/1UQKcyfJe8R2YeF907vMNBKznWVL9tH_i?usp=sharing)**

**Note:** The GitHub repository contains the data ingestion scripts, processing workflows, and relevant documentation. The original raster datasets are maintained in Google Drive and can be accessed through the link above.

## Main Libraries

- `pystac_client`
- `planetary_computer`
- `requests`
- `rasterio`
