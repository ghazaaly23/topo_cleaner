import os
from qgis.PyQt.QtGui import QIcon
try:
    from qgis.PyQt.QtWidgets import QAction
except ImportError:  # Qt6 (QGIS 4)
    from qgis.PyQt.QtGui import QAction

from .dialog import CleanerDialog


class TopoCleaner:
    def __init__(self, iface):
        self.iface = iface
        self.action = None
        self.dlg = None

    def initGui(self):
        icon = QIcon(os.path.join(os.path.dirname(__file__), "icon.svg"))
        self.action = QAction(icon, "Topo Cleaner", self.iface.mainWindow())
        self.action.triggered.connect(self.run)
        self.iface.addPluginToVectorMenu("&Topo Cleaner", self.action)
        self.iface.addToolBarIcon(self.action)

    def unload(self):
        if self.dlg is not None:
            try:
                self.dlg.close()
            except Exception:
                pass
            self.dlg = None
        if self.action is not None:
            self.iface.removePluginVectorMenu("&Topo Cleaner", self.action)
            self.iface.removeToolBarIcon(self.action)
            self.action = None

    def run(self):
        self.dlg = CleanerDialog(self.iface)
        self.dlg.show()
