"""Classic Win32 / ID Manager-like QSS stylesheet."""

CLASSIC_QSS = """
* {
    font-family: "MS UI Gothic", "MS PGothic", "Osaka",
                 "Hiragino Kaku Gothic ProN", "Hiragino Sans",
                 "Yu Gothic UI", "Meiryo UI", sans-serif;
    font-size: 11px;
    color: #000000;
}

QMainWindow, QDialog, QWidget#central {
    background-color: #ECE9D8;
    color: #000000;
}

/* Menu bar */
QMenuBar {
    background-color: #ECE9D8;
    border-bottom: 1px solid #ACA899;
    padding: 1px;
}
QMenuBar::item {
    background: transparent;
    padding: 3px 8px;
}
QMenuBar::item:selected {
    background-color: #316AC5;
    color: white;
}
QMenu {
    background-color: #FFFFFF;
    border: 1px solid #ACA899;
    padding: 2px;
}
QMenu::item {
    padding: 4px 24px 4px 22px;
}
QMenu::item:selected {
    background-color: #316AC5;
    color: white;
}
QMenu::separator {
    height: 1px;
    background: #D4D0C8;
    margin: 3px 4px;
}

/* Toolbar */
QToolBar {
    background-color: #ECE9D8;
    border: none;
    border-bottom: 1px solid #ACA899;
    spacing: 1px;
    padding: 2px;
}
QToolBar::separator {
    background: #ACA899;
    width: 1px;
    margin: 2px 4px;
}
QToolButton {
    background-color: transparent;
    border: 1px solid transparent;
    border-radius: 0px;
    padding: 4px 6px;
    color: #000000;
}
QToolButton:hover {
    background-color: #FFFAD9;
    border: 1px solid #B5A580;
}
QToolButton:pressed {
    background-color: #FFE395;
    border: 1px solid #8B7B40;
}
QToolButton:disabled {
    color: #888888;
}

/* Status bar */
QStatusBar {
    background-color: #ECE9D8;
    border-top: 1px solid #ACA899;
}
QStatusBar QLabel {
    background: transparent;
}

/* Inputs */
QLineEdit, QPlainTextEdit, QTextEdit {
    background-color: #FFFFFF;
    color: #000000;
    border: 1px solid #7F9DB9;
    selection-background-color: #316AC5;
    selection-color: #FFFFFF;
    padding: 2px 3px;
}
QLineEdit:disabled, QPlainTextEdit:disabled, QTextEdit:disabled {
    background-color: #F4F2E8;
    color: #888888;
}
QLineEdit:focus, QPlainTextEdit:focus, QTextEdit:focus {
    border: 1px solid #3C7FB1;
}

/* Tree */
QTreeWidget {
    background-color: #FFFFFF;
    color: #000000;
    border: 1px solid #7F9DB9;
    show-decoration-selected: 1;
    outline: 0;
    alternate-background-color: #F5F5EC;
}
QTreeWidget::item {
    padding: 2px;
    height: 18px;
    color: #000000;
}
QTreeWidget::item:hover {
    background-color: #E8F0FE;
}
QTreeWidget::item:selected, QTreeWidget::item:selected:active {
    background-color: #316AC5;
    color: white;
}

/* Headers */
QHeaderView::section {
    background-color: #ECE9D8;
    padding: 3px 6px;
    border: 1px solid #ACA899;
    border-left: none;
    border-top: none;
}

/* Buttons */
QPushButton {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                       stop:0 #FDFDFD, stop:0.5 #ECECEC, stop:1 #D6D6D6);
    border: 1px solid #707070;
    border-radius: 2px;
    padding: 3px 12px;
    min-width: 56px;
    color: #000000;
}
QPushButton:hover {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                       stop:0 #FFFFFF, stop:0.5 #F4F4F4, stop:1 #E0E0E0);
    border: 1px solid #3C7FB1;
}
QPushButton:pressed {
    background-color: #C8C8C8;
    border: 1px solid #404040;
}
QPushButton:checked {
    background-color: #BFBFBF;
    border: 1px solid #404040;
}
QPushButton:disabled {
    color: #888888;
    background-color: #E8E5D8;
}
QPushButton:default {
    border: 1px solid #003C74;
}

/* Group boxes — ID Manager 風の枠 */
QGroupBox {
    border: 1px solid #ACA899;
    border-radius: 0px;
    margin-top: 10px;
    padding: 8px 8px 8px 8px;
    background-color: #ECE9D8;
    font-weight: normal;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 8px;
    padding: 0 4px;
    background-color: #ECE9D8;
    color: #1A3C66;
}

/* Splitter */
QSplitter::handle {
    background-color: #ECE9D8;
    width: 3px;
}
QSplitter::handle:hover {
    background-color: #ACA899;
}

/* Labels */
QLabel {
    background: transparent;
    color: #000000;
}
"""
