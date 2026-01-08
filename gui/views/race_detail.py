"""Race detail page"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QScrollArea, QTableWidget, QTableWidgetItem, QHeaderView,
    QTabWidget
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

from database.queries import QueryManager


class InfoCard(QFrame):
    """Info card for race data"""

    def __init__(self, title: str, items: dict):
        super().__init__()
        self.setObjectName("infoCard")
        self._setup_ui(title, items)

    def _setup_ui(self, title: str, items: dict):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        # Title
        title_label = QLabel(title)
        title_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #ffffff;")
        layout.addWidget(title_label)

        # Info items
        for label, value in items.items():
            row = QHBoxLayout()
            row.setSpacing(10)

            label_widget = QLabel(f"{label}:")
            label_widget.setStyleSheet("color: #888; font-size: 13px;")
            label_widget.setFixedWidth(100)
            row.addWidget(label_widget)

            value_widget = QLabel(str(value))
            value_widget.setStyleSheet("color: #ffffff; font-size: 13px;")
            row.addWidget(value_widget)
            row.addStretch()

            layout.addLayout(row)

        self.setStyleSheet("""
            #infoCard {
                background-color: #1a1a2e;
                border: 1px solid #2a2a4a;
                border-radius: 10px;
            }
        """)


class RaceDetailView(QWidget):
    """Race detail page showing comprehensive race information."""

    back_requested = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.qm = QueryManager()
        self.race = None
        self._setup_ui()

    def _setup_ui(self):
        # Main scrollable layout
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        container = QWidget()
        self.layout = QVBoxLayout(container)
        self.layout.setContentsMargins(30, 30, 30, 30)
        self.layout.setSpacing(20)

        # Back button
        back_btn = QPushButton("← Back to Races")
        back_btn.setObjectName("backBtn")
        back_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        back_btn.clicked.connect(self.back_requested.emit)
        back_btn.setStyleSheet("""
            #backBtn {
                background-color: transparent;
                color: #888;
                border: none;
                font-size: 14px;
                padding: 5px 0;
                text-align: left;
            }
            #backBtn:hover {
                color: #e10600;
            }
        """)
        back_btn.setFixedWidth(150)
        self.layout.addWidget(back_btn)

        # Header section (race name)
        self.header = QFrame()
        self.header.setObjectName("raceHeader")
        self.header.setStyleSheet("""
            #raceHeader {
                background-color: #1a1a2e;
                border: 1px solid #2a2a4a;
                border-radius: 10px;
            }
        """)
        header_layout = QVBoxLayout(self.header)
        header_layout.setContentsMargins(30, 25, 30, 25)
        header_layout.setSpacing(8)

        # Race name
        self.name_label = QLabel()
        self.name_label.setFont(QFont("Arial", 28, QFont.Weight.Bold))
        self.name_label.setStyleSheet("color: #ffffff;")
        header_layout.addWidget(self.name_label)

        # Round and year
        self.round_label = QLabel()
        self.round_label.setStyleSheet("color: #e10600; font-size: 14px; font-weight: bold;")
        header_layout.addWidget(self.round_label)

        # Circuit info
        self.circuit_label = QLabel()
        self.circuit_label.setStyleSheet("color: #888; font-size: 14px;")
        header_layout.addWidget(self.circuit_label)

        self.layout.addWidget(self.header)

        # Info cards row
        self.info_row = QHBoxLayout()
        self.info_row.setSpacing(20)
        self.layout.addLayout(self.info_row)

        # Race info card placeholder
        self.race_info_widget = QWidget()
        self.race_info_layout = QVBoxLayout(self.race_info_widget)
        self.race_info_layout.setContentsMargins(0, 0, 0, 0)
        self.info_row.addWidget(self.race_info_widget, 1)

        # Winner info card placeholder
        self.winner_info_widget = QWidget()
        self.winner_info_layout = QVBoxLayout(self.winner_info_widget)
        self.winner_info_layout.setContentsMargins(0, 0, 0, 0)
        self.info_row.addWidget(self.winner_info_widget, 1)

        # Tabs for results, qualifying, pit stops
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #2a2a4a;
                border-radius: 8px;
                background-color: #1a1a2e;
            }
            QTabBar::tab {
                background-color: #1a1a2e;
                color: #888;
                padding: 10px 20px;
                border: 1px solid #2a2a4a;
                border-bottom: none;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }
            QTabBar::tab:selected {
                background-color: #2a2a4a;
                color: #ffffff;
            }
            QTabBar::tab:hover:!selected {
                background-color: #252540;
            }
        """)
        self.layout.addWidget(self.tabs)

        # Results table
        self.results_table = QTableWidget()
        self.results_table.setColumnCount(8)
        self.results_table.setHorizontalHeaderLabels([
            "Pos", "Driver", "Team", "Grid", "Laps", "Time", "Points", "Status"
        ])
        self.results_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.results_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.results_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.results_table.verticalHeader().setVisible(False)
        self.tabs.addTab(self.results_table, "Race Results")

        # Qualifying table
        self.qualifying_table = QTableWidget()
        self.qualifying_table.setColumnCount(6)
        self.qualifying_table.setHorizontalHeaderLabels([
            "Pos", "Driver", "Team", "Q1", "Q2", "Q3"
        ])
        self.qualifying_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.qualifying_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.qualifying_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.qualifying_table.verticalHeader().setVisible(False)
        self.tabs.addTab(self.qualifying_table, "Qualifying")

        # Pit stops table
        self.pitstops_table = QTableWidget()
        self.pitstops_table.setColumnCount(5)
        self.pitstops_table.setHorizontalHeaderLabels([
            "Driver", "Stop", "Lap", "Time", "Duration"
        ])
        self.pitstops_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.pitstops_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.pitstops_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.pitstops_table.verticalHeader().setVisible(False)
        self.tabs.addTab(self.pitstops_table, "Pit Stops")

        self.layout.addStretch()

        scroll.setWidget(container)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll)

    def load_race(self, race_id: int):
        """Load and display race data."""
        self.race = self.qm.get_race_by_id(race_id)
        if not self.race:
            return

        # Update header
        self.name_label.setText(self.race['name'])
        self.round_label.setText(f"Round {self.race['round']} • {self.race['year']}")
        circuit_text = f"{self.race['circuit_name']} • {self.race['location']}, {self.race['country']}"
        self.circuit_label.setText(circuit_text)

        # Load all data
        self._load_info_cards(race_id)
        self._load_results(race_id)
        self._load_qualifying(race_id)
        self._load_pit_stops(race_id)

    def _load_info_cards(self, race_id: int):
        """Load race and winner info cards."""
        # Clear existing cards
        self._clear_layout(self.race_info_layout)
        self._clear_layout(self.winner_info_layout)

        # Race info
        race_info = {
            "Date": str(self.race.get('date', '-')),
            "Time": str(self.race.get('time', '-')) if self.race.get('time') else '-',
            "Circuit": self.race.get('circuit_name', '-'),
            "Location": f"{self.race.get('location', '')}, {self.race.get('country', '')}",
        }
        race_card = InfoCard("Race Information", race_info)
        self.race_info_layout.addWidget(race_card)

        # Get winner info from results
        results = self.qm.get_race_results(race_id)
        if results:
            winner = results[0]
            winner_info = {
                "Winner": winner.get('driver_name', '-'),
                "Team": winner.get('constructor_name', '-'),
                "Time": winner.get('time', '-') if winner.get('time') else '-',
                "Laps": str(winner.get('laps', '-')),
                "Points": str(int(winner.get('points', 0))),
            }
            winner_card = InfoCard("Race Winner", winner_info)
            self.winner_info_layout.addWidget(winner_card)

    def _load_results(self, race_id: int):
        """Load race results into table."""
        results = self.qm.get_race_results(race_id)
        self.results_table.setRowCount(len(results))

        for i, result in enumerate(results):
            # Position
            pos = result.get('position_text', '-')
            self.results_table.setItem(i, 0, QTableWidgetItem(str(pos)))

            # Driver
            self.results_table.setItem(i, 1, QTableWidgetItem(result.get('driver_name', '-')))

            # Team
            self.results_table.setItem(i, 2, QTableWidgetItem(result.get('constructor_name', '-')))

            # Grid
            self.results_table.setItem(i, 3, QTableWidgetItem(str(result.get('grid', '-'))))

            # Laps
            self.results_table.setItem(i, 4, QTableWidgetItem(str(result.get('laps', '-'))))

            # Time
            time_val = result.get('time', '-') if result.get('time') else '-'
            self.results_table.setItem(i, 5, QTableWidgetItem(str(time_val)))

            # Points
            points = result.get('points', 0)
            self.results_table.setItem(i, 6, QTableWidgetItem(str(int(points))))

            # Status
            self.results_table.setItem(i, 7, QTableWidgetItem(result.get('status', '-')))

    def _load_qualifying(self, race_id: int):
        """Load qualifying results into table."""
        qualifying = self.qm.get_race_qualifying(race_id)
        self.qualifying_table.setRowCount(len(qualifying))

        for i, qual in enumerate(qualifying):
            # Position
            self.qualifying_table.setItem(i, 0, QTableWidgetItem(str(qual.get('position', '-'))))

            # Driver
            self.qualifying_table.setItem(i, 1, QTableWidgetItem(qual.get('driver_name', '-')))

            # Team
            self.qualifying_table.setItem(i, 2, QTableWidgetItem(qual.get('constructor_name', '-')))

            # Q1
            self.qualifying_table.setItem(i, 3, QTableWidgetItem(qual.get('q1', '-') or '-'))

            # Q2
            self.qualifying_table.setItem(i, 4, QTableWidgetItem(qual.get('q2', '-') or '-'))

            # Q3
            self.qualifying_table.setItem(i, 5, QTableWidgetItem(qual.get('q3', '-') or '-'))

    def _load_pit_stops(self, race_id: int):
        """Load pit stops into table."""
        pit_stops = self.qm.get_race_pit_stops(race_id)
        self.pitstops_table.setRowCount(len(pit_stops))

        for i, stop in enumerate(pit_stops):
            # Driver
            self.pitstops_table.setItem(i, 0, QTableWidgetItem(stop.get('driver_name', '-')))

            # Stop number
            self.pitstops_table.setItem(i, 1, QTableWidgetItem(str(stop.get('stop', '-'))))

            # Lap
            self.pitstops_table.setItem(i, 2, QTableWidgetItem(str(stop.get('lap', '-'))))

            # Time
            self.pitstops_table.setItem(i, 3, QTableWidgetItem(str(stop.get('time', '-'))))

            # Duration
            self.pitstops_table.setItem(i, 4, QTableWidgetItem(str(stop.get('duration', '-'))))

    def _clear_layout(self, layout):
        """Clear all widgets from a layout."""
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
