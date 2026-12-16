from __future__ import annotations

import math
from django.core.exceptions import ValidationError

from .geometry import is_valid_polygon, sanitize_room_label


def validate_room_dimension(value: float) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValidationError("Room dimension must be a finite number in meters.")
    if value < 0.2 or value > 500.0:
        raise ValidationError("Room dimension must be between 0.2 m and 500.0 m.")


def validate_waste_percent(value: float) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValidationError("Waste percentage must be a finite number.")
    if value < 0.0 or value > 50.0:
        raise ValidationError("Waste percentage must be between 0% and 50%.")


def validate_room_polygon(value) -> None:
    if not is_valid_polygon(value):
        raise ValidationError("Room polygon must have 3-32 finite vertices without self-intersections.")


def validate_safe_room_label(value: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValidationError("Room label cannot be empty.")
    if sanitize_room_label(value, fallback="") != " ".join(value.split()):
        raise ValidationError("Room label may contain only letters, numbers, and spaces (max 40 characters).")
