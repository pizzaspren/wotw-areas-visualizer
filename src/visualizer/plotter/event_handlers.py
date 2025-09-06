from typing import Any

from matplotlib.axes import Axes
from matplotlib.backend_bases import MouseButton, Event
from matplotlib.collections import PathCollection

def button_press(ax: Axes, plotted_paths_getter, callback: Any, *on_buttons: MouseButton):

    if not on_buttons:
        on_buttons = [MouseButton.LEFT]

    def handler(event: Any):
        if event.inaxes == ax and event.button in on_buttons:
            contained, ind = plotted_paths_getter().contains(event)
            callback(contained, ind)
    return handler
