from typing import Any, Callable

import matplotlib.pyplot as plt
from matplotlib.axes import Axes
import matplotlib.collections as matcoll
from matplotlib.backend_bases import MouseButton
from matplotlib.collections import PathCollection
from matplotlib.colors import ListedColormap
from matplotlib.widgets import CheckButtons
from matplotlib.widgets import RadioButtons
from matplotlib.widgets import TextBox

from src.constants import paths as PTH
from src.visualizer.network.network import Network
from src.visualizer.network.node import Node
from src.visualizer.plotter import event_handlers
from src.visualizer.network.edge import Edge

SCALE_FACTOR = 8
BG_FILE = PTH.RESOURCES_FOLDER / "WotwMap.png"
GRAPH_OUTPUT = PTH.GENERATED_FOLDER / "graph.png"


class Plotter:

    def __init__(self):
        self.node_names = list()
        self.node_pathcollection = None  # type: None | PathCollection

        self.spawn_pathcollection = None  # type: None | PathCollection
        self.edge_pathcollection = None  # type: None | PathCollection
        self.on_spawn_change = (lambda new_name, should_update_plot: None)  # type: Callable[[str, bool], None]
        self.on_ability_change = (lambda ability_list, should_update_plot: None)  # type: Callable[[list[str], bool], None]
        self.ability_widget = None  # type: None | CheckButtons
        self.on_ignored_kw_change = (lambda kw_list, should_update_plot: None)  # type: Callable[[list[str], bool], None]
        self.ignored_kw_widget = None  # type: None | CheckButtons
        self.on_state_submit = (lambda new_state, should_update_plot: [])  # type: Callable[[str, bool], list[str]]
        self.state_text_widget = None  # type: None | TextBox
        self.on_state_toggle = (lambda state_list, should_update_plot: None)
        self.state_radio_selector = None  # type: None | RadioButtons
        self.state_button_widgets = []  # type: list[CheckButtons]

        self.cf = plt.figure(figsize=(480 / SCALE_FACTOR, 120 / SCALE_FACTOR), facecolor="black")
        self.ax = self.cf.gca()
        plt.get_current_fig_manager().set_window_title("areas.wotw visualizer")

        self.bg = plt.imread(BG_FILE)
        self.ax.imshow(self.bg, zorder=0, extent=(-252.0, 311.0, -580.0, -440.0))

    def plot_nodes(self, node_dict: dict[str, Node], with_tooltips=False):
        xx, yy, c, s = [], [], [], []
        for name, node in node_dict.items():  # type: Node
            n = name
            if node.additional_data:
                n += f" {node.additional_data}"
            self.node_names.append(n)
            xx.append(node.pos[0])
            yy.append(node.pos[1])
            c.append(node.color_node)
            s.append(node.size)
        self.node_pathcollection = self.ax.scatter(xx, yy, s=s, c=c, zorder=2)

        if with_tooltips:
            self._set_up_tooltips()

    def _set_up_tooltips(self):

        def update_annotations_on_rclick(on_plotted_element: bool, plotted_element_index: dict[Any, Any]):
            if on_plotted_element:
                update_annot(plotted_element_index)
                annot.set_visible(True)
                self.cf.canvas.draw_idle()
            else:
                annot.set_visible(False)
                self.cf.canvas.draw_idle()

        def update_annot(node_index):
            annot.xy = self.node_pathcollection.get_offsets()[node_index["ind"][0]]
            annot.set_text(", ".join(self.node_names[n] for n in node_index["ind"]))
            annot.get_bbox_patch().set_alpha(0.4)

        annot = self.ax.annotate("", xy=(0, 0), xytext=(20, 20), textcoords="offset points",
                                 bbox=dict(boxstyle="round", fc="w"), arrowprops=dict(arrowstyle="->"))
        self.cf.canvas.mpl_connect("button_press_event",
                                   event_handlers.button_press(self.ax, self.get_plotted_nodes,
                                                               update_annotations_on_rclick, MouseButton.LEFT))

    def get_plotted_nodes(self):
        return self.node_pathcollection

    def set_change_spawn_callback(self, callback: Callable[[str, bool], None]):
        self.on_spawn_change = callback

        def inner_change_spawn(on_plotted_element: bool, plotted_element_index: dict[Any, Any]):
            if on_plotted_element:
                spawn_name = self.node_names[plotted_element_index["ind"][0]]
                self.on_spawn_change(spawn_name, True)

        self.cf.canvas.mpl_connect("button_press_event",
                                   event_handlers.button_press(self.ax, self.get_plotted_nodes,
                                                               inner_change_spawn, MouseButton.RIGHT))

    def set_change_abilities_callback(self, callback: Callable[[list[str], bool], None], available_values: list[str]):
        self.on_ability_change = callback

        height = len(available_values) * 0.015

        def inner_on_submit(_):
            self.on_ability_change(self.ability_widget.get_checked_labels(), True)

        axbox = self.cf.add_axes((0.9, 1 - height, 0.1, height))
        self.ability_widget = CheckButtons(axbox, labels=sorted(available_values))
        self.ability_widget.on_clicked(inner_on_submit)

    def set_change_ignored_kw_callback(self, callback: Callable[[list[str], bool], None], initial_values: list[str]):
        self.on_ignored_kw_change = callback

        height = len(initial_values) * 0.015

        def inner_on_submit(_):
            self.on_ignored_kw_change([v.lstrip("Ignore ") for v in self.ignored_kw_widget.get_checked_labels()], True)

        axbox = self.cf.add_axes((0.9, 0.0, 0.1, height))
        self.ignored_kw_widget = CheckButtons(axbox, labels=[f"Ignore {v}" for v in sorted(initial_values)], actives=[True] * len(initial_values))
        self.ignored_kw_widget.on_clicked(inner_on_submit)

    def set_preset_states_callbacks(self, callback: Callable[[list[str], bool], None], available_values: list[str],  initial_values: list[str]):
        self.on_state_toggle = callback

        out_of_frame = (-1.0, 0.0, 0.23, 0.95)
        in_frame = (-0.03, 0.0, 0.23, 0.95)

        def select_radio(selected: str):
            index = int(selected[-1])
            current_index = 0
            for w in self.state_button_widgets:
                if current_index == index:
                    w.ax.set_position(in_frame)
                else:
                    w.ax.set_position(out_of_frame)
                current_index += 1
            self.cf.canvas.draw_idle()

        radio_axbox = self.cf.add_axes((-0.03, 0.95, 0.23, 0.05))
        labels = [f"States Page {i}" for i in range(3)]
        self.state_radio_selector = RadioButtons(radio_axbox, labels=labels, active=0)
        self.state_radio_selector.on_clicked(select_radio)

        def inner_on_press(_):
            all_values = []
            for widget in self.state_button_widgets:
                all_values.extend(widget.get_checked_labels())
            self.on_state_toggle(all_values, True)

        for i in range(3):
            buttons_axbox = self.cf.add_axes(out_of_frame)
            start = (len(available_values)//3) * i
            end = min((len(available_values)//3) * (i+1), len(available_values))
            values = sorted(available_values)[start:end]
            active_states_indices = [v in initial_values for v in values]
            widget = CheckButtons(buttons_axbox, labels=values, actives=active_states_indices)
            widget.on_clicked(inner_on_press)
            self.state_button_widgets.append(widget)
        self.state_button_widgets[0].ax.set_position(in_frame)

    def plot_spawn_anchor(self, spawn_anchor_name):
        node_index = self.node_names.index(spawn_anchor_name)
        spawn_offsets = self.node_pathcollection.get_offsets()[node_index]  # type: tuple[float, float]

        if self.spawn_pathcollection:
            # Just move the plotted dot
            self.spawn_pathcollection.set_offsets(spawn_offsets)
        else:
            self.spawn_pathcollection = self.ax.scatter([spawn_offsets[0]], [spawn_offsets[1]], s=[30], c=['yellow'], zorder=3)

    def plot_edges(self, edge_list: list[Edge]):
        edges_as_lines = [[e.origin.pos, e.destination.pos] for e in edge_list]
        if self.edge_pathcollection:  # Just an update
            self.edge_pathcollection.set_segments(edges_as_lines)
            self.cf.canvas.draw_idle()
        else:  # First draw
            self.edge_pathcollection = matcoll.LineCollection(segments=edges_as_lines, linewidths=1.0, colors='pink', zorder=1)
            self.ax.add_collection(self.edge_pathcollection)

    def display(self):
        self.ax.set_axis_off()
        self.ax.margins(0.0)
        plt.show()
