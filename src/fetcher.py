import os

import requests

from src import config
from src.constants import paths as PTH


areas_path = PTH.RESOURCES_FOLDER / "areas.wotw"
locations_path = PTH.RESOURCES_FOLDER / "locations.csv"


def fetch_areas():
    print("    Fetching areas.wotw...", end=" ", flush=True)
    get_req = requests.get(config.urls()['areas.wotw'], timeout=10)
    print("Fetched")
    if not get_req.ok:
        print(f"Could not fetch areas file: [{get_req.status_code}] {get_req.reason}")
        return
    get_req.encoding = "UTF-8"

    if areas_path.exists():
        os.remove(areas_path)

    print("    Storing  areas.wotw...", end=" ", flush=True)
    with open(areas_path, "w", encoding="UTF-8") as areas_wotw:
        areas_wotw.write(get_req.text)
    print("Stored")


def fetch_pickup_locations():
    print("   Fetching loc_data.csv...", end=" ", flush=True)
    get_req = requests.get(config.urls()['loc_data.csv'], timeout=10)
    print("Fetched")
    if not get_req.ok:
        print(f"Could not fetch locations file: [{get_req.status_code}] {get_req.reason}")
        return
    get_req.encoding = "UTF-8"

    if locations_path.exists():
        os.remove(locations_path)

    print("   Storing  locations.csv...", end=" ", flush=True)
    with open(locations_path, "w", encoding="UTF-8") as locations_csv:
        locations_csv.write(get_req.text)
    print("Stored")


if __name__ == "__main__":
    fetch_areas()
    fetch_pickup_locations()
