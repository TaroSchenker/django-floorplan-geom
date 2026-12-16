import os
import sys
import unittest

import django
from django.conf import settings

if not settings.configured:
    settings.configure(
        DEBUG=True,
        SECRET_KEY="test-only-key",
        INSTALLED_APPS=[
            "django.contrib.contenttypes",
            "django_floorplan_geom",
        ],
        TEMPLATES=[
            {
                "BACKEND": "django.template.backends.django.DjangoTemplates",
                "APP_DIRS": True,
            }
        ],
        DATABASES={"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}},
    )
    django.setup()

from django.core.exceptions import ValidationError
from django.template import Context, Template
from django.test import SimpleTestCase

from django_floorplan_geom.validators import (
    validate_room_dimension,
    validate_room_polygon,
    validate_safe_room_label,
    validate_waste_percent,
)


class DjangoFloorplanGeomTests(SimpleTestCase):
    def test_validators_accept_valid_and_reject_invalid(self):
        validate_room_dimension(4.5)
        validate_waste_percent(10.0)
        validate_safe_room_label("Living Room 1")
        validate_room_polygon([[0, 0], [5, 0], [5, 4], [0, 4]])

        with self.assertRaises(ValidationError):
            validate_room_dimension(-1.0)
        with self.assertRaises(ValidationError):
            validate_waste_percent(80.0)
        with self.assertRaises(ValidationError):
            validate_safe_room_label("<script>alert(1)</script>")
        with self.assertRaises(ValidationError):
            validate_room_polygon([[0, 0], [4, 4], [4, 0], [0, 4]])

    def test_template_tag_renders_cleanly_with_zero_credit_links(self):
        tpl = Template(
            '{% load floorplan_tags %}'
            '{% floorplan_takeoff_card name="<script>Kitchen</script>" width_m=5.0 depth_m=4.0 wall_height_m=2.7 doors=1 windows=2 waste_pct=10 paint_coats=2 %}'
        )
        html = tpl.render(Context({}))
        self.assertIn("20.0 m2", html)
        self.assertIn("22.0 m2", html)
        # Strict zero-credit-link and zero-XSS assertion
        self.assertNotIn("<a ", html.lower())
        self.assertNotIn("<a>", html.lower())
        self.assertNotIn("http://", html.lower())
        self.assertNotIn("https://", html.lower())
        self.assertNotIn("<script", html.lower())

    def test_area_sqft_simple_tag(self):
        tpl = Template("{% load floorplan_tags %}{% floorplan_room_area_sqft 5.0 4.0 %}")
        out = tpl.render(Context({}))
        self.assertEqual(out.strip(), "215.3 sq ft")


if __name__ == "__main__":
    unittest.main()
