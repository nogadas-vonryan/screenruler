from typing import Any, Optional

import tkinter as tk

from config import Measurement, POINT_MARKER_SIZE, TRIANGLE_CLICK_THRESHOLD
from tools.base_tool import BaseTool
from utils import geometry


class LineTool(BaseTool):
    def __init__(self, canvas: tk.Canvas, settings: Any):
        super().__init__(canvas, settings)
        self.start_point: Optional[tuple[int, int]] = None

    def on_click(self, event: Any) -> None:
        self.start_point = (event.x, event.y)
        self.preview_items.append(
            self.canvas.create_line(
                event.x,
                event.y,
                event.x,
                event.y,
                fill=self.get_color(),
                width=self.settings.line_width,
            )
        )

    def on_drag(self, event: Any) -> None:
        if self.start_point is None:
            return
        self.clear_preview()
        self.preview_items.append(
            self.canvas.create_line(
                self.start_point[0],
                self.start_point[1],
                event.x,
                event.y,
                fill=self.get_color(),
                width=self.settings.line_width,
            )
        )

    def on_release(self, event: Any) -> Optional[Measurement]:
        if self.start_point is None:
            return None

        end_point = (event.x, event.y)
        dist = geometry.distance(self.start_point, end_point)

        if dist < TRIANGLE_CLICK_THRESHOLD:
            self.clear_preview()
            self._draw_point_marker(self.start_point)
            dx, dy = geometry.delta_xy(self.start_point, self.start_point)
            self.draw_label(
                self.start_point[0], self.start_point[1], f"({self.start_point[0]}, {self.start_point[1]})"
            )
            measurement = Measurement(
                tool="point",
                points=[self.start_point],
                computed={"x": self.start_point[0], "y": self.start_point[1]},
                color=self.get_color(),
            )
            self.start_point = None
            return measurement

        self.clear_preview()

        line = self.canvas.create_line(
            self.start_point[0],
            self.start_point[1],
            end_point[0],
            end_point[1],
            fill=self.get_color(),
            width=self.settings.line_width,
        )

        dx, dy = geometry.delta_xy(self.start_point, end_point)
        label_text = f"{dist:.1f} px | \u0394x: {dx} \u0394y: {dy}"

        mid = geometry.midpoint(self.start_point, end_point)
        self.draw_label(mid[0], mid[1], label_text)

        measurement = Measurement(
            tool="line",
            points=[self.start_point, end_point],
            computed={"distance": dist, "dx": dx, "dy": dy},
            color=self.get_color(),
        )

        self.start_point = None
        return measurement

    def _draw_point_marker(self, point: tuple[int, int]) -> None:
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
        if measurement.tool == "point" and len(measurement.points) > 0:
            point = measurement.points[0]
            self._draw_point_marker(point)
            self.draw_label(point[0], point[1], f"({point[0]}, {point[1]})")
        elif measurement.tool == "line" and len(measurement.points) >= 2:
            p1, p2 = measurement.points[0], measurement.points[1]
            self.canvas.create_line(
                p1[0], p1[1], p2[0], p2[1],
                fill=measurement.color,
                width=self.settings.line_width,
            )
            dist = measurement.computed.get("distance", geometry.distance(p1, p2))
            dx, dy = geometry.delta_xy(p1, p2)
            label_text = f"{dist:.1f} px | \u0394x: {dx} \u0394y: {dy}"
            mid = geometry.midpoint(p1, p2)
            self.draw_label(mid[0], mid[1], label_text)
