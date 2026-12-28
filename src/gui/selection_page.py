from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox
from PyQt6.QtCore import Qt, pyqtSignal
from logic.translator import t, Translator

class FeatureWidget(QWidget):
    """
    A custom widget that groups a button and its description.
    """
    clicked = pyqtSignal()

    def __init__(self, title_key, desc_key, color, parent=None):
        super().__init__(parent)
        self.title_key = title_key
        self.desc_key = desc_key
        self.color = color
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.btn = QPushButton()
        self.btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn.clicked.connect(self.clicked.emit)

        self.desc = QLabel()
        self.desc.setWordWrap(True)
        self.desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.desc.setStyleSheet("font-size: 14px; color: #bdc3c7; margin-top: 10px;")

        layout.addWidget(self.btn)
        layout.addWidget(self.desc)
        self.retranslate_ui()

    def retranslate_ui(self):
        self.btn.setText(t(self.title_key))
        self.btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {self.color};
                color: white;
                border-radius: 15px;
                padding: 20px;
                font-size: 20px;
                font-weight: bold;
                min-height: 100px;
            }}
            QPushButton:hover {{
                background-color: {self.color};
                border: 2px solid #ecf0f1;
            }}
        """)
        self.desc.setText(t(self.desc_key))

class SelectionPage(QWidget):
    """
    Landing page for the application where users select the desired function.
    """
    functionSelected = pyqtSignal(str)  # Emits the name of the selected function
    languageChanged = pyqtSignal()      # Emits when language is switched

    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(50, 50, 50, 50)
        self.layout.setSpacing(30)

        # Language Selector (Top Right)
        lang_layout = QHBoxLayout()
        lang_layout.addStretch()
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(["Español", "English"])
        self.lang_combo.setCurrentText("Español" if Translator().current_lang == "es" else "English")
        self.lang_combo.currentTextChanged.connect(self._change_language)
        lang_layout.addWidget(self.lang_combo)
        self.layout.addLayout(lang_layout)

        # Title Section
        self.title_label = QLabel()
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_label.setStyleSheet("font-size: 48px; font-weight: bold; color: #3498db;")
        self.layout.addWidget(self.title_label)

        self.subtitle_label = QLabel()
        self.subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.subtitle_label.setStyleSheet("font-size: 18px; color: #bdc3c7;")
        self.layout.addWidget(self.subtitle_label)

        self.limits_label = QLabel()
        self.limits_label.setWordWrap(True)
        self.limits_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.limits_label.setStyleSheet(
            "font-size: 13px; color: #bdc3c7; background-color: #2f3640; "
            "border-radius: 6px; padding: 10px;"
        )
        self.layout.addWidget(self.limits_label)

        # Buttons Section
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(20)

        self.feat_compress = FeatureWidget("compress_pdf", "compress_pdf_desc", "#e67e22")
        self.feat_convert = FeatureWidget("convert_images", "convert_images_desc", "#3498db")
        self.feat_rename = FeatureWidget("rename_files", "rename_files_desc", "#2ecc71")

        buttons_layout.addWidget(self.feat_compress)
        buttons_layout.addWidget(self.feat_convert)
        buttons_layout.addWidget(self.feat_rename)

        self.layout.addLayout(buttons_layout)
        self.layout.addStretch()

        # Connect signals
        self.feat_compress.clicked.connect(lambda: self.functionSelected.emit("compress"))
        self.feat_convert.clicked.connect(lambda: self.functionSelected.emit("convert"))
        self.feat_rename.clicked.connect(lambda: self.functionSelected.emit("rename"))

        self.retranslate_ui()


    def _change_language(self, lang_text):
        lang_code = "es" if lang_text == "Español" else "en"
        Translator().set_language(lang_code)
        self.retranslate_ui()
        self.languageChanged.emit()

    def retranslate_ui(self):
        self.title_label.setText(t("app_title"))
        self.subtitle_label.setText(t("welcome_subtitle"))
        self.limits_label.setText(t("general_limits"))
        self.feat_compress.retranslate_ui()
        self.feat_convert.retranslate_ui()
        self.feat_rename.retranslate_ui()

