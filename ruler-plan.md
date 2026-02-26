# Screen Ruler — Feature-Rich Redesign Plan

## Project Structure

```
screenruler/
├── main.py                  # Entry point
├── config.py                # All constants and default settings
├── overlay.py               # Main window/canvas orchestrator
├── tools/
│   ├── __init__.py
│   ├── base_tool.py         # Abstract base class for all drawing tools
│   ├── line_tool.py         # Line + distance measurement
│   ├── point_tool.py        # Click-only: shows X, Y coordinates
│   ├── rect_tool.py         # Rectangle + width/height/area
│   ├── circle_tool.py       # Circle + radius/area
│   └── triangle_tool.py     # Triangle + side lengths/area
├── ui/
│   ├── __init__.py
│   ├── context_menu.py      # Right-click popup menu
│   └── color_picker.py      # Color selection dialog
├── data/
│   ├── __init__.py
│   ├── measurement.py       # Measurement dataclass
│   ├── session.py           # Holds all measurements in memory
│   └── io_handler.py        # Import/export to JSON/CSV
└── utils/
    ├── __init__.py
    └── geometry.py          # Shared math helpers
```

---

## Components & Responsibilities

### `config.py`
Holds all defaults: transparency, colors, line width, font size, available shapes. Acts as the single source of truth for settings — everything else imports from here. Also defines an in-memory `Settings` object that can be mutated at runtime (e.g. when the user picks a new color via the menu).

---

### `data/measurement.py`
A dataclass representing a single recorded measurement:
```
Measurement
  - id: str (uuid)
  - tool: str ("line", "point", "rect", etc.)
  - points: list[tuple[int,int]]   # raw canvas coords
  - computed: dict                  # e.g. {"distance": 142, "x": 300, "y": 200}
  - color: str
  - timestamp: str
```

### `data/session.py`
An in-memory store holding the list of all `Measurement` objects drawn in the current session. Exposes `add()`, `remove_all()`, and `get_all()`. The canvas overlay and the IO handler both talk to this — it's the shared state layer.

### `data/io_handler.py`
Handles serialization. `export(session, filepath, format)` writes to JSON or CSV. `import_(filepath)` reads back and returns a list of `Measurement` objects. On import, the overlay re-draws each measurement from its stored points.

---

### `utils/geometry.py`
Pure math functions with no Tkinter dependency: `distance(p1, p2)`, `midpoint(p1, p2)`, `rect_dimensions(p1, p2)`, `circle_radius(center, edge)`, `triangle_area(p1, p2, p3)`. All tools call these rather than implementing their own math.

---

### `tools/base_tool.py`
Abstract base class every tool inherits from:
```
BaseTool
  - canvas: tk.Canvas
  - settings: Settings
  - on_click(event) → abstract
  - on_drag(event)  → abstract
  - on_release(event) → Measurement  ← returns a completed Measurement
  - draw_label(x, y, text)
  - clear_preview()
```
The key design: `on_release` always returns a `Measurement` (or `None` if nothing was committed), so the overlay doesn't need to know the internals of each tool.

### `tools/line_tool.py`
Draws a line from click to release. Label shows `distance px | Δx: n Δy: n`. On plain click-release with no drag (delta < threshold), delegates to point behavior and shows just `(x, y)`.

### `tools/point_tool.py`
On click: immediately places a crosshair marker and a label showing `(x, y)`. No drag needed. This can also be the fallback behavior in `line_tool` when the drag distance is below a threshold (say 5px), keeping things DRY.

### `tools/rect_tool.py`
Click sets one corner, drag draws the rectangle live, release commits. Label shows `W × H px`.

### `tools/circle_tool.py`
Click sets center, drag sets radius, release commits. Label shows `r: n px`.

### `tools/triangle_tool.py`
Three-click workflow: first two clicks set via mouse-down/up as usual, third click is a separate click event. Between clicks the in-progress edges are drawn as a preview. Label shows the three side lengths and area.

---

### `ui/context_menu.py`
Builds and displays a `tk.Menu` on right-click. Menu items call back into the overlay:

```
ContextMenu
  - show(x, y)
  - on_change_color()   → opens ColorPicker, updates Settings
  - on_change_shape()   → submenu: Line / Point / Rectangle / Circle / Triangle
  - on_export()         → opens file dialog, calls io_handler.export()
  - on_import()         → opens file dialog, calls io_handler.import_(), tells overlay to redraw
```

### `ui/color_picker.py`
Wraps `tkinter.colorchooser.askcolor`. Returns a hex color string. Updates `Settings.line_color` and `Settings.text_color`. Any subsequently drawn shape uses the new color; existing shapes are unaffected.

---

### `overlay.py` — The Orchestrator

This is the central hub. It owns the `tk.Canvas`, the `Session`, and the currently active tool instance. Its responsibilities:

1. **Tool dispatch** — holds a `current_tool: BaseTool` reference. When the user switches shape, it swaps the tool instance. All canvas mouse bindings (`Button-1`, `B1-Motion`, `ButtonRelease-1`) just forward to `current_tool`.

2. **Measurement commit** — when a tool's `on_release` returns a `Measurement`, overlay calls `session.add(measurement)` and stores the canvas item IDs alongside the measurement ID so they can be deleted on clear or re-drawn on import.

3. **Redraw on import** — iterates imported `Measurement` objects, instantiates the right tool, calls a `tool.redraw(measurement)` method that re-creates canvas items without going through the interactive click flow.

4. **Key bindings** — `Escape` exits, `c` clears canvas (calls `session` + deletes canvas items), right-click opens `ContextMenu`.

---

## Interconnection Diagram

```
main.py
  └── creates tk.Tk + Overlay

Overlay
  ├── owns Session
  ├── owns current_tool (BaseTool subclass)
  ├── owns ContextMenu
  │     ├── on color change → mutates Settings → tool picks it up on next draw
  │     ├── on shape change → Overlay swaps current_tool
  │     ├── on export       → IOHandler.export(session)
  │     └── on import       → IOHandler.import_() → Overlay.redraw_all(measurements)
  └── on tool.on_release()
        └── returns Measurement → Session.add()

Tools
  └── all call geometry.py for math
  └── all read Settings for colors/widths
  └── return Measurement to Overlay on completion

Session
  └── read by IOHandler on export
  └── written by IOHandler on import (via Overlay)
```

---

## Key Design Decisions

**Tools return Measurements, not side effects.** This keeps each tool self-contained and makes import/redraw straightforward — you can reconstruct any shape from its stored points.

**Settings is a shared mutable singleton.** Tools read it at draw-time (not at construction), so a color change mid-session affects the very next stroke without needing to recreate any objects.

**Triangle uses a multi-click state machine inside the tool itself.** The overlay doesn't need special-case logic for it — the tool manages its own "waiting for click 2 / click 3" state internally and only returns a `Measurement` on the third click.

**Import redraws via the same tool classes.** This means imported measurements look identical to live ones and don't require a separate rendering path.
