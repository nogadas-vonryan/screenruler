from abc import ABC, abstractmethod
from typing import Any, Optional

import tkinter as tk


class BaseTool(ABC):
    def __init__(self, canvas: tk.Canvas, settings: Any):
        self.canvas = canvas
        self.settings = settings
        self.preview_items: list[int] = []
        self.label_items: list[int] = []

    @abstractmethod
    def on_click(self, event: Any) -> Optional[Any]:
        pass

    @abstractmethod
    def on_drag(self, event: Any) -> None:
        pass

    @abstractmethod
    def on_release(self, event: Any) -> Optional[Any]:
        pass

    def draw_label(self, x: int, y: int, text: str) -> None:
        font = (self.settings.font_family, self.settings.font_size)
        fg = self.settings.text_color

        label = self.canvas.create_text(
            x, y, text=text, fill=fg, font=font, anchor=tk.CENTER
        )

        bbox = self.canvas.bbox(label)
        if bbox:
            bg_rect = self.canvas.create_rectangle(
                bbox[0] - 2, bbox[1] - 2, bbox[2] + 2, bbox[3] + 2,
                fill="", outline="#FFFFFF"
            )
            self.canvas.tag_lower(bg_rect, label)

        self.label_items.append(label)

    def clear_preview(self) -> None:
        for item in self.preview_items:
            self.canvas.delete(item)
        self.preview_items.clear()

    def clear_labels(self) -> None:
        for item in self.label_items:
            self.canvas.delete(item)
        self.label_items.clear()

    def get_color(self) -> str:
        return self.settings.line_color
