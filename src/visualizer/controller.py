from src.visualizer.network.network import Network
from src.visualizer.plotter.plotter import Plotter
from src.constants import keywords as KW, abilities as ABTY


class VisualizationController:

    def __init__(self, spawn_anchor: str, ignored_keywords: list[str], preset_states: list[str]):
        self.network = Network()
        self.edges = []  # type: list[tuple[str, str]]

        self.spawn_anchor = spawn_anchor
        self.abilities = []
        self.ignored_kws = ignored_keywords
        self.preset_states = preset_states

        self.plotter = Plotter()
        self.plotter.set_change_spawn_callback(self.set_spawn_anchor)
        self.plotter.set_change_abilities_callback(self.set_abilities, ABTY.ALL)
        self.plotter.set_change_ignored_kw_callback(self.set_ignored_kws, self.ignored_kws)

    def set_relations(self, relation_dict):
        self.network.set_relations(relation_dict)

    def set_anchors(self, position_dict):
        self.network.add_nodes(position_dict, 'anchor')

    def set_pickups(self, position_dict):
        self.network.add_nodes(position_dict, 'pickup')

    def set_states(self, state_list):
        self.plotter.set_preset_states_callbacks(self.set_preset_states, state_list, self.preset_states)

    def set_spawn_anchor(self, anchor_name: str, update_plot=False):
        self.spawn_anchor = anchor_name
        if update_plot:
            self.plotter.plot_spawn_anchor(anchor_name)
            self._update_edges()

    def set_abilities(self, abilities: list[str], update_plot=False):
        self.abilities = abilities
        if update_plot:
            self._update_edges()

    def set_ignored_kws(self, ignore_list: list[str], update_plot=False):
        self.ignored_kws = ignore_list
        if update_plot:
            self._update_edges()

    def set_preset_states(self, states: list[str], update_plot=False):
        self.preset_states = states
        if update_plot:
            self._update_edges()

    def plot(self):
        self.plotter.plot_nodes(self.network.nodes, True)
        self.plotter.plot_spawn_anchor(self.spawn_anchor)
        self._update_edges()
        self.plotter.display()

    def _update_edges(self):
        self.network.pathfind_edges(self.spawn_anchor, self.abilities, self.ignored_kws, self.preset_states)
        self.plotter.plot_edges(self.network.edges)
