import csv
import json
from typing import List

from config import Measurement


def export(session: List[Measurement], filepath: str, format: str = "json") -> None:
    if format == "json":
        _export_json(session, filepath)
    elif format == "csv":
        _export_csv(session, filepath)


def _export_json(session: List[Measurement], filepath: str) -> None:
    data = [m.to_dict() for m in session]
    with open(filepath, "w") as f:
        json.dump(data, f, indent=2)


def _export_csv(session: List[Measurement], filepath: str) -> None:
    with open(filepath, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "tool", "points", "computed", "color", "timestamp"])
        for m in session:
            points_str = ";".join([f"({p[0]},{p[1]})" for p in m.points])
            computed_str = ";".join([f"{k}={v}" for k, v in m.computed.items()])
            writer.writerow([m.id, m.tool, points_str, computed_str, m.color, m.timestamp])


def import_(filepath: str) -> List[Measurement]:
    if filepath.endswith(".json"):
        return _import_json(filepath)
    elif filepath.endswith(".csv"):
        return _import_csv(filepath)
    return []


def _import_json(filepath: str) -> List[Measurement]:
    with open(filepath, "r") as f:
        data = json.load(f)
    return [Measurement.from_dict(item) for item in data]


def _import_csv(filepath: str) -> List[Measurement]:
    measurements = []
    with open(filepath, "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            points = []
            if row.get("points"):
                for p in row["points"].split(";"):
                    p = p.strip("()")
                    x, y = p.split(",")
                    points.append((int(x), int(y)))

            computed = {}
            if row.get("computed"):
                for item in row["computed"].split(";"):
                    if "=" in item:
                        k, v = item.split("=")
                        try:
                            computed[k] = float(v)
                        except ValueError:
                            computed[k] = v

            measurements.append(
                Measurement(
                    id=row.get("id", ""),
                    tool=row.get("tool", ""),
                    points=points,
                    computed=computed,
                    color=row.get("color", "#FF0000"),
                    timestamp=row.get("timestamp", ""),
                )
            )
    return measurements
