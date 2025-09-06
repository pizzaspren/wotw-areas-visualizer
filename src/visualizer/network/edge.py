from src.visualizer.network.node import Node


class Edge:

    def __init__(self, origin: Node, destination: Node, color_edge='blue'):
        self.origin = origin
        self.destination = destination
        self.color_edge = color_edge
