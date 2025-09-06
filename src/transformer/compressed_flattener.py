import json
import os

from src.constants import paths as PTH

input_compressed = PTH.GENERATED_FOLDER / "pathcompressed-areas.json"
output_flattened = PTH.GENERATED_FOLDER / "flattened-areas.json"

def load_data():
    with open(input_compressed, "r") as f:
        data = json.load(f)
        return data

def save_data(data: dict):
    if output_flattened.exists():
        os.remove(output_flattened)
    with open(output_flattened, "x") as f:
        json.dump(data, f)

def flatten(data: dict):
    """
    For each anchor in the input dict, raise the anchor name to act as a key.
    For each relation in the anchor, raise the connection name to act as a key and set the value to the `unsafe` difficulty:

    e.g.
    input: {'anchors': [{'name': 'Anchor1', 'connections': [{'name': 'Anchor2', 'unsafe': ['Bow'], 'ignored': ['ignored'] }] }] }
    output: {'anchors': [{'Anchor1': {'connections': {'Anchor2': ['Bow']} } }] }
    """
    for anchor in data['anchors']:
        relations = {}
        for kw in ['states', 'connections', 'pickups', 'quests', 'doors']:
            rel_group = anchor.pop(kw, [])
            for rel in rel_group:  # type: dict[str, list]
                if kw not in relations:
                    relations[kw] = dict()
                relations[kw][rel['name']] = rel['unsafe']
        key = anchor.pop('name')
        anchor[key] = relations
    return data


def compressed_to_flat():
    json_data = load_data()
    flattened_data = flatten(json_data)
    save_data(flattened_data)


if __name__ == "__main__":
    compressed_to_flat()
