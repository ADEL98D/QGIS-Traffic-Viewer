# -*- coding: utf-8 -*-
"""Traffic Viewer QGIS plugin entry point."""

# noinspection PyPep8Naming
def classFactory(iface):  # pylint: disable=invalid-name
    """Load the TrafficViewer class from traffic_viewer.py."""
    from .traffic_viewer import TrafficViewer

    return TrafficViewer(iface)
