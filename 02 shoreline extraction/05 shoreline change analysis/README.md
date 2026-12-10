# Shoreline Change Analysis

## Overview

This directory contains the shoreline change rate calculations and statistical summaries generated from the validated transect measurements for the Alexandria Shoreline Monitoring Project.

The analysis covers five selected observation years: **2018, 2020, 2022, 2024, and 2026**, and evaluates shoreline movement across three coastal sectors: Eastern Harbour, Corniche Infill, and Montaza Bay.

Two complementary methods are used:

- **End Point Rate (EPR):** Measures the average annual shoreline movement between the earliest and latest available observations.
- **Linear Regression (LR):** Estimates the annual shoreline change rate by fitting a linear trend through the available shoreline positions across all observation years.

## Files Description

### 1. `transect_EPR_2018_2026_REVISED.csv`

Contains the revised End Point Rate (EPR) calculations for individual transects.

- Records shoreline displacement between 2018 and 2026.
- Calculates the annual rate of shoreline movement in metres per year (m/year).
- Includes transect-level erosion, stability, and accretion classifications.
- Uses the revised transect validation results.

### 2. `transect_linear_trend_2018_2026_REVISED.csv`

Contains the revised linear regression results for individual transects.

- Calculates shoreline change rates using linear regression across the five observation years.
- Uses all available shoreline positions for each transect.
- Provides an alternative estimate of annual shoreline movement.
- Includes transect-level change classifications and trend statistics.

### 3. `EPR_summary_by_sector_2018_2026_REVISED.csv`

Provides aggregated EPR statistics for the three coastal sectors.

- Summarizes the number of analyzed transects per sector.
- Reports mean and median shoreline change rates.
- Includes the distribution of erosion, stable, and accretion classifications.
- Supports comparisons of shoreline change between coastal sectors.

### 4. `linear_trend_summary_by_sector_2018_2026_REVISED.csv`

Provides aggregated linear regression statistics by coastal sector.

- Summarizes the number of transects analyzed in each sector.
- Reports mean and median linear trend rates.
- Includes erosion, stability, and accretion classifications.
- Enables comparison of long-term shoreline movement across the study area.

### 5. `EPR_summary_SENSITIVITY_excluding_2024_suspects.csv`

Contains the EPR sector-level sensitivity analysis after excluding transects identified as potentially affected by uncertain 2024 shoreline positions.

- Recalculates sector-level EPR statistics without the flagged transects.
- Evaluates the influence of uncertain 2024 observations on the results.
- Provides a comparison with the main EPR analysis.
- Helps assess the robustness of the calculated shoreline change rates.

### 6. `trend_summary_SENSITIVITY_excluding_2024_suspects.csv`

Contains the linear regression sector-level sensitivity analysis after excluding the potentially affected transects.

- Recalculates linear trend statistics for the remaining transects.
- Evaluates the influence of uncertain 2024 observations on the regression results.
- Supports comparison with the main linear trend analysis.
- Helps determine whether the overall sector-level trends are sensitive to the flagged observations.

## Methodological Notes

- The analysis uses five observation years: 2018, 2020, 2022, 2024, and 2026.
- Transect-level calculations are based on the revised and validated transect measurements.
- EPR measures the average rate of change between the first and last observation years.
- Linear regression uses the available observations across all five years to estimate the overall trend.
- Both methods report shoreline change rates in metres per year (m/year).
- Sensitivity analyses exclude the identified 2024 suspect transects to assess the influence of uncertain observations on the final results.
- The main analysis files retain the original validated dataset; sensitivity analysis files provide a separate comparison rather than replacing the main results.

## Output Role in the Project

This directory contains the main quantitative results of the shoreline change assessment.

The outputs support:

- Identifying areas experiencing erosion and accretion.
- Evaluating shoreline stability.
- Comparing shoreline change patterns across the three coastal sectors.
- Comparing endpoint-based and regression-based change rates.
- Assessing the reliability of the results through sensitivity analysis.

These results provide the quantitative foundation for the project's subsequent interpretation, visualization, and reporting stages.
