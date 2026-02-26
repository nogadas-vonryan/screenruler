import tkinter as tk
from typing import Any, Optional

from config import Measurement, Settings
from data.io_handler import export as io_export
from data.io_handler import import_ as io_import
from tools.base_tool import BaseTool
from tools.circle_tool import CircleTool
from tools.line_tool import LineTool
from tools.point_tool import PointTool
from tools.rect_tool import RectTool
from tools.triangle_tool import TriangleTool
from ui.context_menu import ContextMenu


class Overlay:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.settings = Settings()

        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        self.root.geometry(f"{screen_width}x{screen_height}+0+0")
        self.root.configure(bg=self.settings.bg_color)
        self.root.attributes("-topmost", True)
        self.root.overrideredirect(True)

        try:
            self.root.attributes("-type", "splash")
        except tk.TclError:
            pass

        self.root.attributes("-alpha", self.settings.transparency)

        self.canvas = tk.Canvas(
            self.root,
            bg=self.settings.bg_color,
            highlightthickness=0,
            cursor="crosshair",
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.session: list[Measurement] = []
        self.canvas_items: dict[str, list[int]] = {}

        self.current_tool: BaseTool = LineTool(self.canvas, self.settings)

        self.context_menu = ContextMenu(self)

        self._bind_events()

    def lower(self) -> None:
        self.root.withdraw()

    def restore(self) -> None:
        self.root.deiconify()

    def _bind_events(self) -> None:
        self.canvas.bind("<Button-1>", self._on_click)
        self.canvas.bind("<B1-Motion>", self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_release)
        self.canvas.bind("<Button-3>", self._on_right_click)
        self.root.bind("<Escape>", lambda e: self.root.destroy())
        self.root.bind("<KeyPress-c>", lambda e: self.clear_canvas())

    def _on_click(self, event: Any) -> None:
        result = self.current_tool.on_click(event)
        if result:
            self._commit_measurement(result)

    def _on_drag(self, event: Any) -> None:
        self.current_tool.on_drag(event)

    def _on_release(self, event: Any) -> None:
        result = self.current_tool.on_release(event)
        if result:
            self._commit_measurement(result)

    def _on_right_click(self, event: Any) -> None:
        self.context_menu.show(event.x_root, event.y_root)

    def _commit_measurement(self, measurement: Measurement) -> None:
        self.session.append(measurement)

    def set_tool(self, tool_name: str) -> None:
        self.settings.current_tool = tool_name

        tool_map = {
            "line": LineTool,
            "point": PointTool,
            "rect": RectTool,
            "circle": CircleTool,
            "triangle": TriangleTool,
        }

        tool_class = tool_map.get(tool_name, LineTool)
        self.current_tool = tool_class(self.canvas, self.settings)

    def clear_canvas(self) -> None:
        self.session.clear()
        self.canvas.delete("all")
        self.canvas_items.clear()

    def export_session(self, filepath: str) -> None:
        format = "json" if filepath.endswith(".json") else "csv"
        io_export(self.session, filepath, format)

    def import_session(self, filepath: str) -> None:
        measurements = io_import(filepath)
        self.session.clear()
        self.canvas.delete("all")
        self.canvas_items.clear()

        for measurement in measurements:
            self.session.append(measurement)
            self._redraw_measurement(measurement)

    def _redraw_measurement(self, measurement: Measurement) -> None:
        tool_map = {
            "line": LineTool,
            "point": PointTool,
            "rect": RectTool,
            "circle": CircleTool,
            "triangle": TriangleTool,
        }

        tool_class = tool_map.get(measurement.tool, LineTool)
        tool = tool_class(self.canvas, self.settings)
        tool.redraw(measurement)
