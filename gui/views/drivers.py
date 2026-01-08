"""Drivers list view"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QScrollArea, QGridLayout, QTableWidget,
    QTableWidgetItem, QFrame, QStackedWidget, QHeaderView,
    QLineEdit, QDialog
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QFont, QPixmap

from database.queries import QueryManager


# Shared styles
FILTER_BTN_STYLE = """
    QPushButton {
        background-color: #252542;
        color: #ffffff;
        border: 1px solid #2a2a4a;
        border-radius: 6px;
        padding: 8px 16px;
        font-size: 13px;
    }
    QPushButton:hover {
        border-color: #e10600;
        background-color: #2a2a4a;
    }
    QPushButton:checked {
        background-color: #e10600;
        border-color: #e10600;
    }
"""

COMBO_STYLE = """
    QComboBox {
        background-color: #252542;
        color: #ffffff;
        border: 1px solid #2a2a4a;
        border-radius: 6px;
        padding: 8px 12px;
        min-width: 120px;
        font-size: 13px;
    }
    QComboBox:hover {
        border-color: #e10600;
    }
    QComboBox::drop-down {
        border: none;
        width: 20px;
    }
    QComboBox::down-arrow {
        image: none;
        border-left: 5px solid transparent;
        border-right: 5px solid transparent;
        border-top: 5px solid #888;
        margin-right: 8px;
    }
    QComboBox QAbstractItemView {
        background-color: #1a1a2e;
        color: #ffffff;
        selection-background-color: #e10600;
        border: 1px solid #2a2a4a;
    }
"""

SEARCH_STYLE = """
    QLineEdit {
        background-color: #252542;
        color: #ffffff;
        border: 1px solid #2a2a4a;
        border-radius: 6px;
        padding: 8px 12px;
        font-size: 13px;
    }
    QLineEdit:focus {
        border-color: #e10600;
    }
    QLineEdit::placeholder {
        color: #666;
    }
