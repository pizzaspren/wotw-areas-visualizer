import json
import math

from src import config
from src.constants import paths as PTH, abilities as ABTY, keywords as KW
from src.visualizer.network.network import Network
from src.visualizer.plotter.plotter import Plotter
from src.visualizer.controller import VisualizationController

edges_file = PTH.GENERATED_FOLDER / "edges.csv"
states_file = PTH.GENERATED_FOLDER / "states.csv"
anchor_positions_file  = PTH.GENERATED_FOLDER / "locations-areas.csv"
pickups_positions_file  = PTH.GENERATED_FOLDER / "locations-pickups.csv"
relations_file = PTH.GENERATED_FOLDER / "flattened-areas.json"

SCALE_FACTOR = 8

def load_relations():
    with open(relations_file, "r") as f:
        return json.load(f)

def load_positions_from_file(file):
    positions = {}
    with open(file, "r") as f:
        for line in f.readlines()[1:]:
            name, pos1, pos2, *ubs = line.strip().split(",")
            if pos1 == "0" or pos2 == "0":
                continue
            positions[name] = (float(pos1) / SCALE_FACTOR, float(pos2) / SCALE_FACTOR, ubs)
    return positions

def load_states():
    with open(states_file, "r") as f:
        return [line.strip() for line in f.readlines()[1:]]


def plot():
    spawn_anchor = config.visualizer_defaults().get('Spawn')
    ignored_keywords = config.visualizer_defaults().get('IgnoredKeywords')
    preset_states = config.visualizer_defaults().get('PresetStates')

    controller = VisualizationController(spawn_anchor, ignored_keywords, preset_states)
    controller.set_relations(load_relations())
    controller.set_anchors(load_positions_from_file(anchor_positions_file))
    controller.set_pickups(load_positions_from_file(pickups_positions_file))
    controller.set_states(load_states())

    controller.plot()


if __name__ == "__main__":
    plot()
