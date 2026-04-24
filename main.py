import sys
import zipfile
import os
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QPushButton, 
                             QLabel, QFileDialog, QMessageBox, QFrame, QInputDialog, QProgressDialog)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon, QFont
from PIL import Image

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class ModernConverter(QWidget):
    def __init__(self):
        super().__init__()
        self.selected_file = None
        self.initUI()
        self.setAcceptDrops(True)

    def initUI(self):
        self.setWindowTitle('eDoc NCourtStudio')
        self.setFixedSize(777, 555)
        
        icon_path = resource_path("icon.ico") 
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        # --- AÇIK KAHVE & KARAMEL MODERN TASARIM (QSS) ---
        self.setStyleSheet("""
            QWidget {
                background-color: #f5e8df; /* Açık Krem/Kağıt Arka Plan */
                font-family: 'Segoe UI Variable', 'Segoe UI', sans-serif;
            }
            QLabel {
                color: #5d4037; /* Koyu Çikolata Yazı */
            }
            #TitleLabel {
                font-size: 24px;
                font-weight: 700;
                color: #8b5a2b; /* Karamel Başlık */
                margin-top: 5px;
            }
            #StatusLabel {
                font-size: 13px;
                color: #8d7d77;
            }
            #DropZone {
                border: 2px dashed #000000;
                border-radius: 15px;
                background-color: #ffffff;
                margin: 5px;
            }
            QPushButton {
                background-color: #F2DBAE;
                color: #4e342e;
                border-radius: 10px;
                padding: 12px;
                font-weight: 600;
                border: 1px solid #d7ccc8;
            }
            QPushButton:hover {
                background-color: #d7ccc8;
            }
            QPushButton:pressed {
                background-color: #bcaaa4;
            }
            #ConvertBtn {
                background-color: #a1887f; /* Sütlü Kahve */
                color: white;
                border: none;
                margin-top: 5px;
            }
            #ConvertBtn:hover {
                background-color: #8d6e63;
            }
            #ConvertBtn:disabled {
                background-color: #e0e0e0;
                color: #9e9e9e;
                border: 1px solid #eeeeee;
            }
            #Footer {
                font-size: 11px;
                color: #000;
                font-weight: 400;
            }
        """)

        layout = QVBoxLayout()
        layout.setContentsMargins(35, 25, 35, 25)
        layout.setSpacing(18)

        # Başlık
        self.title = QLabel('eDoc NCourtStudio')
        self.title.setObjectName("TitleLabel")
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.title)

        # Sürükle Bırak Alanı
        self.drop_zone = QFrame()
        self.drop_zone.setObjectName("DropZone")
        drop_layout = QVBoxLayout(self.drop_zone)
        self.status_label = QLabel('File buraya sürüşdür\nvə ya seç')
        self.status_label.setObjectName("StatusLabel")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        drop_layout.addWidget(self.status_label)
        layout.addWidget(self.drop_zone)

        # Butonlar
        self.btn_open = QPushButton('📂 File Seç')
        self.btn_open.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_open.clicked.connect(self.showDialog)
        layout.addWidget(self.btn_open)

        self.btn_convert = QPushButton('🚀 PDF Olaraq Yaddaşa ver')
        self.btn_convert.setObjectName("ConvertBtn")
        self.btn_convert.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_convert.setEnabled(False)
        self.btn_convert.clicked.connect(self.processFile)
        layout.addWidget(self.btn_convert)

        # Alt Bilgi
        self.copyright = QLabel('© 2026 eDoc | RI')
        self.copyright.setObjectName("Footer")
        self.copyright.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.copyright)

        self.setLayout(layout)

    # --- Sürükle Bırak Fonksiyonları ---
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.accept()
            self.drop_zone.setStyleSheet("background-color: #efebe9; border: 2px solid #a1887f; border-radius: 15px;")
        else:
            event.ignore()

    def dragLeaveEvent(self, event):
        self.drop_zone.setStyleSheet("")

    def dropEvent(self, event):
        files = [u.toLocalFile() for u in event.mimeData().urls()]
        if files:
            self.handleFileSelection(files[0])

    def showDialog(self):
        fname, _ = QFileDialog.getOpenFileName(self, 'Dosya Seç', '', "eDoc/Resim (*.edoc *.jpg *.jpeg *.png)")
        if fname:
            self.handleFileSelection(fname)

    def handleFileSelection(self, fname):
        if fname.lower().endswith(('.edoc', '.jpg', '.jpeg', '.png')):
            self.selected_file = fname
            self.status_label.setText(f"✅ Seçildi:\n{os.path.basename(fname)}")
            self.btn_convert.setEnabled(True)
        else:
            QMessageBox.warning(self, 'Xəta', 'Dəstəklənməyən file formatı!')

    def processFile(self):
        if not self.selected_file: return
        
        save_path, _ = QFileDialog.getSaveFileName(self, 'Yaddaşa ver', '', "PDF File (*.pdf)")
        if not save_path: return
        
        progress = QProgressDialog("Converting...", None, 0, 0, self)
        progress.show()

        try:
            if zipfile.is_zipfile(self.selected_file):
                with zipfile.ZipFile(self.selected_file, 'r') as z:
                    pdfs = [f for f in z.namelist() if f.lower().endswith('.pdf')]
                    if pdfs:
                        target = pdfs[0]
                        if len(pdfs) > 1:
                            choice, ok = QInputDialog.getItem(self, "PDF Seç", "File Seç:", pdfs, 0, False)
                            if ok: target = choice
                            else: return
                        with open(save_path, 'wb') as f:
                            f.write(z.read(target))
                        QMessageBox.information(self, "Tamamlandı", "File PDF olaraq export olundu.")
                        return

            with Image.open(self.selected_file) as img:
                img.convert('RGB').save(save_path, "PDF")
            QMessageBox.information(self, "Tamamlandı", "Şəkil PDF formatına çevrildi.")
            
        except Exception as e:
            QMessageBox.critical(self, "Xəta", f"Proses sırasında xəta: {str(e)}")
        finally:
            progress.close()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI Variable Display", 10))
    window = ModernConverter()
    window.show()
    sys.exit(app.exec())