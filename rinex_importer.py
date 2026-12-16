import os
import math
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (QAction, QFileDialog, QMessageBox, QDialog, 
                                QVBoxLayout, QHBoxLayout, QPushButton, 
                                QLineEdit, QTextEdit, QLabel, QProgressBar)
from qgis.core import (QgsProject, QgsVectorLayer, QgsFeature, 
                       QgsGeometry, QgsPointXY, Qgis, QgsField)
from qgis.PyQt.QtGui import QIcon

class RinexDialog(QDialog):
    def __init__(self, parent=None):
        super(RinexDialog, self).__init__(parent)
        self.setWindowTitle("RINEX to Shapefile Pro - Khalid Lahjouji")
        self.setMinimumSize(550, 450)

        layout = QVBoxLayout()

        # Dossier
        self.label = QLabel("Dossier source des fichiers RINEX :")
        layout.addWidget(self.label)
        
        browse_layout = QHBoxLayout()
        self.folder_input = QLineEdit()
        self.browse_btn = QPushButton("Parcourir...")
        browse_layout.addWidget(self.folder_input)
        browse_layout.addWidget(self.browse_btn)
        layout.addLayout(browse_layout)

        # Zone de Log
        layout.addWidget(QLabel("Journal d'activité :"))
        self.log_area = QTextEdit()
        self.log_area.setReadOnly(True)
        self.log_area.setStyleSheet("background-color: #1e1e1e; color: #00ff00; font-family: 'Consolas', 'Courier';")
        layout.addWidget(self.log_area)

        # Progression
        self.progress = QProgressBar()
        layout.addWidget(self.progress)

        # Boutons
        btn_layout = QHBoxLayout()
        self.run_btn = QPushButton("Importer dans QGIS")
        self.run_btn.setStyleSheet("background-color: #27ae60; color: white; font-weight: bold; height: 30px;")
        self.close_btn = QPushButton("Fermer")
        btn_layout.addWidget(self.run_btn)
        btn_layout.addWidget(self.close_btn)
        layout.addLayout(btn_layout)

        self.setLayout(layout)

class RinexImporterPlugin:
    def __init__(self, iface):
        self.iface = iface
        self.action = None

    def initGui(self):
        # Icône native QGIS pour les points
        icon = QIcon(os.path.join(os.path.dirname(__file__), "icons", "logo.ico"))
        self.action = QAction(icon, "RINEX Importer Pro", self.iface.mainWindow())
        self.action.triggered.connect(self.run)
        self.iface.addVectorToolBarIcon(self.action)

    def unload(self):
        self.iface.removeVectorToolBarIcon(self.action)

    def ecef_to_geodetic(self, x, y, z):
        a, e2 = 6378137.0, 0.00669437999014
        lon = math.atan2(y, x)
        p = math.sqrt(x**2 + y**2)
        lat = math.atan2(z, p * (1 - e2))
        for _ in range(5):
            N = a / math.sqrt(1 - e2 * math.sin(lat)**2)
            alt = p / math.cos(lat) - N
            lat = math.atan2(z, p * (1 - e2 * (N / (N + alt))))
        return round(math.degrees(lat), 9), round(math.degrees(lon), 9), round(alt, 3)

    def parse_rinex(self, file_path):
        """Extraction exhaustive des données RINEX"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
            
            data = {
                "file": os.path.basename(file_path),
                "station": "N/A",
                "antenna_h": 0.0,
                "x": 0.0, "y": 0.0, "z": 0.0,
                "lat": 0.0, "lon": 0.0, "alt": 0.0
            }
            
            found_pos = False
            for line in lines:
                # Nom de la station
                if "MARKER NAME" in line:
                    data["station"] = line[:60].strip()
                
                # Hauteur d'antenne (DELTA H)
                elif "ANTENNA: DELTA H/E/N" in line:
                    parts = line[:60].split()
                    if len(parts) >= 1:
                        try:
                            data["antenna_h"] = float(parts[0])
                        except ValueError: pass
                
                # Position XYZ
                elif "APPROX POSITION XYZ" in line:
                    p = line[:60].split()
                    if len(p) >= 3:
                        data["x"], data["y"], data["z"] = float(p[0]), float(p[1]), float(p[2])
                        lat, lon, alt = self.ecef_to_geodetic(data["x"], data["y"], data["z"])
                        data["lat"], data["lon"], data["alt"] = lat, lon, alt
                        found_pos = True
                
                if "END OF HEADER" in line: break
            
            return data if found_pos else None
        except Exception as e:
            return None

    def run(self):
        dlg = RinexDialog()
        
        def select_folder():
            folder = QFileDialog.getExistingDirectory(dlg, "Choisir le dossier racine")
            if folder: dlg.folder_input.setText(folder)

        def process():
            folder = dlg.folder_input.text()
            if not folder or not os.path.exists(folder):
                QMessageBox.warning(dlg, "Erreur", "Dossier invalide.")
                return

            exts = ('.obs', '.rnx', '.24o', '.25o', '.26o')
            files = [os.path.join(r, fn) for r, _, f in os.walk(folder) for fn in f if fn.lower().endswith(exts)]

            if not files:
                QMessageBox.warning(dlg, "Attention", "Aucun fichier RINEX trouvé.")
                return

            # Définition des champs de la couche QGIS
            uri = ("Point?crs=EPSG:4326"
                   "&field=Fichier:string(100)"
                   "&field=Station:string(50)"
                   "&field=Antenne_H:double"
                   "&field=Latitude:double"
                   "&field=Longitude:double"
                   "&field=Ellips_H:double"
                   "&field=X_ECEF:double"
                   "&field=Y_ECEF:double"
                   "&field=Z_ECEF:double")
            
            layer = QgsVectorLayer(uri, "Import_RINEX_Khalid", "memory")
            pr = layer.dataProvider()

            dlg.log_area.append(f">> Analyse de {len(files)} fichiers...")
            dlg.progress.setMaximum(len(files))
            
            features = []
            for i, f_path in enumerate(files):
                res = self.parse_rinex(f_path)
                if res:
                    feat = QgsFeature()
                    feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(res["lon"], res["lat"])))
                    # Ordre des attributs correspondant à l'URI
                    feat.setAttributes([
                        res["file"], res["station"], res["antenna_h"],
                        res["lat"], res["lon"], res["alt"],
                        res["x"], res["y"], res["z"]
                    ])
                    features.append(feat)
                    dlg.log_area.append(f"OK: {res['file']} (H={res['antenna_h']})")
                else:
                    dlg.log_area.append(f"IGNORÉ: {os.path.basename(f_path)} (Pas de XYZ)")
                
                dlg.progress.setValue(i + 1)
                dlg.repaint()

            pr.addFeatures(features)
            layer.updateExtents()
            QgsProject.instance().addMapLayer(layer)

            dlg.log_area.append(f"\nTerminé ! {len(features)} points importés.")
            QMessageBox.information(dlg, "Succès", f"L'importation est terminée.\n{len(features)} points chargés.")

        dlg.browse_btn.clicked.connect(select_folder)
        dlg.run_btn.clicked.connect(process)
        dlg.close_btn.clicked.connect(dlg.close)
        dlg.exec_()