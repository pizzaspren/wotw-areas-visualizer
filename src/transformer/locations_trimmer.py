import os

from src.constants import paths as PTH


input_locations = PTH.RESOURCES_FOLDER / "locations.csv"
output_locations = PTH.GENERATED_FOLDER / "locations-pickups.csv"


def load_data():
    with open(input_locations, "r") as f:
        data = [l.strip() for l in f.readlines()]
        return data

def save_data(data: list):
    if output_locations.exists():
        os.remove(output_locations)
    with open(output_locations, "x") as f:
        f.write("\n".join(data))


# CSV fields
node_identifier, zone, pickup_type, pickup_details, uber_group_name, uber_group, uber_id_name, uber_id, uber_state_value, x, y, map_x, map_y = range(13)

def trim_locations_in_data(input_data: list[str]) -> list[str]:
    """
    For each string in the input list, extract the following fields from a comma-separated list of values:

    - node_identifier (position 0)
    - map_x (position 11)
    - map_y (position 12)
    - uber_group (position 4)
    - uber_id (position 6)
    - uber_state_value (position 7)

    And construct a string following the format `node_identifier,map_x,map_y,uber_group|uber_id=uber_state_value`.

    In cases where `uber_state_value` is empty, use `1` instead.

    e.g.
    input: ["EastHollow.KwolokSwimRightEX, Kwoloks Hollow, SpiritLight, 50, kwoloksCavernThroneRoomGroup, 46462, smallExpA, 20780, , 161.5, -4244.8, 161.49835, -4244.7866"]
    output: ["EastHollow.KwolokSwimRightEX,161.49835,-4244.7866,46462|20780=1"]
    """
    trimmed_locations = []
    for line in input_data:
        line_values = line.split(",")
        uberstate = f"{line_values[uber_group].strip()}|{line_values[uber_id].strip()}"
        ub_value = line_values[uber_state_value].strip() if line_values[uber_state_value].strip() else 1
        trimmed_locations.append(",".join([line_values[node_identifier].strip(), line_values[map_x].strip(), line_values[map_y].strip(), f"{uberstate}={ub_value}"]))
    return trimmed_locations


def trim_locations():
    location_data = load_data()
    trimmed_locations = trim_locations_in_data(location_data)
    save_data(trimmed_locations)

if __name__ == "__main__":
    trim_locations()
