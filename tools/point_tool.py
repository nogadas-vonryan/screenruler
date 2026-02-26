from typing import Any, Optional

import tkinter as tk

from config import Measurement, POINT_MARKER_SIZE
from tools.base_tool import BaseTool


class PointTool(BaseTool):
    def __init__(self, canvas: tk.Canvas, settings: Any):
        super().__init__(canvas, settings)

    def on_click(self, event: Any) -> Optional[Measurement]:
        point = (event.x, event.y)
        self._draw_marker(point)
        self.draw_label(event.x, event.y, f"({point[0]}, {point[1]})")

        measurement = Measurement(
            tool="point",
            points=[point],
            computed={"x": point[0], "y": point[1]},
            color=self.get_color(),
        )
        return measurement

    def on_drag(self, event: Any) -> None:
        pass

    def on_release(self, event: Any) -> Optional[Measurement]:
        return None

    def _draw_marker(self, point: tuple[int, int]) -> None:
        x, y = point
        size = POINT_MARKER_SIZE
        color = self.get_color()

        h_line = self.canvas.create_line(
            x - size, y, x + size, y, fill=color, width=self.settings.line_width
        )
        v_line = self.canvas.create_line(
            x, y - size, x, y + size, fill=color, width=self.settings.line_width
        )
        self.preview_items.extend([h_line, v_line])

    def redraw(self, measurement: Measurement) -> None:
        if len(measurement.points) > 0:
            point = measurement.points[0]
            self._draw_marker(point)
            self.draw_label(point[0], point[1], f"({point[0]}, {point[1]})")
