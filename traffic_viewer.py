# -*- coding: utf-8 -*-
"""
/***************************************************************************
 TrafficViewer
                                 A QGIS plugin
 Adds a Google Maps traffic overlay as an XYZ tile layer in QGIS.
                              -------------------
        begin                : 2021-11-12
        copyright            : (C) 2021 by Adel HADDID, Amine LARBI
        email                : adel.haddid@etu.usthb.dz
 ***************************************************************************/

/***************************************************************************
 *                                                                         *
 *   This program is free software; you can redistribute it and/or modify  *
 *   it under the terms of the GNU General Public License as published by  *
 *   the Free Software Foundation; either version 2 of the License, or     *
 *   (at your option) any later version.                                   *
 *                                                                         *
 ***************************************************************************/
"""

import os

from qgis.core import QgsProject, QgsRasterLayer
from qgis.PyQt import QtGui, QtWidgets
from qgis.PyQt.QtCore import QCoreApplication, QSettings, QTranslator
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QMessageBox

# QAction lives in QtGui on Qt 6 (QGIS 4) and QtWidgets on Qt 5 (QGIS 3).
QAction = getattr(QtGui, "QAction", None) or getattr(QtWidgets, "QAction")

from .traffic_url import LAYER_NAME, build_xyz_uri
from .traffic_viewer_dialog import TrafficViewerDialog


class TrafficViewer:
    """QGIS plugin implementation."""

    def __init__(self, iface):
        self.iface = iface
        self.plugin_dir = os.path.dirname(__file__)
        self.actions = []
        self.menu = self.tr("&Traffic Viewer")
        self.dlg = None
        self.layer_id = None

        locale_setting = QSettings().value("locale/userLocale", "en")
        locale = str(locale_setting or "en")[:2]
        locale_path = os.path.join(
            self.plugin_dir,
            "i18n",
            "TrafficViewer_{}.qm".format(locale),
        )

        if os.path.exists(locale_path):
            self.translator = QTranslator()
            if self.translator.load(locale_path):
                QCoreApplication.installTranslator(self.translator)

    def tr(self, message):
        """Translate a string for this plugin."""
        return QCoreApplication.translate("TrafficViewer", message)

    def add_action(
        self,
        icon_path,
        text,
        callback,
        enabled_flag=True,
        add_to_menu=True,
        add_to_toolbar=True,
        status_tip=None,
        whats_this=None,
        parent=None,
    ):
        """Create a toolbar/menu action and register it with QGIS."""
        action = QAction(QIcon(icon_path), text, parent)
        action.triggered.connect(callback)
        action.setEnabled(enabled_flag)

        if status_tip is not None:
            action.setStatusTip(status_tip)

        if whats_this is not None:
            action.setWhatsThis(whats_this)

        if add_to_toolbar:
            self.iface.addToolBarIcon(action)

        if add_to_menu:
            self.iface.addPluginToWebMenu(self.menu, action)

        self.actions.append(action)
        return action

    def initGui(self):
        """Create the Traffic Viewer action in the Web menu and toolbar."""
        icon_path = os.path.join(self.plugin_dir, "icon.png")
        self.add_action(
            icon_path,
            text=self.tr("Traffic Viewer"),
            callback=self.run,
            status_tip=self.tr("Add a Google Maps traffic overlay to the map"),
            parent=self.iface.mainWindow(),
        )

    def unload(self):
        """Remove the plugin action and close the cached dialog."""
        for action in self.actions:
            self.iface.removePluginWebMenu(self.menu, action)
            self.iface.removeToolBarIcon(action)
        self.actions = []

        if self.dlg is not None:
            self.dlg.close()
            self.dlg.deleteLater()
            self.dlg = None

    def run(self):
        """Show the dialog and load or update the traffic layer on OK."""
        if self.dlg is None:
            self.dlg = TrafficViewerDialog(self.iface.mainWindow())

        if self.dlg.exec():
            self.load_traffic_layer(self.dlg.selected_options())

    def load_traffic_layer(self, options):
        """Create the XYZ layer and replace the previously loaded one."""
        source_uri = build_xyz_uri(
            options["base_map"],
            options["style"],
            options["language"],
            options["annotations"],
        )
        layer = QgsRasterLayer(source_uri, LAYER_NAME, "wms")
        parent = self.dlg if self.dlg is not None else self.iface.mainWindow()

        if not layer.isValid():
            QMessageBox.warning(
                parent,
                self.tr("Traffic Viewer"),
                self.tr(
                    "QGIS could not create the Google traffic layer.\n\n"
                    "Check that the plugin is installed correctly and try again."
                ),
            )
            return False

        project = QgsProject.instance()
        if self.layer_id and project.mapLayer(self.layer_id) is not None:
            project.removeMapLayer(self.layer_id)

        project.addMapLayer(layer)
        self.layer_id = layer.id()
        return True
