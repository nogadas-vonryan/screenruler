from typing import Any, Optional

import tkinter as tk

from config import Measurement
from tools.base_tool import BaseTool
from utils import geometry


class CircleTool(BaseTool):
    def __init__(self, canvas: tk.Canvas, settings: Any):
        super().__init__(canvas, settings)
        self.center: Optional[tuple[int, int]] = None

    def on_click(self, event: Any) -> None:
        self.center = (event.x, event.y)
        self.preview_items.append(
            self.canvas.create_oval(
                event.x,
                event.y,
                event.x,
                event.y,
                outline=self.get_color(),
                width=self.settings.line_width,
            )
        )

    def on_drag(self, event: Any) -> None:
        if self.center is None:
            return
        self.clear_preview()
        radius = geometry.distance(self.center, (event.x, event.y))
        x1 = self.center[0] - radius
        y1 = self.center[1] - radius
        x2 = self.center[0] + radius
        y2 = self.center[1] + radius
        self.preview_items.append(
            self.canvas.create_oval(
                x1, y1, x2, y2,
                outline=self.get_color(),
                width=self.settings.line_width,
            )
        )

    def on_release(self, event: Any) -> Optional[Measurement]:
        if self.center is None:
            return None

        edge = (event.x, event.y)
        radius = geometry.circle_radius(self.center, edge)
        self.clear_preview()

        x1 = self.center[0] - radius
        y1 = self.center[1] - radius
        x2 = self.center[0] + radius
        y2 = self.center[1] + radius

        circle = self.canvas.create_oval(
            x1, y1, x2, y2,
            outline=self.get_color(),
            width=self.settings.line_width,
        )

        label_text = f"r: {radius:.1f} px"
        self.draw_label(self.center[0], self.center[1], label_text)

        area = 3.14159 * radius * radius
        measurement = Measurement(
            tool="circle",
            points=[self.center, edge],
            computed={"radius": radius, "area": area},
            color=self.get_color(),
        )

        self.center = None
        return measurement

    def redraw(self, measurement: Measurement) -> None:
        if len(measurement.points) >= 2:
            center = measurement.points[0]
            edge = measurement.points[1]
            radius = measurement.computed.get("radius", geometry.distance(center, edge))

            x1 = center[0] - radius
            y1 = center[1] - radius
            x2 = center[0] + radius
            y2 = center[1] + radius

            self.canvas.create_oval(
                x1, y1, x2, y2,
                outline=measurement.color,
                width=self.settings.line_width,
            )

            label_text = f"r: {radius:.1f} px"
            self.draw_label(center[0], center[1], label_text)
