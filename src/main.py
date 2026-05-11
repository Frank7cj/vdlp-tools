"""
main.py - Docu-Profe App Entry Point
"""
import sys
from PyQt6.QtWidgets import QApplication
from gui.app_window import MainAppWindow

def main():
    """
    Main function to run the Docu-Profe Application.
    Initializes the QApplication and shows the main window.
    """
    app = QApplication(sys.argv)
    window = MainAppWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
