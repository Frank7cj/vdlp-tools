"""
app_window.py - GUI Logic for the main window of the Docu-Profe App
"""
from PyQt6.QtWidgets import QMainWindow, QStackedWidget, QStatusBar
from PyQt6.QtGui import QIcon
from .selection_page import SelectionPage
from .processing_page import ProcessingPage
from logic.translator import t

class MainAppWindow(QMainWindow):
    """
    Main Application Window for Docu-Profe (vdlp-tools).
    Uses a stacked widget to switch between the landing page and function pages.
    """
    def __init__(self):
        super().__init__()
        self.setWindowTitle("vdlp-tools")
        self.resize(1000, 700)
        self.setWindowIcon(QIcon("assets/logo.ico"))

        # Global Dark Theme
        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #1e272e;
                color: #ecf0f1;
            }
            QStatusBar {
                background-color: #2f3640;
                color: #ecf0f1;
            }
            QComboBox {
                background-color: #2f3640;
                color: #ecf0f1;
                border: 1px solid #7f8c8d;
                border-radius: 5px;
                padding: 5px;
            }
            QComboBox QAbstractItemView {
                background-color: #2f3640;
                color: #ecf0f1;
                selection-background-color: #3498db;
            }
        """)

        # Main Stacked Widget
        self.stack = QStackedWidget()

        self.setCentralWidget(self.stack)

        # Pages
        self.selection_page = SelectionPage()
        self.processing_page = ProcessingPage()

        self.stack.addWidget(self.selection_page)
        self.stack.addWidget(self.processing_page)

        # Status Bar
        self.setStatusBar(QStatusBar())
        
        # Connections
        self.selection_page.functionSelected.connect(self.show_processing_page)
        self.selection_page.languageChanged.connect(self.retranslate_ui)
        self.processing_page.backRequested.connect(self.show_selection_page)

        self.retranslate_ui()

    def show_processing_page(self, mode):
        self.processing_page.set_mode(mode)
        self.stack.setCurrentWidget(self.processing_page)
        self.statusBar().showMessage(f"{t('mode_prefix')}{t(mode)}")

    def show_selection_page(self):
        self.stack.setCurrentWidget(self.selection_page)
        self.statusBar().showMessage(t("welcome_subtitle"))

    def retranslate_ui(self):
        self.setWindowTitle(t("app_title"))
        if self.stack.currentWidget() == self.selection_page:
            self.statusBar().showMessage(t("welcome_subtitle"))
        else:
            self.statusBar().showMessage(f"{t('mode_prefix')}{t(self.processing_page.current_mode)}")
        self.processing_page.retranslate_ui()

