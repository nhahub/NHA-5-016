
from pathlib import Path
import numpy as np
import rasterio
import matplotlib.pyplot as plt
from rasterio.enums import Resampling
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

# ==========================================
# Alexandria Shoreline Monitoring
# Water Mask Visual Validation
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parents[1]
MASK_DIR = PROJECT_DIR / "Data" / "Water_Masks_Recalculated"
OUTPUT_DIR = PROJECT_DIR / "Data" / "Quality_Checks"

YEARS = [2018, 2020, 2022, 2024, 2026]
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

fig, axes = plt.subplots(2, 3, figsize=(16, 10))
axes = axes.flatten()

# 0 = Land, 1 = Water, 255 = NoData
cmap = ListedColormap(["#D8C39A", "#247BA0"])
cmap.set_bad(color="#FFFFFF")

legend_items = [
    Patch(facecolor="#D8C39A", label="Land (0)"),
    Patch(facecolor="#247BA0", label="Water (1)"),
    Patch(facecolor="#FFFFFF", edgecolor="gray", label="NoData (255)")
]

print("Water Mask Visual Validation")
print("=" * 50)

for i, year in enumerate(YEARS):

    mask_path = MASK_DIR / f"water_mask_{year}.tif"
    ax = axes[i]

    if not mask_path.exists():
        ax.set_title(f"{year} - FILE NOT FOUND")
        ax.axis("off")
        print(f"{year}: File not found")
        continue

    with rasterio.open(mask_path) as src:

        # Downsample for faster display, preserving class values
        mask = src.read(
            1,
            out_shape=(1500, 1500),
            resampling=Resampling.nearest
        )

        nodata = src.nodata

    display_mask = np.ma.masked_equal(mask, nodata if nodata is not None else 255)

    ax.imshow(
        display_mask,
        cmap=cmap,
        vmin=0,
        vmax=1,
        interpolation="nearest"
    )

    ax.set_title(f"Water Mask - {year}")
    ax.axis("off")

    valid = mask != (nodata if nodata is not None else 255)
    water_pct = (np.sum(mask == 1) / np.sum(valid) * 100) if np.any(valid) else 0
    land_pct = (np.sum(mask == 0) / np.sum(valid) * 100) if np.any(valid) else 0

    print(
        f"{year}: Water = {water_pct:.2f}% | "
        f"Land = {land_pct:.2f}%"
    )

# Remove unused sixth panel
axes[5].axis("off")

fig.suptitle(
    "Alexandria Shoreline Monitoring - Water Masks",
    fontsize=16
)

fig.legend(
    handles=legend_items,
    loc="lower center",
    ncol=3
)

plt.tight_layout(rect=[0, 0.07, 1, 0.94])

output_path = OUTPUT_DIR / "water_mask_visual_validation.png"
plt.savefig(output_path, dpi=200, bbox_inches="tight")

print("\nValidation image saved to:")
print(output_path)

plt.show()
