"""Self-contained deterministic Euclidean room geometry and takeoff math for Django."""

from __future__ import annotations

import math
import re
from typing import Sequence, Tuple

EPSILON = 1e-9
MAX_COORD_M = 1000.0
SQFT_PER_SQM = 10.763910416709722
_LABEL_RE = re.compile(r"[^A-Za-z0-9 ]+")


def sanitize_room_label(label: str, fallback: str = "Room", max_length: int = 40) -> str:
    if not isinstance(label, str):
        return fallback
    cleaned = " ".join(_LABEL_RE.sub(" ", label).split())[:max_length].strip()
    return cleaned or fallback


def signed_area(points: Sequence[Tuple[float, float]]) -> float:
    if len(points) < 3:
        return 0.0
    ox, oy = points[0]
    total = 0.0
    n = len(points)
    for i in range(n):
        ax, ay = points[i]
        bx, by = points[(i + 1) % n]
        total += (ax - ox) * (by - oy) - (ay - oy) * (bx - ox)
    return total / 2.0


def _segments_intersect(a, b, c, d) -> bool:
    dx, dy = b[0] - a[0], b[1] - a[1]
    ex, ey = d[0] - c[0], d[1] - c[1]
    det = dx * ey - dy * ex
    if abs(det) <= EPSILON:
        return False
    t = ((c[0] - a[0]) * ey - (c[1] - a[1]) * ex) / det
    u = ((c[0] - a[0]) * dy - (c[1] - a[1]) * dx) / det
    return 0.0 <= t <= 1.0 and 0.0 <= u <= 1.0


def is_valid_polygon(points: Sequence[Tuple[float, float]]) -> bool:
    if not isinstance(points, (list, tuple)) or len(points) < 3 or len(points) > 32:
        return False
    for p in points:
        if not isinstance(p, (list, tuple)) or len(p) != 2:
            return False
        x, y = p
        if isinstance(x, bool) or isinstance(y, bool) or not isinstance(x, (int, float)) or not isinstance(y, (int, float)):
            return False
        if not (math.isfinite(x) and math.isfinite(y)) or abs(x) > MAX_COORD_M or abs(y) > MAX_COORD_M:
            return False
    if abs(signed_area(points)) <= EPSILON:
        return False
    n = len(points)
    for i in range(n):
        a, b = points[i], points[(i + 1) % n]
        if math.hypot(b[0] - a[0], b[1] - a[1]) <= EPSILON:
            return False
        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue
            if _segments_intersect(a, b, points[j], points[(j + 1) % n]):
                return False
    return True


def room_takeoff(
    *,
    name: str = "Room",
    width_m: float,
    depth_m: float,
    wall_height_m: float = 2.7,
    doors: int = 1,
    windows: int = 1,
    waste_pct: float = 10.0,
    paint_coats: int = 2,
    paint_coverage_sqm_per_l: float = 10.0,
) -> dict:
    clean = sanitize_room_label(name)
    w, d, h = float(width_m), float(depth_m), float(wall_height_m)
    area = w * d
    perim = 2.0 * (w + d)
    gross_wall = perim * h
    openings_area = max(0, int(doors)) * (0.9 * 2.1) + max(0, int(windows)) * (1.2 * 1.2)
    net_wall = max(0.0, gross_wall - openings_area)
    net_skirting = max(0.0, perim - max(0, int(doors)) * 0.9)
    mult = 1.0 + float(waste_pct) / 100.0
    return {
        "name": clean,
        "width_m": round(w, 2),
        "depth_m": round(d, 2),
        "area_sqm": round(area, 2),
        "area_sqft": round(area * SQFT_PER_SQM, 1),
        "perimeter_m": round(perim, 2),
        "net_wall_area_sqm": round(net_wall, 2),
        "flooring_order_sqm": round(area * mult, 2),
        "paint_liters": round((net_wall * int(paint_coats) / float(paint_coverage_sqm_per_l)) * mult, 2),
        "skirting_order_m": round(net_skirting * mult, 2),
        "waste_pct": round(float(waste_pct), 1),
        "paint_coats": int(paint_coats),
    }
