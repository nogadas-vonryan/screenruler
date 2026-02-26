from typing import Any, List, Optional

import tkinter as tk

from config import Measurement, TRIANGLE_CLICK_THRESHOLD
from tools.base_tool import BaseTool
from utils import geometry


class TriangleTool(BaseTool):
    def __init__(self, canvas: tk.Canvas, settings: Any):
        super().__init__(canvas, settings)
        self.points: List[tuple[int, int]] = []

    def on_click(self, event: Any) -> Optional[Measurement]:
        point = (event.x, event.y)
        self.points.append(point)

        if len(self.points) == 1:
            marker = self.canvas.create_oval(
                event.x - 2, event.y - 2, event.x + 2, event.y + 2,
                fill=self.get_color(), outline=self.get_color()
            )
            self.preview_items.append(marker)
        elif len(self.points) == 2:
            line = self.canvas.create_line(
                self.points[0][0], self.points[0][1],
                point[0], point[1],
                fill=self.get_color(), width=self.settings.line_width
            )
            self.preview_items.append(line)
        elif len(self.points) == 3:
            pass

        return None

    def on_drag(self, event: Any) -> None:
        if len(self.points) == 0:
            return

        self.clear_preview()

        for i in range(len(self.points) - 1):
            line = self.canvas.create_line(
                self.points[i][0], self.points[i][1],
                self.points[i + 1][0], self.points[i + 1][1],
                fill=self.get_color(), width=self.settings.line_width
            )
            self.preview_items.append(line)

        if len(self.points) >= 1:
            last_point = self.points[-1]
            current = (event.x, event.y)

            if len(self.points) < 3:
                line = self.canvas.create_line(
                    last_point[0], last_point[1],
                    current[0], current[1],
                    fill=self.get_color(), width=self.settings.line_width,
                    dash=(4, 2)
                )
                self.preview_items.append(line)

            for i, p in enumerate(self.points):
                marker = self.canvas.create_oval(
                    p[0] - 2, p[1] - 2, p[0] + 2, p[1] + 2,
                    fill=self.get_color(), outline=self.get_color()
                )
                self.preview_items.append(marker)

    def on_release(self, event: Any) -> Optional[Measurement]:
        if len(self.points) < 3:
            return None

        p1, p2, p3 = self.points[0], self.points[1], self.points[2]

        if (
            geometry.distance(p1, p2) < TRIANGLE_CLICK_THRESHOLD
            or geometry.distance(p2, p3) < TRIANGLE_CLICK_THRESHOLD
            or geometry.distance(p3, p1) < TRIANGLE_CLICK_THRESHOLD
        ):
            self.points.clear()
            self.clear_preview()
            return None

        self.clear_preview()

        self.canvas.create_line(
            p1[0], p1[1], p2[0], p2[1],
            fill=self.get_color(), width=self.settings.line_width
        )
        self.canvas.create_line(
            p2[0], p2[1], p3[0], p3[1],
            fill=self.get_color(), width=self.settings.line_width
        )
        self.canvas.create_line(
            p3[0], p3[1], p1[0], p1[1],
            fill=self.get_color(), width=self.settings.line_width
        )

        side1, side2, side3 = geometry.triangle_sides(p1, p2, p3)
        area = geometry.triangle_area(p1, p2, p3)

        cx = (p1[0] + p2[0] + p3[0]) // 3
        cy = (p1[1] + p2[1] + p3[1]) // 3

        label_text = f"a:{side1:.1f} b:{side2:.1f} c:{side3:.1f}\nArea:{area:.1f} px"
        self.draw_label(cx, cy, label_text)

        measurement = Measurement(
            tool="triangle",
            points=[p1, p2, p3],
            computed={"side1": side1, "side2": side2, "side3": side3, "area": area},
            color=self.get_color(),
        )

        self.points.clear()
        return measurement

    def redraw(self, measurement: Measurement) -> None:
        if len(measurement.points) >= 3:
            p1, p2, p3 = measurement.points[0], measurement.points[1], measurement.points[2]

            self.canvas.create_line(
                p1[0], p1[1], p2[0], p2[1],
                fill=measurement.color, width=self.settings.line_width
            )
            self.canvas.create_line(
                p2[0], p2[1], p3[0], p3[1],
                fill=measurement.color, width=self.settings.line_width
            )
            self.canvas.create_line(
                p3[0], p3[1], p1[0], p1[1],
                fill=measurement.color, width=self.settings.line_width
            )

            side1 = measurement.computed.get("side1", geometry.distance(p1, p2))
            side2 = measurement.computed.get("side2", geometry.distance(p2, p3))
            side3 = measurement.computed.get("side3", geometry.distance(p3, p1))
            area = measurement.computed.get("area", geometry.triangle_area(p1, p2, p3))

            cx = (p1[0] + p2[0] + p3[0]) // 3
            cy = (p1[1] + p2[1] + p3[1]) // 3

            label_text = f"a:{side1:.1f} b:{side2:.1f} c:{side3:.1f}\nArea:{area:.1f} px"
            self.draw_label(cx, cy, label_text)
