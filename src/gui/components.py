"""
components.py - Custom UI components for the Docu-Profe App
"""
from PyQt6.QtWidgets import QPushButton, QLabel, QDialog, QVBoxLayout, QHBoxLayout

class CustomButton(QPushButton):
    """
    A custom styled button for a consistent premium look.
    """
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border-radius: 5px;
                padding: 10px 20px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #1c5980;
            }
        """)

class StatusLabel(QLabel):
    """
    A custom label for showing status messages.
    """
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.setStyleSheet("color: #7f8c8d; font-style: italic; margin-top: 5px;")
