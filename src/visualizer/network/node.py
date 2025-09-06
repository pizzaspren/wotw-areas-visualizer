class Node:

    def __init__(self, node_name: str, pos: tuple[float, float], color_node='blue', size=30, additional_data: str | None = None):
        self.node_name = node_name
        self.pos = pos
        self.color_node = color_node
        self.size = size
        self.additional_data = additional_data
