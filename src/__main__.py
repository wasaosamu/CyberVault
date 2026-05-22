from __future__ import annotations

import sys

from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication

from .login_dialog import LoginDialog
from .main_window import MainWindow
from .style import CLASSIC_QSS
from .vault import default_vault_path


def _build_light_palette() -> QPalette:
    """Force a Win32-classic light palette regardless of macOS dark mode."""
    p = QPalette()
    window = QColor("#ECE9D8")
    base = QColor("#FFFFFF")
    text = QColor("#000000")
    highlight = QColor("#316AC5")
    button = QColor("#ECE9D8")

    p.setColor(QPalette.Window, window)
    p.setColor(QPalette.WindowText, text)
    p.setColor(QPalette.Base, base)
    p.setColor(QPalette.AlternateBase, QColor("#F5F5EC"))
    p.setColor(QPalette.Text, text)
    p.setColor(QPalette.PlaceholderText, QColor("#7A7A6E"))
    p.setColor(QPalette.Button, button)
    p.setColor(QPalette.ButtonText, text)
    p.setColor(QPalette.ToolTipBase, QColor("#FFFFE1"))
    p.setColor(QPalette.ToolTipText, text)
    p.setColor(QPalette.Highlight, highlight)
    p.setColor(QPalette.HighlightedText, QColor("#FFFFFF"))
    p.setColor(QPalette.Link, QColor("#0000EE"))

    disabled_text = QColor("#888888")
    p.setColor(QPalette.Disabled, QPalette.Text, disabled_text)
    p.setColor(QPalette.Disabled, QPalette.WindowText, disabled_text)
    p.setColor(QPalette.Disabled, QPalette.ButtonText, disabled_text)
    return p


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("CyberVault")
    app.setOrganizationName("CyberVault")
    # Fusion is the most "Windows-classic-able" base style on macOS.
    app.setStyle("Fusion")
    app.setPalette(_build_light_palette())
    app.setStyleSheet(CLASSIC_QSS)

    vault_path = default_vault_path()
    login = LoginDialog(vault_path)
    if login.exec() != login.DialogCode.Accepted or login.vault is None:
        return 0

    window = MainWindow(login.vault)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
