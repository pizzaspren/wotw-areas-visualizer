import os

from src.fetcher import fetch_areas, fetch_pickup_locations
from src.base_parser.json_exporter import export_to_json, input_base
from src.transformer.areas_compressor import json_to_compressed, input_json
from src.transformer.compressed_flattener import compressed_to_flat, input_compressed, output_flattened

from src.transformer.locations_trimmer import trim_locations, input_locations, output_locations

def fetch_base(force=False):
    if not input_base.exists() or force:
        print("   No base areas.wotw, fetching")
        fetch_areas()

def process_to_json(force=False):
    fetch_base(force)
    print("   Exporting areas.wotw to json...")
    return export_to_json()

def process_to_json_compressed(force=False):
    json_data = process_to_json(force)
    print("  Compressing json...")
    json_to_compressed(json_data)

def process_to_json_flattened(force=False):
    if not output_flattened.exists() or force:
        print(" No flattened json, flattening")
        if not input_compressed.exists() or force:
            print("  No compressed json, compressing")
            process_to_json_compressed(force)
        compressed_to_flat()

def pickup_locations_to_trimmed(force=False):
    if not output_locations.exists() or force:
        print(" No trimmed locations.csv, trimming")
        if not input_locations.exists() or force:
            print("  No base locations.csv, fetching")
            fetch_pickup_locations()
        trim_locations()

def fetch_and_process(force=False):
    if force:
        print("Forced fetch and processing")
    else:
        print("Argument '--force-download' not present. Will reuse existing files if available.")
    print("="*20)
    process_to_json_flattened(force)
    pickup_locations_to_trimmed(force)


if __name__ == "__main__":
    fetch_and_process()
