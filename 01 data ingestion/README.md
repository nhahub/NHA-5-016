# Data Ingestion

**Owner:** Asmaa Bahaa

## Purpose
This stage is responsible for collecting and preparing the satellite imagery required for the Alexandria Shoreline Monitoring project.

## Process
1. Access Sentinel-2 Level-2A satellite imagery through Microsoft Planetary Computer.
2. Retrieve imagery covering the Alexandria coastline for the study period (2018–2026).
3. Select the required Green (B03) and Near-Infrared (B08) spectral bands.
4. Download and organize the satellite imagery for the selected study years: 2018, 2020, 2022, 2024, and 2026.
5. Preprocess and prepare the raster datasets for shoreline extraction.
6. Maintain the original raw satellite imagery and document the data ingestion workflow.

## Main Outputs
- Downloaded Sentinel-2 satellite imagery.
- Green Band (B03) raster datasets.
- Near-Infrared Band (B08) raster datasets.
- Data ingestion scripts.
- Technical documentation.

## Raw Data Storage

The original satellite raster files (`.tif`) are stored externally on Google Drive because of their large file sizes, which exceed GitHub's recommended limits for regular file uploads.

**Raw data includes:**
- Green Band (B03): 2018, 2020, 2022, 2024, 2026.
- Near-Infrared Band (B08): 2018, 2020, 2022, 2024, 2026.

[**Storage location**]([PASTE_YOUR_GOOGLE_DRIVE_LINK_HERE](https://drive.google.com/drive/folders/1UQKcyfJe8R2YeF907vMNBKznWVL9tH_i?usp=sharing))

**Note:** The GitHub repository contains the data ingestion scripts, processing workflows, and relevant documentation. The original raster datasets are maintained in Google Drive and can be accessed through the link above.