"""


class DriverFilterDialog(QDialog):
    """Filter dialog for drivers"""

    def __init__(self, parent, nationalities: list, constructors: list,
                 current_nationality: str = None, current_constructor: str = None):
        super().__init__(parent)
        self.setWindowTitle("Filter Drivers")
        self.setModal(True)
        self.setFixedSize(400, 250)
        self.setStyleSheet("""
            QDialog {
                background-color: #0f1729;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)

        # Title
        title = QLabel("Filter Drivers")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #ffffff;")
        layout.addWidget(title)

        # Nationality filter
        nat_layout = QHBoxLayout()
        nat_label = QLabel("Nationality:")
        nat_label.setStyleSheet("color: #888; font-size: 13px; min-width: 100px;")
        nat_layout.addWidget(nat_label)

        self.nationality_combo = QComboBox()
        self.nationality_combo.setStyleSheet(COMBO_STYLE)
        self.nationality_combo.addItem("All", None)
        for nat in nationalities:
            self.nationality_combo.addItem(nat, nat)
        if current_nationality:
            index = self.nationality_combo.findData(current_nationality)
            if index >= 0:
                self.nationality_combo.setCurrentIndex(index)
        nat_layout.addWidget(self.nationality_combo, 1)
        layout.addLayout(nat_layout)

        # Constructor filter
        const_layout = QHBoxLayout()
        const_label = QLabel("Constructor:")
        const_label.setStyleSheet("color: #888; font-size: 13px; min-width: 100px;")
        const_layout.addWidget(const_label)

        self.constructor_combo = QComboBox()
        self.constructor_combo.setStyleSheet(COMBO_STYLE)
        self.constructor_combo.addItem("All", None)
        for const in constructors:
            self.constructor_combo.addItem(const, const)
        if current_constructor:
            index = self.constructor_combo.findData(current_constructor)
            if index >= 0:
                self.constructor_combo.setCurrentIndex(index)
        const_layout.addWidget(self.constructor_combo, 1)
        layout.addLayout(const_layout)

        layout.addStretch()

        # Buttons
        btn_layout = QHBoxLayout()

        clear_btn = QPushButton("Clear Filters")
        clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #2a2a4a;
                color: #ffffff;
                border: none;
                border-radius: 6px;
                padding: 10px 20px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #3a3a5a;
            }
        """)
        clear_btn.clicked.connect(self._clear_filters)
        btn_layout.addWidget(clear_btn)

        btn_layout.addStretch()

        apply_btn = QPushButton("Apply Filters")
        apply_btn.setStyleSheet("""
            QPushButton {
                background-color: #e10600;
                color: #ffffff;
                border: none;
                border-radius: 6px;
                padding: 10px 20px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #ff1a1a;
            }
        """)
        apply_btn.clicked.connect(self.accept)
        btn_layout.addWidget(apply_btn)

        layout.addLayout(btn_layout)

    def _clear_filters(self):
        self.nationality_combo.setCurrentIndex(0)
        self.constructor_combo.setCurrentIndex(0)

    def get_filters(self) -> dict:
        return {
            'nationality': self.nationality_combo.currentData(),
            'constructor': self.constructor_combo.currentData()
        }


class DriverCard(QFrame):
    """Individual driver card widget."""

    clicked = pyqtSignal(int)

    def __init__(self, driver: dict):
        super().__init__()
        self.driver = driver
        self.setObjectName("driverCard")
        self.setMinimumHeight(340)
        self.setMaximumHeight(340)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(5)

        # Driver name
        name = QLabel(f"{self.driver['forename']} {self.driver['surname']}")
        name.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        name.setStyleSheet("color: #ffffff;")
        layout.addWidget(name)
        
        # driver photo on the left
        photo_data = self.driver.get('photo')
        if photo_data:
            if isinstance(photo_data, memoryview):
                photo_data = bytes(photo_data)
            photo_label = QLabel()
            pixmap = QPixmap()
            if pixmap.loadFromData(photo_data):
                scaled_pixmap = pixmap.scaled(
                    220, 220,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                photo_label.setPixmap(scaled_pixmap)
                photo_label.setFixedSize(220, 220)
                photo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                layout.addWidget(photo_label)

        # Driver code and number
        code = self.driver.get('code') or '-'
        number = self.driver.get('number') or '-'
        info = QLabel(f"{code}  •  #{number}")
        info.setStyleSheet("color: #e10600; font-size: 13px;")
        layout.addWidget(info)

        # Constructor (team)
        if self.driver.get('constructor'):
            team = QLabel(self.driver['constructor'])
            team.setStyleSheet("color: #888; font-size: 11px;")
            layout.addWidget(team)

        # Nationality
        nationality = QLabel(self.driver.get('nationality') or '-')
        nationality.setStyleSheet("color: #666; font-size: 11px;")
        layout.addWidget(nationality)

        layout.addStretch()

        self.setStyleSheet("""
            #driverCard {
                background-color: #1a1a2e;
                border: 1px solid #2a2a4a;
                border-radius: 8px;
            }
            #driverCard:hover {
                border-color: #e10600;
                background-color: #1f1f3a;
            }
        """)

    def mousePressEvent(self, event):
        """Handle click to emit signal."""
        if event.button() == Qt.MouseButton.LeftButton:
            driver_id = self.driver.get('driver_id')
            if driver_id:
                self.clicked.emit(driver_id)
        super().mousePressEvent(event)


class DriversView(QWidget):
    """Drivers page with season filter and card/table views."""

    driver_selected = pyqtSignal(int)

    def __init__(self):
        super().__init__()
        self.qm = QueryManager()
        self.current_year = 2025
        self.show_all = False

        # Filter and search state
        self._search_term = None
        self._filter_nationality = None
        self._filter_constructor = None

        # Search debounce timer
        self._search_timer = QTimer()
        self._search_timer.setSingleShot(True)
        self._search_timer.timeout.connect(self._perform_search)

        self._setup_ui()
        self._load_seasons()
        self._load_drivers()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        # Header
        header = QLabel("Drivers")
        header.setFont(QFont("Arial", 24, QFont.Weight.Bold))
        header.setStyleSheet("color: #ffffff;")
        layout.addWidget(header)

        # Controls row
        controls = QHBoxLayout()
        controls.setSpacing(10)

        # Season selector
        self.season_combo = QComboBox()
        self.season_combo.setFixedWidth(120)
        self.season_combo.setStyleSheet(COMBO_STYLE)
        self.season_combo.currentTextChanged.connect(self._on_season_changed)
        controls.addWidget(self.season_combo)

        # All button
        self.all_btn = QPushButton("All")
        self.all_btn.setObjectName("filterBtn")
        self.all_btn.setFixedWidth(80)
        self.all_btn.clicked.connect(self._on_all_clicked)
        controls.addWidget(self.all_btn)

        # Search bar (only visible in All mode)
        self.search_input = QLineEdit()
        self.search_input.setStyleSheet(SEARCH_STYLE)
        self.search_input.setPlaceholderText("Search by driver name or team...")
        self.search_input.setFixedWidth(280)
        self.search_input.textChanged.connect(self._on_search_changed)
        self.search_input.setVisible(False)
        controls.addWidget(self.search_input)

        # Filter button (only visible in All mode)
        self.filter_btn = QPushButton("Filters")
        self.filter_btn.setStyleSheet(FILTER_BTN_STYLE)
        self.filter_btn.setCheckable(True)
        self.filter_btn.clicked.connect(self._on_filter_clicked)
        self.filter_btn.setVisible(False)
        controls.addWidget(self.filter_btn)

        # Active filters label
        self.active_filters_label = QLabel()
        self.active_filters_label.setStyleSheet("color: #e10600; font-size: 12px;")
        self.active_filters_label.setVisible(False)
        controls.addWidget(self.active_filters_label)

        controls.addStretch()
        layout.addLayout(controls)

        # Stacked widget for card/table views
        self.stack = QStackedWidget()
        layout.addWidget(self.stack, 1)

        # Card view (scroll area with grid)
        self.card_scroll = QScrollArea()
        self.card_scroll.setWidgetResizable(True)
        self.card_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.card_scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        self.card_container = QWidget()
        self.card_layout = QGridLayout(self.card_container)
        self.card_layout.setSpacing(15)
        self.card_layout.setContentsMargins(0, 0, 0, 0)
        # Set equal column stretch for 6 columns
        for i in range(6):
            self.card_layout.setColumnStretch(i, 1)
        self.card_scroll.setWidget(self.card_container)
        self.stack.addWidget(self.card_scroll)

        # Table view
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Name", "Code", "Number", "Nationality", "DOB"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.doubleClicked.connect(self._on_table_double_click)
        self.stack.addWidget(self.table)

        self._update_button_styles()

    def _load_seasons(self):
        """Load available seasons into combo box."""
        years = self.qm.get_years()
        self.season_combo.blockSignals(True)
        self.season_combo.clear()
        for year in years:
            self.season_combo.addItem(str(year))
        index = self.season_combo.findText("2024")
        if index >= 0:
            self.season_combo.setCurrentIndex(index)
        self.season_combo.blockSignals(False)

    def _load_drivers(self):
        """Load drivers based on current selection."""
        if self.show_all:
            # Check if any filters or search are active
            if self._search_term or self._filter_nationality or self._filter_constructor:
                drivers = self.qm.filter_drivers(
                    search_term=self._search_term,
                    nationality=self._filter_nationality,
                    constructor_name=self._filter_constructor,
                    sort_by_age=True  # Always sort by age in All mode
                )
            else:
                # Default: sorted by age (youngest to oldest)
                drivers = self.qm.get_all_drivers_sorted_by_age(limit=1000)
            self._display_table(drivers)
            self.stack.setCurrentWidget(self.table)
        else:
            drivers = self.qm.get_drivers_by_season(self.current_year)
            self._display_cards(drivers)
            self.stack.setCurrentWidget(self.card_scroll)

    def _display_cards(self, drivers: list):
        """Display drivers as cards in a grid."""
        while self.card_layout.count():
            item = self.card_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        cols = 6
        for i, driver in enumerate(drivers):
            card = DriverCard(driver)
            card.clicked.connect(self._on_card_clicked)
            row = i // cols
            col = i % cols
            self.card_layout.addWidget(card, row, col)

    def _display_table(self, drivers: list):
        """Display drivers in a table."""
        self.table.setRowCount(len(drivers))
        for i, driver in enumerate(drivers):
            name_item = QTableWidgetItem(f"{driver['forename']} {driver['surname']}")
            name_item.setData(Qt.ItemDataRole.UserRole, driver.get('driver_id'))
            self.table.setItem(i, 0, name_item)
            self.table.setItem(i, 1, QTableWidgetItem(driver.get('code') or '-'))
            self.table.setItem(i, 2, QTableWidgetItem(
                str(driver.get('number')) if driver.get('number') else '-'
            ))
            self.table.setItem(i, 3, QTableWidgetItem(driver.get('nationality') or '-'))
            self.table.setItem(i, 4, QTableWidgetItem(
                str(driver.get('dob')) if driver.get('dob') else '-'
            ))

    def _on_card_clicked(self, driver_id: int):
        """Handle card click."""
        self.driver_selected.emit(driver_id)

    def _on_table_double_click(self, index):
        """Handle table double click."""
        row = index.row()
        item = self.table.item(row, 0)
        if item:
            driver_id = item.data(Qt.ItemDataRole.UserRole)
            if driver_id:
                self.driver_selected.emit(driver_id)

    def _on_season_changed(self, text: str):
        """Handle season selection change."""
        if text:
            self.show_all = False
            self.current_year = int(text)
            # Hide search and filter controls in season mode
            self.search_input.setVisible(False)
            self.filter_btn.setVisible(False)
            self.filter_btn.setChecked(False)
            self.active_filters_label.setVisible(False)
            # Clear filters
            self._search_term = None
            self._filter_nationality = None
            self._filter_constructor = None
            self.search_input.clear()
            self._update_button_styles()
            self._load_drivers()

    def _on_all_clicked(self):
        """Handle All button click."""
        self.show_all = True
        # Show search and filter controls
        self.search_input.setVisible(True)
        self.filter_btn.setVisible(True)
        self._update_button_styles()
        self._load_drivers()

    def _on_search_changed(self, text: str):
        """Handle search input change with debouncing."""
        # Restart the timer on each keystroke
        self._search_timer.stop()
        self._search_timer.start(300)  # 300ms debounce

    def _perform_search(self):
        """Execute the search after debounce."""
        self._search_term = self.search_input.text().strip() or None
        self._load_drivers()

    def _on_filter_clicked(self):
        """Open the filter dialog."""
        nationalities = self.qm.get_nationalities()
        constructors = self.qm.get_constructor_names()

        dialog = DriverFilterDialog(
            self,
            nationalities,
            constructors,
            self._filter_nationality,
            self._filter_constructor
        )

        if dialog.exec():
            filters = dialog.get_filters()
            self._filter_nationality = filters['nationality']
            self._filter_constructor = filters['constructor']
            self._update_active_filters_label()
            self._load_drivers()

        # Update button checked state
        self.filter_btn.setChecked(
            self._filter_nationality is not None or self._filter_constructor is not None
        )

    def _update_active_filters_label(self):
        """Update the label showing active filters."""
        filters = []
        if self._filter_nationality:
            filters.append(f"Nationality: {self._filter_nationality}")
        if self._filter_constructor:
            filters.append(f"Team: {self._filter_constructor}")

        if filters:
            self.active_filters_label.setText(" | ".join(filters))
            self.active_filters_label.setVisible(True)
        else:
            self.active_filters_label.setVisible(False)

    def _update_button_styles(self):
        """Update button active states."""
        if self.show_all:
            self.all_btn.setStyleSheet("""
                QPushButton {
                    background-color: #e10600;
                    color: white;
                }
            """)
            self.season_combo.setStyleSheet("""
                QComboBox {
                    background-color: #1a1a2e;
                    color: #888;
                }
            """)
        else:
            self.all_btn.setStyleSheet("""
                QPushButton {
                    background-color: #1a1a2e;
                    color: #888;
                    border: 1px solid #2a2a4a;
                }
                QPushButton:hover {
                    background-color: #2a2a4a;
                    color: white;
                }
            """)
            self.season_combo.setStyleSheet("")
