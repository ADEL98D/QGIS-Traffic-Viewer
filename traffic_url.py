"""Helpers for building Google Maps traffic XYZ layer sources.

This module has no QGIS imports so the URL logic can be tested independently.
"""

from urllib.parse import quote

BASE_MAP_CODES = ("h", "m", "p", "r", "s", "t", "y")
LANGUAGE_CODES = ("none", "en", "fr", "ar", "ja", "cn", "ru")

MIN_STYLE = 1
MAX_STYLE = 5
DEFAULT_STYLE = 3

LAYER_NAME = "Google Traffic"
TILE_URL = "https://mt0.google.com/vt"
ZOOM_MIN = 3
ZOOM_MAX = 18


def _is_true(value):
    """Return a real boolean for either Qt data values or legacy strings."""
    if isinstance(value, str):
        return value.strip().lower() == "true"
    return bool(value)


def resolve_style(style, language="none", annotations=False):
    """Resolve the style code sent to Google, using the original priorities.

    Style 1 shows labels in English and the local language, style 2 shows
    thicker roads with one language, and style 3 shows roads only. Selecting a
    language always uses style 2. Turning annotations on moves the road-only
    style (3) to style 2 so labels can be drawn.
    """
    if language not in LANGUAGE_CODES:
        raise ValueError("Unsupported language code: {!r}".format(language))

    try:
        style_number = int(style)
    except (TypeError, ValueError) as exc:
        raise ValueError("Style must be an integer") from exc

    style_number = max(MIN_STYLE, min(MAX_STYLE, style_number))

    if language != "none":
        return 2
    if _is_true(annotations) and style_number == 3:
        return 2
    return style_number


def build_tile_url(
    base_map, style=DEFAULT_STYLE, language="none", annotations=False
):
    """Build the raw XYZ tile URL (with {x}, {y}, {z} placeholders)."""
    if base_map not in BASE_MAP_CODES:
        raise ValueError("Unsupported base map code: {!r}".format(base_map))

    style_number = resolve_style(style, language, annotations)
    layers = "{}@221097413,traffic|seconds_into_week:-1".format(base_map)
    encoded_layers = quote(layers, safe="@,|:-")

    return (
        "{base}?lyrs={layers}&hl={language}&style={style}"
        "&x={{x}}&y={{y}}&z={{z}}"
    ).format(
        base=TILE_URL,
        layers=encoded_layers,
        language=quote(language, safe=""),
        style=style_number,
    )


def build_xyz_uri(
    base_map, style=DEFAULT_STYLE, language="none", annotations=False
):
    """Build the QGIS WMS-provider data source URI for an XYZ tile layer."""
    tile_url = build_tile_url(base_map, style, language, annotations)
    encoded_url = quote(tile_url, safe=":/")
    return (
        "type=xyz&url={url}&zmax={zmax}&zmin={zmin}&crs=EPSG3857"
    ).format(url=encoded_url, zmax=ZOOM_MAX, zmin=ZOOM_MIN)
