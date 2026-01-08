"""CSS du theme dark"""

MAIN_STYLESHEET = """
    QMainWindow {
        background-color: #0f1729;
    }

    #navbar {
        background-color: #1a1a2e;
        border-bottom: 1px solid #2a2a4a;
    }

    #logo {
        color: #e10600;
    }

    #navButton {
        background-color: transparent;
        color: #888;
        border: none;
        padding: 20px 20px;
        font-size: 14px;
        font-weight: 500;
    }

    #navButton:hover {
        color: #ffffff;
    }

    #navButton[active="true"] {
        color: #e10600;
        border-bottom: 2px solid #e10600;
    }

    #logoutButton {
        background-color: #e10600;
        color: white;
        border: none;
        padding: 10px 20px;
        border-radius: 6px;
        font-size: 13px;
        font-weight: 500;
    }

    #logoutButton:hover {
        background-color: #ff1a1a;
    }

    #content {
        background-color: #0f1729;
    }

    QLabel {
        color: #ffffff;
    }

    QTableWidget {
        background-color: #1a1a2e;
        color: #ffffff;
        border: none;
        gridline-color: #2a2a4a;
    }

    QTableWidget::item {
        padding: 10px;
        border-bottom: 1px solid #2a2a4a;
    }

    QTableWidget::item:selected {
        background-color: #e10600;
    }

    QHeaderView::section {
        background-color: #1a1a2e;
        color: #888;
        border: none;
        border-bottom: 1px solid #2a2a4a;
        padding: 10px;
        font-weight: bold;
    }

    QScrollBar:vertical {
        background-color: #1a1a2e;
        width: 10px;
        border: none;
    }

    QScrollBar::handle:vertical {
        background-color: #2a2a4a;
        border-radius: 5px;
        min-height: 20px;
    }

    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
        height: 0;
    }

    QPushButton {
        background-color: #e10600;
        color: white;
        border: none;
        padding: 12px 24px;
        border-radius: 8px;
        font-size: 14px;
    }

    QPushButton:hover {
        background-color: #ff1a1a;
    }

    QLineEdit, QComboBox {
        background-color: #1a1a2e;
        color: white;
        border: 1px solid #2a2a4a;
        padding: 10px;
        border-radius: 8px;
    }

    QLineEdit:focus, QComboBox:focus {
        border-color: #e10600;
    }

    QComboBox::drop-down {
        border: none;
        padding-right: 10px;
    }

    QComboBox::down-arrow {
        image: none;
        border-left: 5px solid transparent;
        border-right: 5px solid transparent;
        border-top: 5px solid #888;
    }
"""
