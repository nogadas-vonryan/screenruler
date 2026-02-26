import tkinter as tk
from tkinter import filedialog
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from overlay import Overlay


class ContextMenu:
    def __init__(self, overlay: "Overlay"):
        self.overlay = overlay
        self.menu = tk.Menu(tk._default_root, tearoff=0)

    def show(self, event: int, y: int) -> None:
        self.menu.delete(0, tk.END)

        color_menu = tk.Menu(self.menu, tearoff=0)
        color_menu.add_command(label="Red", command=lambda: self._set_color("#EF4444"))
        color_menu.add_command(label="Green", command=lambda: self._set_color("#22C55E"))
        color_menu.add_command(label="Blue", command=lambda: self._set_color("#3B82F6"))
        color_menu.add_command(label="Yellow", command=lambda: self._set_color("#EAB308"))
        color_menu.add_command(label="White", command=lambda: self._set_color("#FFFFFF"))
        color_menu.add_command(label="Pink", command=lambda: self._set_color("#EC4899"))
        color_menu.add_command(label="Purple", command=lambda: self._set_color("#8B5CF6"))
        color_menu.add_command(label="Orange", command=lambda: self._set_color("#F97316"))
        color_menu.add_command(label="Custom...", command=self._custom_color)
        self.menu.add_cascade(label="Color", menu=color_menu)

        shape_menu = tk.Menu(self.menu, tearoff=0)
        shape_menu.add_command(label="Line", command=lambda: self._set_tool("line"))
        shape_menu.add_command(label="Point", command=lambda: self._set_tool("point"))
        shape_menu.add_command(label="Rectangle", command=lambda: self._set_tool("rect"))
        shape_menu.add_command(label="Circle", command=lambda: self._set_tool("circle"))
        shape_menu.add_command(label="Triangle", command=lambda: self._set_tool("triangle"))
        self.menu.add_cascade(label="Shape", menu=shape_menu)

        font_menu = tk.Menu(self.menu, tearoff=0)
        font_menu.add_command(label="Tiny (7)", command=lambda: self._set_font_size(7))
        font_menu.add_command(label="Small (8)", command=lambda: self._set_font_size(8))
        font_menu.add_command(label="Medium (10)", command=lambda: self._set_font_size(10))
        font_menu.add_command(label="Large (14)", command=lambda: self._set_font_size(14))
        font_menu.add_command(label="Extra Large (18)", command=lambda: self._set_font_size(18))
        self.menu.add_cascade(label="Font Size", menu=font_menu)

        self.menu.add_separator()
        self.menu.add_command(label="Clear All", command=self._clear_all)
        self.menu.add_separator()
        self.menu.add_command(label="Export...", command=self._export)
        self.menu.add_command(label="Import...", command=self._import)
        self.menu.add_separator()
        self.menu.add_command(label="Exit", command=self._exit)

        self.menu.post(event, y)

    def _set_color(self, color: str) -> None:
        self.overlay.settings.update_color(color)

    def _custom_color(self) -> None:
        self.overlay.lower()
        from ui.color_picker import ColorPicker
        picker = ColorPicker(self.overlay.settings)
        picker.pick_and_update()
        self.overlay.restore()

    def _set_tool(self, tool_name: str) -> None:
        self.overlay.set_tool(tool_name)

    def _set_font_size(self, size: int) -> None:
        self.overlay.settings.font_size = size

    def _clear_all(self) -> None:
        self.overlay.clear_canvas()

    def _export(self) -> None:
        self.overlay.lower()
        filepath = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON", "*.json"), ("CSV", "*.csv")],
        )
        self.overlay.restore()
        if filepath:
            self.overlay.export_session(filepath)

    def _import(self) -> None:
        self.overlay.lower()
        filepath = filedialog.askopenfilename(
            filetypes=[("JSON", "*.json"), ("CSV", "*.csv")],
        )
        self.overlay.restore()
        if filepath:
            self.overlay.import_session(filepath)

    def _exit(self) -> None:
        self.overlay.root.destroy()
