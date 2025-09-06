import math
from typing import Iterable

from src.visualizer.network.edge import Edge
from src.visualizer.network.node import Node
from src.constants import paths as PTH, anchors as ANCH, abilities as ABTY, keywords as KW


class Network:

    def __init__(self):
        self.nodes = dict()  # type: dict[str, Node]
        self.edges = list()  # type: list[Edge]
        self.relations = dict()  # type: dict

    def _set_edges(self, edge_list: Iterable[tuple[str, str]]):
        self.edges = list()
        for origin_name, dest_name in edge_list:
            origin = self.nodes.get(origin_name, None)
            dest = self.nodes.get(dest_name, None)

            if not origin or not dest:
                raise ValueError("Origin or Destination do not exist")
            new_edge = Edge(origin, dest)
            self.edges.append(new_edge)

    def add_nodes(self, node_dict: dict[str, tuple[float, float, str | None]], node_type: str):
        color_lookup = {
            'anchor': 'red',
            'pickup': 'green'
        }
        size_lookup = {
            'anchor': 30,
            'pickup': 20
        }
        for n, p in node_dict.items():
            self.nodes[n] = Node(n, pos=(p[0], p[1]), color_node=color_lookup[node_type], size=size_lookup[node_type], additional_data=p[2])

    def set_relations(self, areas_dict: dict):
        self.relations = {k: v for anchor in areas_dict['anchors'] for k, v in anchor.items()}  # list of dicts into single dict

    def pathfind_edges(self, spawn_name: str, req_list: list[str], ignore_list: list[str] = None, preset_states: list[str] = None):
        pathfinder = Pathfinder(self.nodes, self.relations)
        pathfinder.set_available_requirements(set(req_list))
        pathfinder.set_ignored_requirements(set(ignore_list))
        pathfinder.set_preset_states(set(preset_states))
        edges = pathfinder.pathfind_from(spawn_name)
        self._set_edges(edges)


class Pathfinder:

    blacklisted_connections = [ANCH.HeaderStates, ANCH.Teleporters, ANCH.Tokk, ANCH.TwillenShop, ANCH.OpherShop,
                               ANCH.TuleyShop]

    def __init__(self, nodes: dict[str, Node], all_connections: dict):
        self.nodes = nodes
        self.all_connections = all_connections

        self.reached_nodes = set()  # type: set[str]
        self.reached_pickups = set()  # type: set[str]
        self.reached_states = set()  # type: set[str]
        self.has_new = False

        self.available_requirements = set()  # type: set[str]
        self.ignored_requirements = set()  # type: set[str]
        self.preset_states = set()  # type: set[str]

        self.connections = list()  # type: list[tuple[str, str]]

    def set_available_requirements(self, req: set[str]):
        self.available_requirements = req
        if any(ABTY.can_break_wall(r) for r in self.available_requirements):
            self.available_requirements.add("BreakWall")
        if ABTY.SENTRY in self.available_requirements and (ABTY.SWORD in self.available_requirements or ABTY.HAMMER in self.available_requirements):
            # The only alias which includes other alias...
            self.available_requirements.add("SentryJump")

    def set_ignored_requirements(self, req: set[str]):
        self.ignored_requirements = req

    def set_preset_states(self, states: set[str]):
        self.preset_states = states

    def _meets_reach_requirements(self, connection):
        if connection == KW.FREE:
            return True
        reqs = connection.split(",")
        is_available = lambda r: r.split("=")[0] in self.available_requirements
        is_ignored = lambda r: r.split("=")[0] in self.ignored_requirements
        is_reached_state = lambda r: r in self.reached_states
        return all(is_available(r) or is_ignored(r) or is_reached_state(r) for r in reqs)

    def _is_new_and_reachable(self, node_name: str, connections: list[str]):
        if node_name in self.reached_nodes or node_name in self.reached_pickups or node_name in self.reached_states:
            return False  # Not new
        if node_name in Pathfinder.blacklisted_connections:
            return False  # Blacklisted
        return any(self._meets_reach_requirements(c) for c in connections)

    def pathfind_from(self, node_name: str):
        if node_name not in self.nodes:
            return None

        self.reached_nodes = {node_name}  # type: set[str]
        self.reached_pickups = set()  # type: set[str]
        self.reached_states = set(self.preset_states)  # type: set[str]
        self.connections = list()  # type: list[tuple[str, str]]

        self.has_new = True
        return self._inner_pathfind()

    def _get_closest_anchor(self, pickup_name, current_anchor_name, door_mappings):
        mapped_door = door_mappings.get(current_anchor_name, None)  # type: str | None
        if mapped_door:
            current_anchor_pos = self.nodes.get(current_anchor_name).pos
            through_door_anchor_pos = self.nodes.get(mapped_door).pos

            pickup = self.nodes.get(pickup_name).pos
            if math.dist(through_door_anchor_pos, pickup) < math.dist(current_anchor_pos, pickup):
                return mapped_door
        return current_anchor_name

    def _inner_pathfind(self):
        door_map = {}
        while self.has_new:
            self.has_new = False
            new_nodes = set()
            new_states = set()
            for node_name in self.reached_nodes:
                node_connections = self.all_connections[node_name]
                for target, paths in node_connections.get('doors', dict()).items():
                    if self._is_new_and_reachable(target, paths):
                        door_map[node_name] = target
                        door_map[target] = node_name
                        new_nodes.add(target)
                for target, paths in node_connections.get('states', dict()).items():
                    if self._is_new_and_reachable(target, paths):
                        new_states.add(target)
                        self.reached_states.add(target)
                for target, paths in node_connections.get('quests', dict()).items():
                    if self._is_new_and_reachable(target, paths):
                        self.connections.append((node_name, target))
                        new_states.add(target)
                        self.reached_states.add(target)
                for target, paths in node_connections.get('pickups', dict()).items():
                    if self._is_new_and_reachable(target, paths):
                        self.reached_pickups.add(target)
                        closest_anchor = self._get_closest_anchor(target, node_name, door_map)
                        self.connections.append((closest_anchor, target))
                for target, paths in node_connections.get('connections', dict()).items():
                    if self._is_new_and_reachable(target, paths):
                        new_nodes.add(target)
                        self.connections.append((node_name, target))
            self.has_new = len(new_nodes) or len(new_states)
            self.reached_nodes.update(new_nodes)
        return self.connections
