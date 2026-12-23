# -*- coding: utf-8 -*-
"""Traffic Viewer dialog."""

import os

from qgis.PyQt import QtWidgets, uic

from .traffic_url import (
    BASE_MAP_CODES,
    DEFAULT_STYLE,
    LANGUAGE_CODES,
    MAX_STYLE,
    MIN_STYLE,
)

FORM_CLASS, _ = uic.loadUiType(
    os.path.join(os.path.dirname(__file__), "traffic_viewer_dialog_base.ui")
)

BASE_MAP_LABELS = {
    "h": "Roads only (traffic overlay)",
    "m": "Standard roadmap",
    "p": "Terrain",
    "r": "Altered roadmap",
    "s": "Satellite only",
    "t": "Terrain only",
    "y": "Hybrid",
}

LANGUAGE_LABELS = {
    "none": "None (English + local names)",
    "en": "English",
    "fr": "French",
    "ar": "Arabic",
    "ja": "Japanese",
    "cn": "Chinese",
    "ru": "Russian",
}


class TrafficViewerDialog(QtWidgets.QDialog, FORM_CLASS):
    """Collect the options used to create the traffic layer."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)

        # Qt 6 exposes scoped StandardButton enums; Qt 5 keeps Ok/Cancel on
        # QDialogButtonBox itself. This uses scoped enums whenever available.
        button_types = getattr(
            QtWidgets.QDialogButtonBox,
            "StandardButton",
            QtWidgets.QDialogButtonBox,
        )
        self.buttonBox.setStandardButtons(
            button_types.Ok | button_types.Cancel
        )
        self.verticalLayout.insertStretch(
            self.verticalLayout.indexOf(self.buttonBox), 1
        )

        for code in BASE_MAP_CODES:
            self.cmbBaseMap.addItem(BASE_MAP_LABELS[code], code)

        for code in LANGUAGE_CODES:
            self.cmbLanguage.addItem(LANGUAGE_LABELS[code], code)

        self.spbStyle.setRange(MIN_STYLE, MAX_STYLE)
        self.spbStyle.setValue(DEFAULT_STYLE)

        # Store real booleans so the annotation option cannot be confused with
        # the non-empty strings "True" and "False" used by version 0.1.1.
        self.cmbAnnotation.addItem("Off - roads without labels", False)
        self.cmbAnnotation.addItem("On - labels and road names", True)
        self.cmbAnnotation.setCurrentIndex(0)

        self.cmbBaseMap.setCurrentIndex(BASE_MAP_CODES.index("h"))
        self.cmbLanguage.setCurrentIndex(LANGUAGE_CODES.index("none"))

        self.buttonBox.accepted.connect(self.accept)
        self.buttonBox.rejected.connect(self.reject)

    def selected_options(self):
        """Return the dialog choices as plain Python values."""
        return {
            "base_map": self.cmbBaseMap.currentData(),
            "style": self.spbStyle.value(),
            "language": self.cmbLanguage.currentData(),
            "annotations": bool(self.cmbAnnotation.currentData()),
        }
