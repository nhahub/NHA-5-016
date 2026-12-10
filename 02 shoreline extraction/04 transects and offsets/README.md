# Transects and Offsets

## Overview

This directory contains the experimental transect geometries, shoreline displacement measurements, and transect orientation assessment used in the Alexandria Shoreline Monitoring Project.

The transects provide a consistent spatial reference for measuring shoreline movement across the five selected observation years: **2018, 2020, 2022, 2024, and 2026**.

## Files Description

### 1. `experimental_transects_2022_100m.gpkg`

A GeoPackage containing the experimental transect geometries generated using the 2022 shoreline as the reference.

- Contains transects spaced at 100 m intervals.
- Uses the projected coordinate reference system EPSG:32636.
- Provides the spatial framework for measuring shoreline displacement.
- Serves as the reference geometry for subsequent transect-based analysis.

### 2. `transect_offsets_from_2022.csv`

Contains shoreline displacement measurements calculated relative to the 2022 reference shoreline.

- Records the distance offsets for each transect.
- Supports comparisons between the selected observation years.
- Provides input measurements for shoreline change calculations, including End Point Rate (EPR) and Linear Regression (LR) analysis.

### 3. `transect_water_land_orientation_REVISED.csv`

Contains the revised water-land orientation assessment for individual transects.

- Identifies the spatial relationship between land and water along each transect.
- Includes revised orientation classifications.
- Incorporates the results of local water-profile and sea-connectivity checks.
- Supports the identification of valid transects and the exclusion or review of uncertain cases.

### 4. `transect_orientation_original_vs_neighborhood_audit.csv`

Contains an audit comparing the original transect orientation classifications with the neighborhood-based assessment.

- Compares original and revised orientation results.
- Documents changes identified during the orientation review.
- Helps assess the consistency of transect direction across neighboring transects.
- Provides supporting evidence for the revised transect validation process.

## Methodological Notes

- Transects are referenced to the 2022 shoreline.
- Shoreline displacement measurements are evaluated across 2018, 2020, 2022, 2024, and 2026.
- The revised orientation assessment is used to support transect validation before calculating shoreline change rates.
- The original orientation classifications are retained for comparison and audit purposes.

## Output Role in the Project

This directory provides the transect reference geometries, displacement measurements, and orientation validation records required for the subsequent shoreline change analysis.

These files support the calculation and interpretation of shoreline movement and the assessment of erosion, stability, and accretion across the three Alexandria coastal sectors.
