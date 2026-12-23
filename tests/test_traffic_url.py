"""Unit tests for the dependency-free traffic URL builders."""

import os
import sys
import unittest
from urllib.parse import parse_qs, unquote, urlparse

sys.path.insert(
    0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

from traffic_url import (  # noqa: E402
    BASE_MAP_CODES,
    LANGUAGE_CODES,
    build_tile_url,
    build_xyz_uri,
    resolve_style,
)


class ResolveStyleTests(unittest.TestCase):
    def test_road_only_default(self):
        self.assertEqual(resolve_style(3, "none", False), 3)

    def test_manual_styles_are_kept_without_labels(self):
        self.assertEqual(resolve_style(1, "none", False), 1)
        self.assertEqual(resolve_style(2, "none", False), 2)
        self.assertEqual(resolve_style(5, "none", False), 5)

    def test_annotations_change_road_only_to_labelled(self):
        self.assertEqual(resolve_style(3, "none", True), 2)
        self.assertEqual(resolve_style(1, "none", True), 1)

    def test_selected_language_uses_style_two(self):
        self.assertEqual(resolve_style(1, "fr", False), 2)
        self.assertEqual(resolve_style(5, "ar", False), 2)

    def test_legacy_string_annotations_are_not_truthy(self):
        self.assertEqual(resolve_style(3, "none", "False"), 3)
        self.assertEqual(resolve_style(3, "none", "True"), 2)

    def test_style_is_clamped(self):
        self.assertEqual(resolve_style(-4, "none", False), 1)
        self.assertEqual(resolve_style(99, "none", False), 5)

    def test_invalid_input_raises(self):
        with self.assertRaises(ValueError):
            resolve_style("not-a-number")
        with self.assertRaises(ValueError):
            resolve_style(3, "xx", False)


class TileUrlTests(unittest.TestCase):
    def test_all_supported_options_build(self):
        for base_map in BASE_MAP_CODES:
            for language in LANGUAGE_CODES:
                for annotations in (False, True):
                    url = build_tile_url(base_map, 3, language, annotations)
                    self.assertTrue(url.startswith("https://mt0.google.com/vt?"))
                    self.assertIn("x={x}&y={y}&z={z}", url)

    def test_tile_url_contents(self):
        url = build_tile_url("m", 3, "en", True)
        parsed = urlparse(url)
        query = parse_qs(parsed.query)
        self.assertEqual(parsed.netloc, "mt0.google.com")
        self.assertEqual(parsed.path, "/vt")
        self.assertEqual(
            query["lyrs"], ["m@221097413,traffic|seconds_into_week:-1"]
        )
        self.assertEqual(query["hl"], ["en"])
        self.assertEqual(query["style"], ["2"])
        self.assertEqual(query["x"], ["{x}"])
        self.assertEqual(query["y"], ["{y}"])
        self.assertEqual(query["z"], ["{z}"])

    def test_tile_url_encodes_reserved_characters(self):
        url = build_tile_url("h", 3, "none", False)
        self.assertIn("traffic%7Cseconds_into_week", url)
        self.assertEqual(url.count("?"), 1)
        self.assertIn("&style=3&", url)

    def test_invalid_codes_raise(self):
        with self.assertRaises(ValueError):
            build_tile_url("z", 3, "none", False)
        with self.assertRaises(ValueError):
            build_tile_url("h", 3, "xx", False)


class XyzUriTests(unittest.TestCase):
    def test_xyz_uri_is_safely_encoded(self):
        uri = build_xyz_uri("h", 3, "none", False)
        params = dict(
            part.split("=", 1) for part in uri.split("&")
        )
        self.assertEqual(params["type"], "xyz")
        self.assertEqual(params["zmax"], "18")
        self.assertEqual(params["zmin"], "3")
        self.assertEqual(params["crs"], "EPSG3857")

        encoded_url = uri.split("&url=", 1)[1].split("&zmax=", 1)[0]
        self.assertNotIn("?", encoded_url)
        self.assertNotIn("|", encoded_url)
        self.assertNotIn("{", encoded_url)
        self.assertNotIn("&", encoded_url)

        decoded_url = unquote(encoded_url)
        self.assertEqual(decoded_url, build_tile_url("h", 3, "none", False))
        self.assertEqual(
            decoded_url,
            "https://mt0.google.com/vt?lyrs=h@221097413,traffic"
            "%7Cseconds_into_week:-1&hl=none&style=3&x={x}&y={y}&z={z}",
        )

    def test_xyz_uri_with_selected_language(self):
        uri = build_xyz_uri("y", 1, "ar", True)
        decoded_url = unquote(
            uri.split("&url=", 1)[1].split("&zmax=", 1)[0]
        )
        self.assertIn("y%40221097413%2Ctraffic%257C", uri)
        self.assertIn("lyrs=y@221097413,traffic%7C", decoded_url)
        self.assertIn("hl=ar", decoded_url)
        self.assertIn("style=2", decoded_url)


if __name__ == "__main__":
    unittest.main()
