import tkinter as tk
from tkinter import colorchooser
from typing import Optional


def pick_color(initial_color: str = "#FF0000") -> Optional[str]:
    result = colorchooser.askcolor(initial_color, title="Choose Color")
    if result and result[1]:
        return result[1]
    return None


class ColorPicker:
    def __init__(self, settings: any):
        self.settings = settings

    def pick_and_update(self) -> Optional[str]:
        new_color = pick_color(self.settings.line_color)
        if new_color:
            self.settings.update_color(new_color)
            return new_color
        return None
