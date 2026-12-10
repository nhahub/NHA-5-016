# Raw Satellite Rasters

## Purpose

This folder represents the original Sentinel-2 raster datasets collected during the Data Ingestion stage. These datasets serve as the primary input for NDWI calculation, water mask generation, and shoreline extraction.

## Data Organization

The folder contains Green and Near-Infrared raster files for the five selected study years.

| Filename | Description |
|---|---|
| `green_band_2018.tif` | Sentinel-2 B03 Green band – 2018 |
| `nir_band_2018.tif` | Sentinel-2 B08 NIR band – 2018 |
| `green_band_2020.tif` | Sentinel-2 B03 Green band – 2020 |
| `nir_band_2020.tif` | Sentinel-2 B08 NIR band – 2020 |
| `green_band_2022.tif` | Sentinel-2 B03 Green band – 2022 |
| `nir_band_2022.tif` | Sentinel-2 B08 NIR band – 2022 |
| `green_band_2024.tif` | Sentinel-2 B03 Green band – 2024 |
| `nir_band_2024.tif` | Sentinel-2 B08 NIR band – 2024 |
| `green_band_2026.tif` | Sentinel-2 B03 Green band – 2026 |
| `nir_band_2026.tif` | Sentinel-2 B08 NIR band – 2026 |

## Raster Specifications

- **Format:** GeoTIFF (`.tif`)
- **Coordinate Reference System:** EPSG:32636
- **Spatial Resolution:** 10 meters
- **Raster Dimensions:** 10,980 × 10,980 pixels
- **Green Band:** B03
- **Near-Infrared Band:** B08

## Usage

The Green and NIR bands are used to calculate the Normalized Difference Water Index (NDWI):

\[
NDWI = \frac{Green-NIR}{Green+NIR}
\]

The resulting NDWI rasters are then used to generate binary water masks, which support the shoreline extraction process.

## Data Access

Due to the large file sizes, the original raster datasets are hosted on Google Drive rather than uploaded directly to GitHub.

For access to the original datasets, refer to:

**[Access Raw Satellite Rasters on Google Drive](https://drive.google.com/drive/folders/1UQKcyfJe8R2YeF907vMNBKznWVL9tH_i?usp=sharing)**

## Data Integrity

The original raster files are preserved without modification. Processed NDWI rasters and water masks are maintained separately in the preprocessing outputs to keep the raw input data distinct from derived datasets.
