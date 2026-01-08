"""Races list view"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QTableWidget, QTableWidgetItem, QHeaderView,
    QFrame, QAbstractItemView, QLineEdit, QDialog
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QFont

from database.queries import QueryManager


# Shared styles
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


class RaceFilterDialog(QDialog):
    """Dialog for applying race filters."""

    def __init__(self, parent, winning_drivers: list, winning_constructors: list,
                 current_driver: str = None, current_constructor: str = None):
        super().__init__(parent)
        self.setWindowTitle("Filter Races")
        self.setModal(True)
        self.setFixedSize(400, 280)
        self.setStyleSheet("""
            QDialog {
                background-color: #0f1729;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)

        # Title
        title = QLabel("Filter Races")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #ffffff;")
        layout.addWidget(title)

        # Winning driver filter
        driver_layout = QHBoxLayout()
        driver_label = QLabel("Winning Driver:")
        driver_label.setStyleSheet("color: #888; font-size: 13px; min-width: 120px;")
        driver_layout.addWidget(driver_label)

        self.driver_combo = QComboBox()
        self.driver_combo.setStyleSheet(COMBO_STYLE)
        self.driver_combo.addItem("All", None)
        for driver in winning_drivers:
            self.driver_combo.addItem(driver, driver)
        if current_driver:
            index = self.driver_combo.findData(current_driver)
            if index >= 0:
                self.driver_combo.setCurrentIndex(index)
        driver_layout.addWidget(self.driver_combo, 1)
        layout.addLayout(driver_layout)

        # Winning constructor filter
        const_layout = QHBoxLayout()
        const_label = QLabel("Winning Team:")
        const_label.setStyleSheet("color: #888; font-size: 13px; min-width: 120px;")
        const_layout.addWidget(const_label)

        self.constructor_combo = QComboBox()
        self.constructor_combo.setStyleSheet(COMBO_STYLE)
        self.constructor_combo.addItem("All", None)
        for const in winning_constructors:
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
        self.driver_combo.setCurrentIndex(0)
        self.constructor_combo.setCurrentIndex(0)

    def get_filters(self) -> dict:
        return {
            'winning_driver': self.driver_combo.currentData(),
            'winning_constructor': self.constructor_combo.currentData()
        }


class RacesView(QWidget):
    """Races page with season filter and table view."""

    race_selected = pyqtSignal(int)

    def __init__(self):
        super().__init__()
        self.qm = QueryManager()
        self.current_year = 2024
        self.show_all = False

        # Search and filter state
        self._search_term = None
        self._filter_winning_driver = None
        self._filter_winning_constructor = None

        # Search debounce timer
        self._search_timer = QTimer()
        self._search_timer.setSingleShot(True)
        self._search_timer.timeout.connect(self._perform_search)

        self._setup_ui()
        self._load_seasons()
        self._load_races()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        # Header title
        header = QLabel("Races")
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
        self.all_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.all_btn.clicked.connect(self._on_all_clicked)
        controls.addWidget(self.all_btn)

        # Search bar (only visible in All mode)
        self.search_input = QLineEdit()
        self.search_input.setStyleSheet(SEARCH_STYLE)
        self.search_input.setPlaceholderText("Search by Grand Prix name...")
        self.search_input.setFixedWidth(250)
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

        # Table section
        table_section = QFrame()
        table_section.setStyleSheet("""
            QFrame {
                background-color: #1a1a2e;
                border-radius: 12px;
            }
        """)
        table_layout = QVBoxLayout(table_section)
        table_layout.setContentsMargins(0, 0, 0, 0)

        # Table view
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["Grand Prix", "Date", "Winner", "Team", "Laps", "Time"])

        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #1a1a2e;
                color: #ffffff;
                border: none;
                gridline-color: #2a2a4a;
                border-radius: 12px;
            }
            QTableWidget::item {
                padding: 12px;
                border-bottom: 1px solid #2a2a4a;
            }
            QTableWidget::item:selected {
                background-color: #e10600;
            }
            QTableWidget::item:hover {
                background-color: #252542;
            }
            QHeaderView::section {
                background-color: #252542;
                color: #888;
                border: none;
                padding: 14px;
                font-weight: bold;
                font-size: 12px;
            }
            QScrollBar:vertical {
                background-color: #1a1a2e;
                width: 10px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background-color: #2a2a4a;
                border-radius: 5px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #3a3a5a;
            }
        """)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)

        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        self.table.doubleClicked.connect(self._on_table_double_click)

        table_layout.addWidget(self.table)
        layout.addWidget(table_section, 1)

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

    def _load_races(self):
        """Load races based on current selection."""
        if self.show_all:
            # Check if any filters or search are active
            if self._search_term or self._filter_winning_driver or self._filter_winning_constructor:
                races = self.qm.filter_races(
                    search_term=self._search_term,
                    winning_driver=self._filter_winning_driver,
                    winning_constructor=self._filter_winning_constructor,
                    limit=1000
                )
            else:
                races = self.qm.get_races_with_winners(limit=1000)
        else:
            races = self.qm.get_races_with_winners(year=self.current_year, limit=100)
        self._display_table(races)

    def _display_table(self, races: list):
        """Display races in a table."""
        self.table.setRowCount(len(races))
        for i, race in enumerate(races):
            # Grand Prix (store race_id in UserRole)
            gp_item = QTableWidgetItem(race.get('name', '-'))
            gp_item.setData(Qt.ItemDataRole.UserRole, race.get('race_id'))
            self.table.setItem(i, 0, gp_item)

            # Date
            date_item = QTableWidgetItem(str(race.get('date', '-')))
            date_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 1, date_item)

            # Winner
            winner_item = QTableWidgetItem(race.get('winner', '-'))
            if race.get('winner') and race.get('winner') != '-':
                winner_item.setForeground(Qt.GlobalColor.green)
            self.table.setItem(i, 2, winner_item)

            # Team
            team_item = QTableWidgetItem(race.get('team', '-'))
            team_item.setForeground(Qt.GlobalColor.cyan)
            self.table.setItem(i, 3, team_item)

            # Laps
            laps_item = QTableWidgetItem(str(race.get('laps', '-')))
            laps_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 4, laps_item)

            # Time
            time_item = QTableWidgetItem(str(race.get('time', '-')))
            time_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 5, time_item)

    def _on_table_double_click(self, index):
        """Handle table double click."""
        row = index.row()
        item = self.table.item(row, 0)
        if item:
            race_id = item.data(Qt.ItemDataRole.UserRole)
            if race_id:
                self.race_selected.emit(race_id)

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
            self._filter_winning_driver = None
            self._filter_winning_constructor = None
            self.search_input.clear()
            self._update_button_styles()
            self._load_races()

    def _on_all_clicked(self):
        """Handle All button click."""
        self.show_all = True
        # Show search and filter controls
        self.search_input.setVisible(True)
        self.filter_btn.setVisible(True)
        self._update_button_styles()
        self._load_races()

    def _on_search_changed(self, text: str):
        """Handle search input change with debouncing."""
        self._search_timer.stop()
        self._search_timer.start(300)

    def _perform_search(self):
        """Execute the search after debounce."""
        self._search_term = self.search_input.text().strip() or None
        self._load_races()

    def _on_filter_clicked(self):
        """Open the filter dialog."""
        winning_drivers = self.qm.get_race_winning_drivers()
        winning_constructors = self.qm.get_race_winning_constructors()

        dialog = RaceFilterDialog(
            self,
            winning_drivers,
            winning_constructors,
            self._filter_winning_driver,
            self._filter_winning_constructor
        )

        if dialog.exec():
            filters = dialog.get_filters()
            self._filter_winning_driver = filters['winning_driver']
            self._filter_winning_constructor = filters['winning_constructor']
            self._update_active_filters_label()
            self._load_races()

        # Update button checked state
        self.filter_btn.setChecked(
            self._filter_winning_driver is not None or self._filter_winning_constructor is not None
        )

    def _update_active_filters_label(self):
        """Update the label showing active filters."""
        filters = []
        if self._filter_winning_driver:
            filters.append(f"Winner: {self._filter_winning_driver}")
        if self._filter_winning_constructor:
            filters.append(f"Team: {self._filter_winning_constructor}")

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
                    border: none;
                    border-radius: 6px;
                    padding: 8px 15px;
                    font-size: 13px;
                    font-weight: bold;
                }
            """)
        else:
            self.all_btn.setStyleSheet("""
                QPushButton {
                    background-color: #252542;
                    color: #888;
                    border: 1px solid #2a2a4a;
                    border-radius: 6px;
                    padding: 8px 15px;
                    font-size: 13px;
                }
                QPushButton:hover {
                    background-color: #2a2a4a;
                    color: white;
                    border-color: #e10600;
                }
            """)
