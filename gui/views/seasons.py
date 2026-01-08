"""Seasons view"""

from datetime import date
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QTableWidget, QTableWidgetItem, QHeaderView,
    QFrame, QTabWidget, QScrollArea
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor

from database.queries import QueryManager


# Shared styles
HEADER_CARD_STYLE = """
    QFrame#headerCard {
        background-color: #1a1a2e;
        border: 1px solid #2a2a4a;
        border-radius: 12px;
    }
"""

COMBO_STYLE = """
    QComboBox {
        background-color: #252542;
        color: #ffffff;
        border: 1px solid #2a2a4a;
        border-radius: 6px;
        padding: 8px 12px;
        min-width: 100px;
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

TABLE_STYLE = """
    QTableWidget {
        background-color: #1a1a2e;
        border: 1px solid #2a2a4a;
        border-radius: 8px;
        gridline-color: #2a2a4a;
        color: #ffffff;
        font-size: 13px;
    }
    QTableWidget::item {
        padding: 10px;
        border-bottom: 1px solid #2a2a4a;
    }
    QTableWidget::item:selected {
        background-color: #2a2a4a;
    }
    QTableWidget::item:hover {
        background-color: #252542;
    }
    QHeaderView::section {
        background-color: #0f1729;
        color: #888;
        padding: 12px;
        border: none;
        border-bottom: 2px solid #e10600;
        font-weight: bold;
        font-size: 12px;
    }
    QScrollBar:vertical {
        background-color: #1a1a2e;
        width: 8px;
        border-radius: 4px;
    }
    QScrollBar::handle:vertical {
        background-color: #2a2a4a;
        border-radius: 4px;
        min-height: 20px;
    }
    QScrollBar::handle:vertical:hover {
        background-color: #e10600;
    }
