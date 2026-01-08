"""Home dashboard"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QScrollArea, QSizePolicy
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPixmap

from database.queries import QueryManager


class StatCard(QFrame):
    """Card for stats display"""

    def __init__(self, title: str = ""):
        super().__init__()
        self.setObjectName("statCard")
        self.setStyleSheet("""
            #statCard {
                background-color: #1a1a2e;
                border: 1px solid #2a2a4a;
                border-radius: 12px;
            }
        """)
        self._title = title

    def _create_title_label(self, text: str) -> QLabel:
        """Title label styled"""
        label = QLabel(text)
        label.setFont(QFont("Arial", 11))
        label.setStyleSheet("color: #e10600; font-weight: bold; text-transform: uppercase;")
        return label

    def _create_value_label(self, text: str, size: int = 24) -> QLabel:
        """Value label"""
        label = QLabel(text)
        label.setFont(QFont("Arial", size, QFont.Weight.Bold))
        label.setStyleSheet("color: #ffffff;")
        return label

    def _create_subtitle_label(self, text: str) -> QLabel:
        """Subtitle label"""
        label = QLabel(text)
        label.setFont(QFont("Arial", 12))
        label.setStyleSheet("color: #888;")
        return label

    def _load_image(self, image_data, label: QLabel, width: int, height: int):
        """Load image to label"""
        if image_data:
            if isinstance(image_data, memoryview):
                image_data = bytes(image_data)
            pixmap = QPixmap()
            if pixmap.loadFromData(image_data):
                scaled = pixmap.scaled(
                    width, height,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                label.setPixmap(scaled)
                return True
        return False


class SeasonCard(StatCard):
    """Current season card"""

    def __init__(self, season_info: dict, circuit_photo: bytes = None):
        super().__init__("Current Season")
        self.season_info = season_info
        self.circuit_photo = circuit_photo
        self.setMinimumHeight(200)
        self._setup_ui()

    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Left side - Circuit photo
        photo_frame = QFrame()
        photo_frame.setFixedWidth(350)
        photo_frame.setStyleSheet("""
            QFrame {
                background-color: #252542;
                border-top-left-radius: 12px;
                border-bottom-left-radius: 12px;
            }
        """)
        photo_layout = QVBoxLayout(photo_frame)
        photo_layout.setContentsMargins(0, 0, 0, 0)

        photo_label = QLabel()
        photo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        photo_label.setMinimumHeight(200)

        if not self._load_image(self.circuit_photo, photo_label, 350, 200):
            photo_label.setText("F1")
            photo_label.setStyleSheet("color: #e10600; font-size: 48px; font-weight: bold;")

        photo_layout.addWidget(photo_label)
        layout.addWidget(photo_frame)

        # Right side - Season info
        info_frame = QFrame()
        info_frame.setStyleSheet("background: transparent;")
        info_layout = QVBoxLayout(info_frame)
        info_layout.setContentsMargins(30, 25, 30, 25)
        info_layout.setSpacing(10)

        # Title
        title = self._create_title_label("Current Season")
        info_layout.addWidget(title)

        # Year
        year = self.season_info.get('year', 'N/A')
        year_label = self._create_value_label(f"{year} Formula 1 Season", 28)
        info_layout.addWidget(year_label)

        # Stats row
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(40)

        # Races
        total_races = self.season_info.get('total_races', 0)
        completed = self.season_info.get('completed_races', 0)
        races_widget = self._create_stat_item("Races", f"{completed}/{total_races}")
        stats_layout.addWidget(races_widget)

        # Driver Champion/Leader
        driver_champ = self.season_info.get('driver_champion')
        if driver_champ:
            driver_widget = self._create_stat_item("Driver Leader", driver_champ.get('name', '-'))
            stats_layout.addWidget(driver_widget)

        # Constructor Champion/Leader
        constructor_champ = self.season_info.get('constructor_champion')
        if constructor_champ:
            constructor_widget = self._create_stat_item("Constructor Leader", constructor_champ.get('name', '-'))
            stats_layout.addWidget(constructor_widget)

        stats_layout.addStretch()
        info_layout.addLayout(stats_layout)

        info_layout.addStretch()
        layout.addWidget(info_frame, 1)

    def _create_stat_item(self, label: str, value: str) -> QWidget:
        """Create a stat item with label and value."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)

        value_label = QLabel(str(value))
        value_label.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        value_label.setStyleSheet("color: #ffffff;")
        layout.addWidget(value_label)

        label_widget = QLabel(label)
        label_widget.setStyleSheet("color: #666; font-size: 11px;")
        layout.addWidget(label_widget)

        return widget


