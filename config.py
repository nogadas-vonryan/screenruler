import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


LINE_COLOR_DEFAULT = "#EF4444"
TEXT_COLOR_DEFAULT = "#FFFFFF"
BG_COLOR_DEFAULT = "#000000"

TRANSPARENCY_DEFAULT = 0.7
LINE_WIDTH_DEFAULT = 2
FONT_SIZE_DEFAULT = 8
FONT_FAMILY_DEFAULT = "Arial"

POINT_MARKER_SIZE = 10
TRIANGLE_CLICK_THRESHOLD = 5

TOOL_TYPES = ["line", "point", "rect", "circle", "triangle"]


class Settings:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self.line_color = LINE_COLOR_DEFAULT
        self.text_color = TEXT_COLOR_DEFAULT
        self.bg_color = BG_COLOR_DEFAULT
        self.transparency = TRANSPARENCY_DEFAULT
        self.line_width = LINE_WIDTH_DEFAULT
        self.font_size = FONT_SIZE_DEFAULT
        self.font_family = FONT_FAMILY_DEFAULT
        self.current_tool = "line"

    def update_color(self, new_line_color: str):
        self.line_color = new_line_color
        r = int(new_line_color[1:3], 16)
        g = int(new_line_color[3:5], 16)
        b = int(new_line_color[5:7], 16)
        brightness = (r + g + b) / 3
        self.text_color = "#000000" if brightness > 128 else "#FFFFFF"

    def to_dict(self) -> dict[str, Any]:
        return {
            "line_color": self.line_color,
            "text_color": self.text_color,
            "bg_color": self.bg_color,
            "transparency": self.transparency,
            "line_width": self.line_width,
            "font_size": self.font_size,
            "font_family": self.font_family,
            "current_tool": self.current_tool,
        }


@dataclass
class Measurement:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    tool: str = ""
    points: list[tuple[int, int]] = field(default_factory=list)
    computed: dict[str, Any] = field(default_factory=dict)
    color: str = LINE_COLOR_DEFAULT
    timestamp: str = field(default_factory=lambda: str(datetime.now()))

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "tool": self.tool,
            "points": self.points,
            "computed": self.computed,
            "color": self.color,
            "timestamp": self.timestamp,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Measurement":
        return cls(
            id=data.get("id", str(uuid.uuid4())),
            tool=data.get("tool", ""),
            points=[tuple(p) for p in data.get("points", [])],
            computed=data.get("computed", {}),
            color=data.get("color", LINE_COLOR_DEFAULT),
            timestamp=data.get("timestamp", ""),
        )


class Session:
    def __init__(self):
        self._measurements: list[Measurement] = []

    def add(self, measurement: Measurement):
        self._measurements.append(measurement)

    def remove_all(self):
        self._measurements.clear()

    def get_all(self) -> list[Measurement]:
        return list(self._measurements)

    def from_list(self, measurements: list[Measurement]):
        self._measurements = list(measurements)