"""


class InfoCard(QFrame):
    """A card displaying information with a title."""

    def __init__(self, title: str, value: str, subtitle: str = None):
        super().__init__()
        self.setObjectName("infoCard")
        self._setup_ui(title, value, subtitle)

    def _setup_ui(self, title: str, value: str, subtitle: str):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(8)

        # Title
        title_label = QLabel(title)
        title_label.setStyleSheet("color: #888; font-size: 12px;")
        layout.addWidget(title_label)

        # Value
        value_label = QLabel(value)
        value_label.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        value_label.setStyleSheet("color: #ffffff;")
        layout.addWidget(value_label)

        # Subtitle
        if subtitle:
            subtitle_label = QLabel(subtitle)
            subtitle_label.setStyleSheet("color: #e10600; font-size: 12px;")
            layout.addWidget(subtitle_label)

        self.setStyleSheet("""
            #infoCard {
                background-color: #252542;
                border: 1px solid #2a2a4a;
                border-radius: 10px;
                min-width: 180px;
            }
        """)


class NextRaceCard(QFrame):
    """A card highlighting the next upcoming race."""

    def __init__(self, race: dict):
        super().__init__()
        self.race = race
        self.setObjectName("nextRaceCard")
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(10)

        # Header
        header = QLabel("NEXT RACE")
        header.setStyleSheet("color: #e10600; font-size: 11px; font-weight: bold;")
        layout.addWidget(header)

        # Race name
        name = QLabel(self.race.get('name', 'Unknown'))
        name.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        name.setStyleSheet("color: #ffffff;")
        layout.addWidget(name)

        # Round
        round_label = QLabel(f"Round {self.race.get('round', '-')}")
        round_label.setStyleSheet("color: #888; font-size: 13px;")
        layout.addWidget(round_label)

        # Circuit
        circuit = QLabel(self.race.get('circuit_name', '-'))
        circuit.setStyleSheet("color: #888; font-size: 13px;")
        layout.addWidget(circuit)

        # Location
        location = f"{self.race.get('location', '')}, {self.race.get('country', '')}"
        location_label = QLabel(location)
        location_label.setStyleSheet("color: #666; font-size: 12px;")
        layout.addWidget(location_label)

        # Date
        race_date = self.race.get('date')
        if race_date:
            date_label = QLabel(str(race_date))
            date_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
            date_label.setStyleSheet("color: #e10600; margin-top: 10px;")
            layout.addWidget(date_label)

        self.setStyleSheet("""
            #nextRaceCard {
                background-color: #1a1a2e;
                border: 2px solid #e10600;
                border-radius: 10px;
            }
        """)


class SeasonsView(QWidget):
    """Seasons page with overview, driver standings, and constructor standings."""

    def __init__(self):
        super().__init__()
        self.qm = QueryManager()
        self.current_year = 2024
        self._setup_ui()
        self._load_seasons()
        self._load_data()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        # Header title
        header = QLabel("Seasons")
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

        controls.addStretch()
        layout.addLayout(controls)

        # Tabs
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #2a2a4a;
                border-radius: 8px;
                background-color: #0f1729;
            }
            QTabBar::tab {
                background-color: #1a1a2e;
                color: #888;
                padding: 12px 30px;
                border: 1px solid #2a2a4a;
                border-bottom: none;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                margin-right: 2px;
                font-size: 13px;
            }
            QTabBar::tab:selected {
                background-color: #252542;
                color: #ffffff;
                border-bottom: 2px solid #e10600;
            }
            QTabBar::tab:hover:!selected {
                background-color: #252540;
            }
        """)
        layout.addWidget(self.tabs)

        # Overview tab
        self._setup_overview_tab()

        # Driver standings tab
        self._setup_driver_standings_tab()

        # Constructor standings tab
        self._setup_constructor_standings_tab()

    def _setup_overview_tab(self):
        """Setup the overview tab."""
        overview_scroll = QScrollArea()
        overview_scroll.setWidgetResizable(True)
        overview_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        overview_scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        overview_widget = QWidget()
        self.overview_layout = QVBoxLayout(overview_widget)
        self.overview_layout.setContentsMargins(20, 20, 20, 20)
        self.overview_layout.setSpacing(20)

        # Info cards row
        self.info_cards_layout = QHBoxLayout()
        self.info_cards_layout.setSpacing(15)
        self.overview_layout.addLayout(self.info_cards_layout)

        # Next race card placeholder
        self.next_race_widget = QWidget()
        self.next_race_layout = QVBoxLayout(self.next_race_widget)
        self.next_race_layout.setContentsMargins(0, 0, 0, 0)
        self.overview_layout.addWidget(self.next_race_widget)

        # Schedule table
        schedule_label = QLabel("Season Schedule")
        schedule_label.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        schedule_label.setStyleSheet("color: #ffffff;")
        self.overview_layout.addWidget(schedule_label)

        self.schedule_table = QTableWidget()
        self.schedule_table.setColumnCount(5)
        self.schedule_table.setHorizontalHeaderLabels(["Round", "Grand Prix", "Circuit", "Location", "Date"])
        self.schedule_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.schedule_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.schedule_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.schedule_table.verticalHeader().setVisible(False)
        self.schedule_table.setStyleSheet(TABLE_STYLE)
        self.overview_layout.addWidget(self.schedule_table)

        self.overview_layout.addStretch()

        overview_scroll.setWidget(overview_widget)
        self.tabs.addTab(overview_scroll, "Overview")

    def _setup_driver_standings_tab(self):
        """Setup the driver standings tab."""
        driver_widget = QWidget()
        driver_layout = QVBoxLayout(driver_widget)
        driver_layout.setContentsMargins(20, 20, 20, 20)
        driver_layout.setSpacing(15)

        # Title
        title = QLabel("Driver Championship Standings")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #ffffff;")
        driver_layout.addWidget(title)

        # Table
        self.driver_standings_table = QTableWidget()
        self.driver_standings_table.setColumnCount(4)
        self.driver_standings_table.setHorizontalHeaderLabels(["Position", "Driver", "Wins", "Points"])
        self.driver_standings_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.driver_standings_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.driver_standings_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.driver_standings_table.verticalHeader().setVisible(False)
        self.driver_standings_table.setStyleSheet(TABLE_STYLE)
        driver_layout.addWidget(self.driver_standings_table)

        self.tabs.addTab(driver_widget, "Driver Standings")

    def _setup_constructor_standings_tab(self):
        """Setup the constructor standings tab."""
        constructor_widget = QWidget()
        constructor_layout = QVBoxLayout(constructor_widget)
        constructor_layout.setContentsMargins(20, 20, 20, 20)
        constructor_layout.setSpacing(15)

        # Title
        title = QLabel("Constructor Championship Standings")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #ffffff;")
        constructor_layout.addWidget(title)

        # Table
        self.constructor_standings_table = QTableWidget()
        self.constructor_standings_table.setColumnCount(4)
        self.constructor_standings_table.setHorizontalHeaderLabels(["Position", "Constructor", "Wins", "Points"])
        self.constructor_standings_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.constructor_standings_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.constructor_standings_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.constructor_standings_table.verticalHeader().setVisible(False)
        self.constructor_standings_table.setStyleSheet(TABLE_STYLE)
        constructor_layout.addWidget(self.constructor_standings_table)

        self.tabs.addTab(constructor_widget, "Constructor Standings")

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

    def _load_data(self):
        """Load all data for the current season."""
        self._load_overview()
        self._load_driver_standings()
        self._load_constructor_standings()

    def _load_overview(self):
        """Load overview data."""
        # Clear existing info cards
        self._clear_layout(self.info_cards_layout)
        self._clear_layout(self.next_race_layout)

        # Get season summary
        summary = self.qm.get_season_summary(self.current_year)

        # Total races card
        races_card = InfoCard("Total Races", str(summary.get('total_races', 0)))
        self.info_cards_layout.addWidget(races_card)

        # Driver champion card
        driver_champ = summary.get('driver_champion')
        if driver_champ:
            champ_card = InfoCard(
                "Driver Champion",
                driver_champ.get('name', '-'),
                f"{int(driver_champ.get('points', 0))} pts"
            )
            self.info_cards_layout.addWidget(champ_card)

        # Constructor champion card
        const_champ = summary.get('constructor_champion')
        if const_champ:
            const_card = InfoCard(
                "Constructor Champion",
                const_champ.get('name', '-'),
                f"{int(const_champ.get('points', 0))} pts"
            )
            self.info_cards_layout.addWidget(const_card)

        self.info_cards_layout.addStretch()

        # Get schedule and find next race
        schedule = self.qm.get_season_schedule(self.current_year)
        today = date.today()
        next_race = None

        for race in schedule:
            race_date = race.get('date')
            if race_date and race_date >= today:
                next_race = race
                break

        # Show next race card if found
        if next_race:
            next_card = NextRaceCard(next_race)
            self.next_race_layout.addWidget(next_card)

        # Load schedule table
        self.schedule_table.setRowCount(len(schedule))
        for i, race in enumerate(schedule):
            self.schedule_table.setItem(i, 0, QTableWidgetItem(str(race.get('round', '-'))))
            self.schedule_table.setItem(i, 1, QTableWidgetItem(race.get('name', '-')))
            self.schedule_table.setItem(i, 2, QTableWidgetItem(race.get('circuit_name', '-')))
            location = f"{race.get('location', '')}, {race.get('country', '')}"
            self.schedule_table.setItem(i, 3, QTableWidgetItem(location))
            self.schedule_table.setItem(i, 4, QTableWidgetItem(str(race.get('date', '-'))))

    def _load_driver_standings(self):
        """Load driver standings."""
        standings = self.qm.get_season_standings(self.current_year)
        drivers = standings.get('drivers', [])

        self.driver_standings_table.setRowCount(len(drivers))
        for i, driver in enumerate(drivers):
            position = driver.get('position', '-')

            # Position with colored styling
            pos_item = QTableWidgetItem(str(position))
            if position == 1:
                pos_item.setForeground(QColor("#FFD700"))  # Gold
            elif position == 2:
                pos_item.setForeground(QColor("#C0C0C0"))  # Silver
            elif position == 3:
                pos_item.setForeground(QColor("#CD7F32"))  # Bronze
            self.driver_standings_table.setItem(i, 0, pos_item)

            # Driver name
            name_item = QTableWidgetItem(driver.get('name', '-'))
            if position == 1:
                name_item.setForeground(QColor("#e10600"))
            self.driver_standings_table.setItem(i, 1, name_item)

            # Wins
            wins_item = QTableWidgetItem(str(driver.get('wins', 0)))
            if driver.get('wins', 0) > 0:
                wins_item.setForeground(QColor("#4CAF50"))
            self.driver_standings_table.setItem(i, 2, wins_item)

            # Points
            self.driver_standings_table.setItem(i, 3, QTableWidgetItem(str(int(driver.get('points', 0)))))

    def _load_constructor_standings(self):
        """Load constructor standings."""
        standings = self.qm.get_season_standings(self.current_year)
        constructors = standings.get('constructors', [])

        self.constructor_standings_table.setRowCount(len(constructors))
        for i, constructor in enumerate(constructors):
            position = constructor.get('position', '-')

            # Position with colored styling
            pos_item = QTableWidgetItem(str(position))
            if position == 1:
                pos_item.setForeground(QColor("#FFD700"))  # Gold
            elif position == 2:
                pos_item.setForeground(QColor("#C0C0C0"))  # Silver
            elif position == 3:
                pos_item.setForeground(QColor("#CD7F32"))  # Bronze
            self.constructor_standings_table.setItem(i, 0, pos_item)

            # Constructor name
            name_item = QTableWidgetItem(constructor.get('name', '-'))
            if position == 1:
                name_item.setForeground(QColor("#e10600"))
            self.constructor_standings_table.setItem(i, 1, name_item)

            # Wins
            wins_item = QTableWidgetItem(str(constructor.get('wins', 0)))
            if constructor.get('wins', 0) > 0:
                wins_item.setForeground(QColor("#4CAF50"))
            self.constructor_standings_table.setItem(i, 2, wins_item)

            # Points
            self.constructor_standings_table.setItem(i, 3, QTableWidgetItem(str(int(constructor.get('points', 0)))))

    def _on_season_changed(self, text: str):
        """Handle season selection change."""
        if text:
            self.current_year = int(text)
            self._load_data()

    def _clear_layout(self, layout):
        """Clear all widgets from a layout."""
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
