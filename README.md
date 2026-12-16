# django-floorplan-geom

Reusable MIT Django app providing Euclidean room polygon validators, room dimension/waste validators, deterministic material takeoff helpers, and zero-tracking, zero-outbound-link HTML template tags.

Maintained by [Floor Plan Drawer](https://floorplandrawer.com/) (Known by One, LLC). See the [scale floor plan guide](https://floorplandrawer.com/how-to-draw-a-floor-plan) or draw interactively in your browser at [floorplandrawer.com](https://floorplandrawer.com/).

## Installation

```bash
pip install django-floorplan-geom
```

Add `"django_floorplan_geom"` to `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    # ...
    "django_floorplan_geom",
]
```

## Template Tag Usage (Zero External Links or Scripts)

```django
{% load floorplan_tags %}
{% floorplan_takeoff_card name="Living Room" width_m=5.0 depth_m=4.0 wall_height_m=2.7 doors=1 windows=2 waste_pct=10 paint_coats=2 %}
```

## Model / Form Validators

```python
from django_floorplan_geom.validators import (
    validate_room_dimension,
    validate_room_polygon,
    validate_safe_room_label,
    validate_waste_percent,
)
```

MIT License. Indicative planning estimates only.
