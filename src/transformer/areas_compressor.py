import json
import os
from typing import Any

from src.constants import paths as PTH, keywords as KW, abilities as ABTY

input_json = PTH.GENERATED_FOLDER / "areas.json"

output_areas_file = PTH.GENERATED_FOLDER / "pathcompressed-areas.json"
output_locations_file = PTH.GENERATED_FOLDER / "locations-areas.csv"
output_states_file = PTH.GENERATED_FOLDER / "states.csv"

def save_compressed_data(data: dict):
    if output_areas_file.exists():
        os.remove(output_areas_file)
    with open(output_areas_file, "x") as f:
        json.dump(data, f)

def save_location_data(locations: list[str]):
    if output_locations_file.exists():
        os.remove(output_locations_file)
    with open(output_locations_file, "x") as f:
        f.write("\n".join(locations))

def save_states(states: list[str]):
    if output_states_file.exists():
        os.remove(output_states_file)
    with open(output_states_file, "x") as f:
        f.write("State name\n")
        f.write("\n".join(states))


def merge_difficulties_to_unsafe(subdict: dict):
    """
    Merge all difficulties together and simplify to "free" if available

    e.g. {'name': 'Example', 'moki': ['DoubleJump, Hammer'], 'gorlek': ['Hammer', 'Sword']} -> {'name': 'Example', 'unsafe': ['DoubleJump, Hammer', 'Hammer', 'Sword']}
    e.g. {'name': 'Example2', 'moki': ['DoubleJump, Hammer'], 'gorlek': ['Hammer', 'Sword'], 'kii': ['free']} -> {'name': 'Example2', 'unsafe': ['free']}
    """
    all_paths = set()
    for difficulty in KW.ALL_DIFF_LIST:
        diff_paths = subdict.pop(difficulty, [])
        if KW.FREE in diff_paths:
            all_paths = {KW.FREE}
            break
        all_paths.update(diff_paths)
    subdict[KW.DIFF_UNSAFE] = list(all_paths)

def compound_unsafe_requirements(subdict: dict):
    """
    Dealias requirements and remove repeated occurrences for every path in the difficulty dict.
    Paths requirements are alphabetically ordered.

    e.g. ['SwordSJump=1, Sentry, Keystone=2, Combat=Skeeto, Keystone=1'] -> ['Combat=Skeeto,Keystone=3,Sentry,Sword']
    e.g. ['Dash', 'DashBashChain'] -> ['Bash,Dash', 'Dash']
    """

    def dealias_reqs(reqlist: list):
        """
        For each requirement in the list, dealias it into its components.

        e.g. ['SwordSJump=2', 'Hammer', 'PauseHover', 'Unpopular'] -> ['Sword=2', 'Sentry=2', 'Hammer']
        """
        dealiased = []
        for r in reqlist:
            r_name, r_value = r.split("=")[0], 0
            if "=" in r:
                r_value = r.split("=")[1]
            for d_name in ABTY.dealias(r_name):
                dealiased.append(f"{d_name}={r_value}" if r_value else d_name)
        return dealiased

    def summarize_requirements(all_requirements):
        """
        Add up all the occurrences of each requirement. Returned combat requirement (if any) has a leading 'None+'

        e.g.
        input: ['Sentry=2', 'Combat=Skeeto', 'Damage=20', 'Hammer', 'Sentry', 'Damage=40', 'Combat=2xSlug']
        output: {'Sentry': 3, 'Combat': 'None+Skeeto+2xSlug', 'Damage': 60, 'Hammer': 1}
        """
        compounded_reqs = {}
        for req in all_requirements:
            if req in compounded_reqs:
                continue
            if "=" in req:
                reqname, reqcount = req.split("=")
                if reqname == KW.COMBAT:
                    compounded_reqs[reqname] = compounded_reqs.get(reqname, "None") + "+" + reqcount
                else:
                    compounded_reqs[reqname] = compounded_reqs.get(reqname, 0) + int(reqcount)
            else:
                compounded_reqs[req] = 1
        return compounded_reqs

    def rebuild_requirement(req_name, req_value):
        """
        Rebuild a requirement from a dict entry. Requirement names that have no relevance for the value have it removed.

        e.g. 'Sentry', 3 -> 'Sentry'
        e.g. 'Combat', 'None+Skeeto+2xSlug' -> 'Combat=Skeeto+2xSlug'
        e.g. 'Damage', 60 -> 'Damage=60'
        """
        if req_name == KW.COMBAT:
            return f"{req_name}={req_value.lstrip('None+')}"
        if req_name in [KW.BOSS, KW.DAMAGE, KW.KEYSTONE, KW.SPIRIT_LIGHT, KW.GORLEK_ORE]:
            return f"{req_name}={req_value}"
        return req_name

    compounded_paths = set()
    for path in subdict[KW.DIFF_UNSAFE]:
        all_reqs = dealias_reqs(path.split(", "))
        compounded_reqs = summarize_requirements(all_reqs)
        if not compounded_reqs:  # Dealiased into nothing e.g. ['PauseHover'] -> {}
            compounded_paths.add(KW.FREE)
            continue
        c_path_reqs = [rebuild_requirement(k, v) for k, v in compounded_reqs.items()]
        compounded_paths.add(",".join(sorted(c_path_reqs)))
    subdict[KW.DIFF_UNSAFE] = sorted(list(compounded_paths))

def reduce_to_subset_paths(subdict: dict):
    """
    Remove any paths that have a subset of the abilities already in the dict.
    Returns the path requirements sorted alphabetically.

    e.g. ["Water,Bash", "Water"] -> ["Water"]
    e.g. ["Dash,Bash", "Dash,Bash,Sword"] -> ["Bash,Dash"]
    """
    all_paths_as_sets = [set(p.split(",")) for p in subdict[KW.DIFF_UNSAFE]]
    unique_subpaths = []
    for pset in all_paths_as_sets:
        if any(otherset < pset for otherset in all_paths_as_sets):
            continue
        else:
            unique_subpaths.append(",".join(sorted(pset)))
    subdict[KW.DIFF_UNSAFE] = unique_subpaths

def compress_all(data: dict):
    anchor_location_data = [
        "node_identifier,map_x,map_y"
    ]
    found_toggles = set()
    for anchor in data['anchors']:
        anchor_location = anchor.pop('pos', '0,0')
        anchor_location_data.append(f"{anchor['name']},{anchor_location}")
        for attrs in ['pickups', 'connections', 'states', 'quests', 'doors']:
            for relation in anchor.get(attrs, []):
                if attrs in ['states', 'quests']:
                    found_toggles.add(relation['name'])
                merge_difficulties_to_unsafe(relation)
                compound_unsafe_requirements(relation)
                reduce_to_subset_paths(relation)

        anchor.pop('refills', None)
        anchor.pop('tprestriction', None)
        anchor.pop('flags', None)
    return data, anchor_location_data, list(sorted(found_toggles))


def json_to_compressed(json_data: dict[str, list[Any]]):
    compressed_data, loc_data, toggles = compress_all(json_data)
    save_compressed_data(compressed_data)
    save_location_data(loc_data)
    save_states(toggles)