class LeaderCard(StatCard):
    """Card showing season leader (driver or constructor)."""

    def __init__(self, title: str, data: dict, is_driver: bool = True):
        super().__init__(title)
        self.data = data or {}
        self.is_driver = is_driver
        self.setMinimumHeight(180)
        self._setup_ui()

    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)

        # Photo
        photo_label = QLabel()
        photo_label.setFixedSize(100, 100)
        photo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        photo_label.setStyleSheet("""
            QLabel {
                background-color: #252542;
                border-radius: 50px;
            }
        """)

        photo_data = self.data.get('photo')
        if not self._load_image(photo_data, photo_label, 96, 96):
            photo_label.setText("?" if not self.data else self.data.get('name', '?')[0])
            photo_label.setStyleSheet("""
                QLabel {
                    background-color: #252542;
                    border-radius: 50px;
                    color: #e10600;
                    font-size: 32px;
                    font-weight: bold;
                }
            """)

        layout.addWidget(photo_label)

        # Info
        info_layout = QVBoxLayout()
        info_layout.setSpacing(5)

        # Title
        title = self._create_title_label(self._title)
        info_layout.addWidget(title)

        # Name
        name = self.data.get('name', 'Unknown')
        name_label = self._create_value_label(name, 20)
        name_label.setWordWrap(True)
        info_layout.addWidget(name_label)

        # Nationality
        nationality = self.data.get('nationality', '')
        if nationality:
            nat_label = self._create_subtitle_label(nationality)
            info_layout.addWidget(nat_label)

        # Stats
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(20)

        points = self.data.get('points', 0)
        points_widget = self._create_mini_stat("Points", f"{points:.0f}")
        stats_layout.addWidget(points_widget)

        wins = self.data.get('wins', 0)
        wins_widget = self._create_mini_stat("Wins", str(wins))
        stats_layout.addWidget(wins_widget)

        stats_layout.addStretch()
        info_layout.addLayout(stats_layout)

        info_layout.addStretch()
        layout.addLayout(info_layout, 1)

    def _create_mini_stat(self, label: str, value: str) -> QWidget:
        """Create a mini stat widget."""
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)

        value_label = QLabel(value)
        value_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        value_label.setStyleSheet("color: #e10600;")
        layout.addWidget(value_label)

        label_widget = QLabel(label)
        label_widget.setStyleSheet("color: #666; font-size: 12px;")
        layout.addWidget(label_widget)

        return widget


