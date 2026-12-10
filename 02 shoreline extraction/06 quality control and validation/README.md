# Quality Control and Validation

## Overview

This directory contains the quality control (QC), diagnostic, and validation files used to assess the reliability of the shoreline change analysis in the Alexandria Shoreline Monitoring Project.

The quality control process focuses on three main aspects:

1. **Baseline validation:** Checking the completeness and spatial consistency of the transect reference geometries.
2. **2024 shoreline uncertainty assessment:** Investigating potentially unreliable 2024 shoreline positions and their influence on nearby transects.
3. **Transect orientation validation:** Evaluating land-water relationships and validating transects before including them in the shoreline change calculations.

These checks help identify unreliable measurements, investigate unusual spatial patterns, and document the decisions made during the final analysis.

## Files Description

### 1. `ALL_TRANSECTS_BASELINE_AUDIT.csv`

Contains the baseline validation results for all generated transects.

- Checks the completeness of the transect baseline geometries.
- Identifies missing or invalid baseline records.
- Supports verification of the spatial reference used for transect-based measurements.
- Provides an overall baseline quality assessment.

### 2. `FINAL_2024_SUSPECT_TRANSECTS_AUDIT.csv`

Contains the final review of transects associated with potentially uncertain 2024 shoreline positions.

- Identifies transects flagged during the 2024 shoreline review.
- Records their inclusion or exclusion status in the EPR and linear trend datasets.
- Documents the review decisions and treatment of uncertain observations.
- Supports traceability of the final analysis decisions.

### 3. `suspect_2024_direct_spatial_distance_audit.csv`

Contains the direct spatial distance assessment of the potentially suspect 2024 transects.

- Examines the spatial displacement of flagged transect positions.
- Helps identify unusually large positional differences.
- Supports investigation of potential shoreline extraction inconsistencies.
- Provides evidence for reviewing uncertain 2024 measurements.

### 4. `nearby_transects_2024_suspect_segments_audit.csv`

Contains the spatial comparison of nearby transects associated with the suspect 2024 shoreline segments.

- Examines neighboring transects around the flagged locations.
- Helps determine whether unusual displacement patterns affect individual transects or nearby segments.
- Supports the investigation of local spatial inconsistencies.
- Provides additional context for the 2024 uncertainty assessment.

### 5. `transect_orientation_multidistance_diagnostic.csv`

Contains the transect orientation diagnostic results evaluated at multiple distances.

- Examines land-water relationships along transects at different sampling distances.
- Helps identify orientation inconsistencies.
- Supports the identification of transects with ambiguous or unreliable land-water profiles.
- Provides diagnostic evidence for orientation validation.

### 6. `transect_orientation_neighborhood_diagnostic.csv`

Contains the neighborhood-based transect orientation assessment.

- Compares orientation patterns between neighboring transects.
- Identifies inconsistencies in the original orientation classifications.
- Supports the review of transects with unusual local spatial patterns.
- Helps distinguish isolated orientation issues from broader neighborhood inconsistencies.

### 7. `rejected_transects_local_water_profiles.csv`

Contains diagnostic information for transects rejected during the local water-profile assessment.

- Examines the local land-water profile along rejected transects.
- Documents cases where a clear shoreline boundary could not be confirmed.
- Supports decisions to exclude unreliable transects from the final analysis.

### 8. `rejected_transects_sea_connectivity.csv`

Contains the sea-connectivity assessment for transects that failed or required further review during validation.

- Examines whether identified water areas are spatially connected to the sea.
- Helps distinguish actual coastal water from isolated inland water features.
- Supports the validation of shoreline boundary identification.
- Provides additional evidence for transect acceptance or rejection decisions.

### 9. `recovered_transects_EPR_trend_metrics.csv`

Contains the shoreline change metrics for transects recovered during the revised validation process.

- Documents transects reconsidered after additional local water-profile and sea-connectivity checks.
- Includes their corresponding EPR and linear trend measurements.
- Supports the assessment of recovered transects before their inclusion in the revised analysis.
- Provides traceability for changes between the original and revised transect datasets.

## Quality Control Methodology

The validation process combines geometric checks, spatial comparisons, local water-profile assessment, and sea-connectivity analysis.

The main steps include:

1. Checking the completeness and consistency of the baseline transects.
2. Investigating unusual 2024 shoreline displacements.
3. Comparing suspect transects with nearby shoreline segments.
4. Evaluating land-water orientation at multiple distances.
5. Comparing transect orientations with neighboring transects.
6. Assessing local water profiles and connectivity to the sea.
7. Reviewing rejected and recovered transects before finalizing the analysis dataset.

## Output Role in the Project

This directory provides the supporting evidence behind the quality control decisions applied to the shoreline change analysis.

The outputs help ensure that:

- Transect geometries are suitable for shoreline displacement measurements.
- Uncertain 2024 observations are investigated rather than automatically accepted.
- Transect orientation is consistent with the local land-water relationship.
- Rejected and recovered transects have documented validation evidence.
- The revised EPR and linear regression results are based on a reviewed dataset.

The files also provide an audit trail that allows the validation decisions and resulting changes to be reviewed and reproduced.
