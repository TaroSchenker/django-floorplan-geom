from __future__ import annotations

from django import template

from ..geometry import room_takeoff

register = template.Library()


@register.inclusion_tag("django_floorplan_geom/takeoff_card.html")
def floorplan_takeoff_card(
    name: str = "Living Room",
    width_m: float = 5.0,
    depth_m: float = 4.0,
    wall_height_m: float = 2.7,
    doors: int = 1,
    windows: int = 1,
    waste_pct: float = 10.0,
    paint_coats: int = 2,
):
    """Render a clean, self-contained HTML material takeoff summary with zero outbound links."""
    return {
        "takeoff": room_takeoff(
            name=name,
            width_m=width_m,
            depth_m=depth_m,
            wall_height_m=wall_height_m,
            doors=doors,
            windows=windows,
            waste_pct=waste_pct,
            paint_coats=paint_coats,
        )
    }


@register.simple_tag
def floorplan_room_area_sqft(width_m: float, depth_m: float) -> str:
    data = room_takeoff(width_m=width_m, depth_m=depth_m)
    return f"{data['area_sqft']:.1f} sq ft"
