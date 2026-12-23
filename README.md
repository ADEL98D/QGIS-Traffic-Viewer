# QGIS-Traffic-Viewer

Traffic Viewer adds a Google Maps live-traffic overlay to QGIS as an XYZ tile layer. It can show the traffic layer by itself or combine it with a base map such as a roadmap, satellite imagery, terrain, or hybrid imagery.

Version **0.2** is built for **QGIS 4.x / Qt 6** while retaining backward compatibility with **QGIS 3.40 LTR and newer** on Qt 5. The metadata supports **QGIS 3.40 through 4.99**.

## Install

### From the QGIS Plugin Repository

1. Open **Plugins > Manage and Install Plugins**.
2. Search for **Traffic Viewer**.
3. Install version **0.2** and enable the plugin.

### From the ZIP package

1. Open **Plugins > Manage and Install Plugins**.
2. Choose **Install from ZIP**.
3. Select `traffic_viewer-0.2.zip`.
4. Enable **Traffic Viewer**.

After installation, open **Web > Traffic Viewer** or click the Traffic Viewer icon on the toolbar.

## Use

1. Choose a **Base map** from the dialog.
2. Set **Style** (default `3`) and, if needed, a label **Language** and **Annotations**.
3. Click **OK**. Traffic Viewer adds the layer named **Google Traffic** to the current project.
4. Run the tool again to change the options. Clicking **OK** replaces the layer previously created by the plugin.

| Option | Choices / behavior |
| --- | --- |
| Base map | Roads only, standard roadmap, terrain, altered roadmap, satellite only, terrain only, or hybrid |
| Style | `1`: labels in English and the local language; `2`: thicker roads and one language; `3`: roads only. Values from 1 to 5 are accepted. |
| Language | None, English, French, Arabic, Japanese, Chinese, or Russian. Choosing a language uses style `2`. |
| Annotations | Off or On. Turning annotations on changes style `3` to style `2` so labels can appear. |

The layer is an XYZ raster source in `EPSG:3857` with zoom levels 3 to 18. Changing the project CRS will reproject it like any other layer.

## Notes

- An internet connection is required to download traffic tiles.
- The plugin uses Google Maps traffic tiles through an undocumented endpoint. This is not an official Google Maps API, and Google may change, limit, or discontinue access at any time. Review Google's terms before using the layer in a published product.
- Traffic is a raster overlay; it is not a routable network or a live incident data table.

## Changes in 0.2

- Runs natively on QGIS 4.x / Qt 6 using `qgis.PyQt`, `QtGui.QAction`, `exec()`, and scoped Qt 6 enums where available, with runtime fallbacks that preserve QGIS 3.40+ / Qt 5 compatibility.
- Replaced the generated PyQt5-only resource module with a direct icon path.
- Rebuilt the dialog with current Qt widgets and removed the unused date field.
- Fixed XYZ URI encoding using `urllib.parse.quote`.
- Fixed annotation selection, which previously compared text values with booleans.
- Replaced the nested dialog loop with a single modal dialog.
- Reusing the tool now updates the plugin's existing traffic layer instead of adding duplicates.
- Set the metadata to `version=0.2`, `qgisMinimumVersion=3.40`, and `qgisMaximumVersion=4.99`, which lists the plugin for both QGIS 3.40+ and QGIS 4.x.

## Development checks

The URL helpers have no QGIS dependency and can be tested with the Python standard library:

```sh
python3 -m unittest discover -s tests -v
```

The plugin package can be built with `python3 scripts/build_package.py`. The archive contains a single top-level `traffic_viewer/` folder with `metadata.txt`, `__init__.py`, `LICENSE`, and the plugin runtime files.

## License

MIT. See [LICENSE](LICENSE).
