# PelliteroELA QGIS plugin

Plugin minimal for running the converted ELA/AAR/AABR/AA scripts inside QGIS.

Installation
- Copy the folder `PelliteroELA` to your QGIS plugins folder (for example `%APPDATA%\QGIS\QGIS3\profiles\default\python\plugins` on Windows).
- Restart QGIS and enable the plugin in the Plugin Manager.

Usage
- Use menu `Pellitero ELA` to access the four actions. Each action will ask for inputs (DEM, folder, interval, ratios) and run the corresponding script using the QGIS Python interpreter.

Notes
- Requires GDAL/OGR Python bindings (osgeo) and numpy available in the Python environment used by QGIS.
- Scripts are located in the parent folder of the plugin; ensure they remain in place relative to the plugin.
