import json
import os

from src.base_parser.parser_classes import Node, HierarchicalAnchor, HierarchicalRequirement, \
    HierarchicalRegion, leading_spaces
from src.constants import paths as PTH, keywords as KW

input_base = PTH.RESOURCES_FOLDER / "areas.wotw"
output_file = PTH.RESOURCES_FOLDER / "areas.json"


def read_file_without_comments(file_path):
    with open(file_path, 'r') as f:
        lines = []  # type: list[str]
        for line in f.readlines():
            if line.strip() and not line.lstrip().startswith("#"):
                lines.append(line.split("#")[0].rstrip())
    return lines


def parse_into_hierarchy(input_lines: list[str]) -> Node:
    root = Node("root")
    root.starting_spaces = -2

    def parse_node(parent: Node, current_index):
        node_index = current_index
        current_line = input_lines[node_index]

        while node_index < len(input_lines) and leading_spaces(current_line) == parent.starting_spaces + 2:
            node = Node(current_line)
            if current_line.endswith(":"):
                new_node_index = parse_node(node, node_index + 1)
                node_index = new_node_index
            else:
                node_index += 1
            if node_index < len(input_lines):
                current_line = input_lines[node_index]
            parent.children.append(node)

        return node_index

    parse_node(root, 0)
    return root


def parse_into_objects(structured_data: Node):
    top_level_object = {
        KW.REQUIREMENT + "s": [],
        KW.ANCHOR + "s": [],
        KW.REGION + "s": []
    }
    for c in structured_data.children:
        if c.data.startswith(KW.ANCHOR):
            top_level_object[KW.ANCHOR + "s"].append(HierarchicalAnchor(c).to_dict())
        elif c.data.startswith(KW.REQUIREMENT):
            top_level_object[KW.REQUIREMENT + "s"].append(HierarchicalRequirement(c).to_dict())
        elif c.data.startswith(KW.REGION):
            top_level_object[KW.REGION + "s"].append(HierarchicalRegion(c).to_dict())
    return top_level_object


def export_to_json(save_to_file: bool = False) -> dict:
    file_lines = read_file_without_comments(input_base)
    hierarchy = parse_into_hierarchy(file_lines)
    objects = parse_into_objects(hierarchy)

    if save_to_file:
        if output_file.exists():
            os.remove(output_file)
        with open(output_file, "x") as f:
            json.dump(objects, f)

    return objects


if __name__ == "__main__":
    export_to_json(save_to_file=True)
