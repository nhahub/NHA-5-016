import os
from pystac_client import Client
import planetary_computer
import requests

OUTPUT_DIR = "./data/raw_rasters"
ALEX_BBOX = [29.8, 31.1, 30.1, 31.3]
YEARS = range(2018, 2027)


def download_sentinel_data():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    catalog = Client.open(
        "https://planetarycomputer.microsoft.com/api/stac/v1",
        modifier=planetary_computer.sign_inplace
    )

    for year in YEARS:
        print(f"\nProcessing summer data for {year}...")
        date_range = f"{year}-06-01/{year}-08-31"

        search = catalog.search(
            collections=["sentinel-2-l2a"],
            bbox=ALEX_BBOX,
            datetime=date_range,
            query={"eo:cloud_cover": {"lt": 10}}
        )

        items = search.item_collection()
        print(f"Found {len(items)} matching scenes for {year}.")

        if len(items) > 0:
            target_item = items[0]
            print(f"Selected Item ID: {target_item.id}")

            target_bands = {
                "B03": f"green_band_{year}.tif",
                "B08": f"nir_band_{year}.tif"
            }

            for band_key, file_name in target_bands.items():
                raw_url = target_item.assets[band_key].href
                signed_url = planetary_computer.sign(raw_url)
                file_path = os.path.join(OUTPUT_DIR, file_name)

                if os.path.exists(file_path):
                    print(f"File {file_name} already exists. Skipping.")
                    continue

                print(f"Downloading {band_key} for {year}...")
                response = requests.get(signed_url)

                with open(file_path, "wb") as f:
                    f.write(response.content)

                print(f"Successfully saved: {file_name}")
        else:
            print(f"No matching scenes found for {year}.")

    print("\nPipeline execution completed successfully.")


if __name__ == "__main__":
    download_sentinel_data()