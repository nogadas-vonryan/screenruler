import math


def distance(p1: tuple[int, int], p2: tuple[int, int]) -> float:
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    return math.sqrt(dx * dx + dy * dy)


def midpoint(p1: tuple[int, int], p2: tuple[int, int]) -> tuple[int, int]:
    return ((p1[0] + p2[0]) // 2, (p1[1] + p2[1]) // 2)


def rect_dimensions(
    corner1: tuple[int, int], corner2: tuple[int, int]
) -> tuple[int, int, int, int]:
    x1, y1 = corner1
    x2, y2 = corner2
    width = abs(x2 - x1)
    height = abs(y2 - y1)
    return x1, y1, width, height


def circle_radius(center: tuple[int, int], edge: tuple[int, int]) -> float:
    return distance(center, edge)


def triangle_sides(
    p1: tuple[int, int], p2: tuple[int, int], p3: tuple[int, int]
) -> tuple[float, float, float]:
    return (distance(p1, p2), distance(p2, p3), distance(p3, p1))


def triangle_area(p1: tuple[int, int], p2: tuple[int, int], p3: tuple[int, int]) -> float:
    return abs(
        (p1[0] * (p2[1] - p3[1]) + p2[0] * (p3[1] - p1[1]) + p3[0] * (p1[1] - p2[1]))
        / 2.0
    )


def delta_xy(p1: tuple[int, int], p2: tuple[int, int]) -> tuple[int, int]:
    return (abs(p2[0] - p1[0]), abs(p2[1] - p1[1]))
