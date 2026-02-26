from typing import Any, Optional

import tkinter as tk

from config import Measurement
from tools.base_tool import BaseTool
from utils import geometry


class RectTool(BaseTool):
    def __init__(self, canvas: tk.Canvas, settings: Any):
        super().__init__(canvas, settings)
        self.start_point: Optional[tuple[int, int]] = None

    def on_click(self, event: Any) -> None:
        self.start_point = (event.x, event.y)
        self.preview_items.append(
            self.canvas.create_rectangle(
                event.x,
                event.y,
                event.x,
                event.y,
                outline=self.get_color(),
                width=self.settings.line_width,
            )
        )

    def on_drag(self, event: Any) -> None:
        if self.start_point is None:
            return
        self.clear_preview()
        self.preview_items.append(
            self.canvas.create_rectangle(
                self.start_point[0],
                self.start_point[1],
                event.x,
                event.y,
                outline=self.get_color(),
                width=self.settings.line_width,
            )
        )

    def on_release(self, event: Any) -> Optional[Measurement]:
        if self.start_point is None:
            return None

        end_point = (event.x, event.y)
        self.clear_preview()

        x1, y1, width, height = geometry.rect_dimensions(self.start_point, end_point)

        rect = self.canvas.create_rectangle(
            x1, y1, x1 + width, y1 + height,
            outline=self.get_color(),
            width=self.settings.line_width,
        )

        label_text = f"{width} x {height} px"
        self.draw_label(x1 + width // 2, y1 + height // 2, label_text)

        area = width * height
        measurement = Measurement(
            tool="rect",
            points=[self.start_point, end_point],
            computed={"width": width, "height": height, "area": area},
            color=self.get_color(),
        )

        self.start_point = None
        return measurement

    def redraw(self, measurement: Measurement) -> None:
        if len(measurement.points) >= 2:
            p1, p2 = measurement.points[0], measurement.points[1]
            x1, y1, width, height = geometry.rect_dimensions(p1, p2)

            self.canvas.create_rectangle(
                x1, y1, x1 + width, y1 + height,
                outline=measurement.color,
                width=self.settings.line_width,
            )

            label_text = f"{width} x {height} px"
            self.draw_label(x1 + width // 2, y1 + height // 2, label_text)