class CircuitRecordCard(StatCard):
    """Card showing circuit with most races, including track image."""

    def __init__(self, data: dict, show_track: bool = True):
        super().__init__("Most Raced Circuit")
        self.data = data or {}
        self.show_track = show_track
        self.setMinimumHeight(200 if show_track else 120)
        self._setup_ui()

    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(25)

        # Track image (if showing)
        if self.show_track:
            track_frame = QFrame()
            track_frame.setFixedSize(250, 150)
            track_frame.setStyleSheet("""
                QFrame {
                    background-color: #252542;
                    border-radius: 8px;
                }
            """)
            track_layout = QVBoxLayout(track_frame)
            track_layout.setContentsMargins(10, 10, 10, 10)

            track_label = QLabel()
            track_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

            track_data = self.data.get('track')
            if not self._load_image(track_data, track_label, 230, 130):
                track_label.setText("Track")
                track_label.setStyleSheet("color: #666; font-size: 14px;")

            track_layout.addWidget(track_label)
            layout.addWidget(track_frame)

        # Info
        info_layout = QVBoxLayout()
        info_layout.setSpacing(8)

        # Title
        title = self._create_title_label("Most Raced Circuit")
        info_layout.addWidget(title)

        # Name
        name = self.data.get('name', 'Unknown')
        name_label = self._create_value_label(name, 20)
        info_layout.addWidget(name_label)

        # Location
        location = self.data.get('location', '')
        country = self.data.get('country', '')
        loc_text = f"{location}, {country}" if location and country else location or country
        if loc_text:
            loc_label = self._create_subtitle_label(loc_text)
            info_layout.addWidget(loc_label)

        # Stats
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(30)

        race_count = self.data.get('race_count', 0)
        races_widget = self._create_stat_box("Total Races", str(race_count))
        stats_layout.addWidget(races_widget)

        first = self.data.get('first_race', '-')
        first_widget = self._create_stat_box("First Race", str(first))
        stats_layout.addWidget(first_widget)

        last = self.data.get('last_race', '-')
        last_widget = self._create_stat_box("Latest Race", str(last))
        stats_layout.addWidget(last_widget)

        stats_layout.addStretch()
        info_layout.addLayout(stats_layout)

        info_layout.addStretch()
        layout.addLayout(info_layout, 1)

    def _create_stat_box(self, label: str, value: str) -> QWidget:
        """Create a stat box with label and value."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)

        value_label = QLabel(value)
        value_label.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        value_label.setStyleSheet("color: #e10600;")
        layout.addWidget(value_label)

        label_widget = QLabel(label)
        label_widget.setStyleSheet("color: #666; font-size: 11px;")
        layout.addWidget(label_widget)

        return widget


class AllTimeRecordCard(StatCard):
    """Card showing all-time record holder (driver or constructor)."""

    def __init__(self, title: str, data: dict, record_label: str = "Wins"):
        super().__init__(title)
        self.data = data or {}
        self.record_label = record_label
        self.setMinimumHeight(140)
        self._setup_ui()

    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)

        # Photo
        photo_label = QLabel()
        photo_label.setFixedSize(80, 80)
        photo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        photo_label.setStyleSheet("""
            QLabel {
                background-color: #252542;
                border-radius: 40px;
            }
        """)

        photo_data = self.data.get('photo')
        if not self._load_image(photo_data, photo_label, 76, 76):
            initial = self.data.get('name', '?')[0] if self.data else '?'
            photo_label.setText(initial)
            photo_label.setStyleSheet("""
                QLabel {
                    background-color: #252542;
                    border-radius: 40px;
                    color: #e10600;
                    font-size: 24px;
                    font-weight: bold;
                }
            """)

        layout.addWidget(photo_label)

        # Info
        info_layout = QVBoxLayout()
        info_layout.setSpacing(5)

        # Title
        title = self._create_title_label(self._title)
        info_layout.addWidget(title)

        # Name
        name = self.data.get('name', 'Unknown')
        name_label = self._create_value_label(name, 18)
        info_layout.addWidget(name_label)

        # Nationality
        nationality = self.data.get('nationality', '')
        if nationality:
            nat_label = self._create_subtitle_label(nationality)
            info_layout.addWidget(nat_label)

        info_layout.addStretch()
        layout.addLayout(info_layout, 1)

        # Record value
        record_frame = QFrame()
        record_frame.setFixedSize(100, 80)
        record_frame.setStyleSheet("""
            QFrame {
                background-color: #252542;
                border-radius: 8px;
            }
        """)
        record_layout = QVBoxLayout(record_frame)
        record_layout.setContentsMargins(10, 10, 10, 10)
        record_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        wins = self.data.get('wins', 0)
        wins_label = QLabel(str(wins))
        wins_label.setFont(QFont("Arial", 28, QFont.Weight.Bold))
        wins_label.setStyleSheet("color: #e10600;")
        wins_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        record_layout.addWidget(wins_label)

        wins_text = QLabel(self.record_label)
        wins_text.setStyleSheet("color: #888; font-size: 11px;")
        wins_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        record_layout.addWidget(wins_text)

        layout.addWidget(record_frame)


class HomeView(QWidget):
    """Home page view with F1 statistics dashboard."""

    def __init__(self):
        super().__init__()
        self.qm = QueryManager()
        self._setup_ui()
        self._load_data()

    def _setup_ui(self):
        """Set up the user interface."""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        container = QWidget()
        self.content_layout = QVBoxLayout(container)
        self.content_layout.setContentsMargins(30, 30, 30, 30)
        self.content_layout.setSpacing(20)

        scroll.setWidget(container)
        main_layout.addWidget(scroll)

    def _load_data(self):
        """Load and display data."""
        # Clear existing content
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Top section - Current season card
        season_info = self.qm.get_current_season_info()
        year = season_info.get('year')
        circuit_photo = self.qm.get_random_circuit_photo(year)
        season_card = SeasonCard(season_info, circuit_photo)
        self.content_layout.addWidget(season_card)

        # Middle section - Season leaders
        middle_layout = QHBoxLayout()
        middle_layout.setSpacing(20)

        # Driver leader
        driver_leader = self.qm.get_season_leader_driver(year)
        driver_card = LeaderCard("Season Leader - Driver", driver_leader, is_driver=True)
        middle_layout.addWidget(driver_card)

        # Constructor leader
        constructor_leader = self.qm.get_season_leader_constructor(year)
        constructor_card = LeaderCard("Season Leader - Constructor", constructor_leader, is_driver=False)
        middle_layout.addWidget(constructor_card)

        self.content_layout.addLayout(middle_layout)

        # Bottom section - All-time records
        # Circuit with most races (with track image)
        circuit_record = self.qm.get_circuit_with_most_races()
        circuit_card = CircuitRecordCard(circuit_record, show_track=True)
        self.content_layout.addWidget(circuit_card)

        # Circuit info card (without track, general info)
        circuit_info_card = CircuitRecordCard(circuit_record, show_track=False)
        self.content_layout.addWidget(circuit_info_card)

        # Driver with most wins
        driver_record = self.qm.get_driver_with_most_wins()
        driver_record_card = AllTimeRecordCard("All-Time Most Wins - Driver", driver_record)
        self.content_layout.addWidget(driver_record_card)

        # Constructor with most wins
        constructor_record = self.qm.get_constructor_with_most_wins()
        constructor_record_card = AllTimeRecordCard("All-Time Most Wins - Constructor", constructor_record)
        self.content_layout.addWidget(constructor_record_card)

        # Add stretch at bottom
        self.content_layout.addStretch()
