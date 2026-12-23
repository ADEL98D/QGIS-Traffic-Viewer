#!/usr/bin/env python3
"""Build the upload-ready QGIS plugin ZIP for Traffic Viewer."""

import configparser
import os
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")
PACKAGE_NAME = "traffic_viewer"

RUNTIME_FILES = (
    "__init__.py",
    "LICENSE",
    "README.md",
    "icon.png",
    "metadata.txt",
    "traffic_url.py",
    "traffic_viewer.py",
    "traffic_viewer_dialog.py",
    "traffic_viewer_dialog_base.ui",
)


def read_metadata():
    metadata = configparser.ConfigParser(interpolation=None)
    metadata.optionxform = str
    with open(os.path.join(ROOT, "metadata.txt"), encoding="utf-8") as handle:
        metadata.read_file(handle)
    return metadata["general"]


def build():
    version = read_metadata()["version"]
    os.makedirs(DIST, exist_ok=True)
    archive_path = os.path.join(DIST, "traffic_viewer-{}.zip".format(version))

    with zipfile.ZipFile(
        archive_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9
    ) as archive:
        for relative_path in RUNTIME_FILES:
            source = os.path.join(ROOT, relative_path)
            if not os.path.isfile(source):
                raise FileNotFoundError(source)
            archive.write(
                source,
                "{}/{}".format(PACKAGE_NAME, relative_path),
            )

    return archive_path


if __name__ == "__main__":
    print(build())
