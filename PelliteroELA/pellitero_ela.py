from qgis.PyQt import QtWidgets
import os
import sys
import subprocess


class PelliteroELAPlugin:
    def __init__(self, iface):
        self.iface = iface
        self.menu = '&Pellitero ELA'
        self.actions = []

    def initGui(self):
        # create actions
        a1 = QtWidgets.QAction('Run AABR (single DEM)', self.iface.mainWindow())
        a1.triggered.connect(self.run_aabr)
        self.iface.addPluginToMenu(self.menu, a1)
        self.actions.append(a1)

        a2 = QtWidgets.QAction('Run AAR (single DEM)', self.iface.mainWindow())
        a2.triggered.connect(self.run_aar)
        self.iface.addPluginToMenu(self.menu, a2)
        self.actions.append(a2)

        a3 = QtWidgets.QAction('Run AAR/AABR/AA (ratios)', self.iface.mainWindow())
        a3.triggered.connect(self.run_ratios)
        self.iface.addPluginToMenu(self.menu, a3)
        self.actions.append(a3)

        a4 = QtWidgets.QAction('Batch: multiple rasters (Osmaston)', self.iface.mainWindow())
        a4.triggered.connect(self.run_batch)
        self.iface.addPluginToMenu(self.menu, a4)
        self.actions.append(a4)

    def unload(self):
        for a in self.actions:
            self.iface.removePluginMenu(self.menu, a)

    # helpers
    def _ask_file(self, title, filter='All Files (*)'):
        fp, _ = QtWidgets.QFileDialog.getOpenFileName(self.iface.mainWindow(), title, '', filter)
        return fp

    def _ask_folder(self, title):
        fp = QtWidgets.QFileDialog.getExistingDirectory(self.iface.mainWindow(), title, '')
        return fp

    def _ask_text(self, title, label, default=''):
        text, ok = QtWidgets.QInputDialog.getText(self.iface.mainWindow(), title, label, text=default)
        if ok:
            return text
        return None

    def _run_module_function(self, module_name, func_name, args):
        # ensure plugin's bundled scripts folder is on sys.path
        scripts_dir = os.path.normpath(os.path.join(os.path.dirname(__file__), 'scripts'))
        if scripts_dir not in sys.path:
            sys.path.insert(0, scripts_dir)
        try:
            module = __import__(module_name)
            func = getattr(module, func_name)
            res = func(*args)
            QtWidgets.QMessageBox.information(self.iface.mainWindow(), 'Success', str(res))
            return res
        except Exception as e:
            QtWidgets.QMessageBox.critical(self.iface.mainWindow(), 'Exception', str(e))
            return None

    # actions
    def run_aabr(self):
        dem = self._ask_file('Choose DEM (raster)')
        if not dem:
            return
        out = self._ask_folder('Choose output folder')
        if not out:
            return
        interval = self._ask_text('Interval', 'Enter interval (integer)', '50')
        if interval is None:
            return
        br = self._ask_text('Balance ratio', 'Enter balance ratio (e.g. 0.7)', '0.7')
        if br is None:
            return
        # call run_aabr from AABR_un_DEM
        self._run_module_function('AABR_un_DEM', 'run_aabr', [dem, out, int(interval), float(br)])

    def run_aar(self):
        dem = self._ask_file('Choose DEM (raster)')
        if not dem:
            return
        out = self._ask_folder('Choose output folder')
        if not out:
            return
        interval = self._ask_text('Interval', 'Enter interval (integer)', '50')
        if interval is None:
            return
        ratio = self._ask_text('Ratio', 'Enter ratio (e.g. 0.7)', '0.7')
        if ratio is None:
            return
        self._run_module_function('AAR_un_DEM', 'run_aar', [dem, out, int(interval), float(ratio)])

    def run_ratios(self):
        dem = self._ask_file('Choose DEM (raster)')
        if not dem:
            return
        out = self._ask_folder('Choose output folder')
        if not out:
            return
        interval = self._ask_text('Interval', 'Enter interval (integer)', '50')
        if interval is None:
            return
        ratiosAAR = self._ask_text('AAR range', 'Enter min max step (space separated, e.g. "0.6 0.8 0.05")', '0.6 0.8 0.05')
        if ratiosAAR is None:
            return
        ratiosAABR = self._ask_text('AABR range', 'Enter min max step (space separated)', '0.7 0.9 0.05')
        if ratiosAABR is None:
            return
        self._run_module_function('AAR_AABR_AA_un_DEM_several_ratios', 'run_ratios', [dem, out, int(interval), ratiosAAR, ratiosAABR])

    def run_batch(self):
        ws = self._ask_folder('Choose workspace folder containing rasters')
        if not ws:
            return
        interval = self._ask_text('Interval', 'Enter interval (integer)', '50')
        if interval is None:
            return
        ratiosAAR = self._ask_text('AAR range', 'Enter min max step (space separated, e.g. "0.6 0.8 0.05")', '0.6 0.8 0.05')
        if ratiosAAR is None:
            return
        ratiosAABR = self._ask_text('AABR range', 'Enter min max step (space separated)', '0.7 0.9 0.05')
        if ratiosAABR is None:
            return
        self._run_module_function('ELA_AABR_1.0_several_raster_osmaston_implemented', 'run_batch', [ws, int(interval), ratiosAAR, ratiosAABR])
