"""Circuit detail page"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QScrollArea, QTableWidget, QTableWidgetItem,
    QHeaderView, QAbstractItemView, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal, QSize, QMargins
from PyQt6.QtGui import QFont, QPixmap

from database.queries import QueryManager


class CircuitDetailView(QWidget):
    """Circuit profile page"""

    back_requested = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.qm = QueryManager()
        self.current_circuit = None
        self._setup_ui()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Banner header (fixed, not in scroll)
        self._banner = self._create_banner()
        main_layout.addWidget(self._banner)

        # Scrollable area for content
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: #0f1729;
            }
            QScrollArea > QWidget > QWidget {
                background-color: #0f1729;
            }
        """)

        container = QWidget()
        self._content_layout = QVBoxLayout(container)
        self._content_layout.setContentsMargins(0, 0, 0, 30)
        self._content_layout.setSpacing(0)

        # Circuit photo (full width)
        self._photo_section = self._create_photo_section()
        self._content_layout.addWidget(self._photo_section)

        # Circuit information section
        self._info_section = self._create_info_section()
        self._content_layout.addWidget(self._info_section)

        # Statistics section
        self._stats_section = self._create_stats_section()
        self._content_layout.addWidget(self._stats_section)

        # Track layout section
        self._track_section = self._create_track_section()
        self._content_layout.addWidget(self._track_section)

        # Race history section
        self._history_section = self._create_history_section()
        self._content_layout.addWidget(self._history_section)

        # Spacer at bottom
        self._content_layout.addStretch()

        scroll.setWidget(container)
        main_layout.addWidget(scroll)

    def _create_banner(self) -> QFrame:
        """Create the header banner with circuit name."""
        BANNER_HEIGHT = 80
        BUTTON_SIZE = QSize(40, 40)
        MARGINS = QMargins(20, 10, 20, 10)

        STYLES = {
            "banner": """
                QFrame#circuitBanner {
                    background-color: #1a1a2e;
                    border-bottom: 3px solid #e10600;
                }
            """,
            "back_button": """
                QPushButton#backBtn {
                    background-color: transparent;
                    color: #888;
                    border: none;
                    border-radius: 20px;
                    font-size: 24px;
                    font-weight: bold;
                    padding: 0;
                }
                QPushButton#backBtn:hover {
                    color: #e10600;
                    background-color: rgba(225, 6, 0, 0.1);
                }
                QPushButton#backBtn:pressed {
                    color: #b80500;
                    background-color: rgba(225, 6, 0, 0.2);
                }
            """,
            "name_label": """
                QLabel#circuitName {
                    color: #ffffff;
                    background-color: transparent;
                    border: none;
                    padding: 0;
                    margin: 0;
                }
            """,
            "location_label": """
                QLabel#circuitLocation {
                    color: #e10600;
                    background-color: transparent;
                    border: none;
                    padding: 0;
                    margin: 0;
                }
            """
        }

        banner = QFrame()
        banner.setObjectName("circuitBanner")
        banner.setFixedHeight(BANNER_HEIGHT)
        banner.setStyleSheet(STYLES["banner"])

        main_layout = QHBoxLayout(banner)
        main_layout.setContentsMargins(MARGINS)
        main_layout.setSpacing(0)

        # Back button (left)
        back_btn = QPushButton("←")
        back_btn.setObjectName("backBtn")
        back_btn.setFixedSize(BUTTON_SIZE)
        back_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        back_btn.setToolTip("Back to circuits list")
        back_btn.setStyleSheet(STYLES["back_button"])
        back_btn.clicked.connect(self._on_back_clicked)

        main_layout.addWidget(back_btn, 0, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        main_layout.addSpacing(15)

        # Center section
        center_widget = QWidget()
        center_widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        center_layout = QVBoxLayout(center_widget)
        center_layout.setContentsMargins(0, 0, 0, 0)
        center_layout.setSpacing(2)

        # Circuit name
        self._name_label = QLabel("Circuit Name")
        self._name_label.setObjectName("circuitName")
        self._name_label.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        self._name_label.setStyleSheet(STYLES["name_label"])
        self._name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._name_label.setTextInteractionFlags(Qt.TextInteractionFlag.NoTextInteraction)

        # Location
        self._location_label = QLabel("Location, Country")
        self._location_label.setObjectName("circuitLocation")
        self._location_label.setFont(QFont("Arial", 11))
        self._location_label.setStyleSheet(STYLES["location_label"])
        self._location_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._location_label.setTextInteractionFlags(Qt.TextInteractionFlag.NoTextInteraction)

        center_layout.addWidget(self._name_label, 0, Qt.AlignmentFlag.AlignCenter)
        center_layout.addWidget(self._location_label, 0, Qt.AlignmentFlag.AlignCenter)

        main_layout.addWidget(center_widget, 1)

        # Spacer on right to balance
        main_layout.addSpacing(55)

        return banner

    def _create_photo_section(self) -> QFrame:
        """Create the circuit photo section (full width)."""
        section = QFrame()
        section.setStyleSheet("background-color: #0a0a14;")
        section.setMinimumHeight(300)

        layout = QVBoxLayout(section)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self._photo_label = QLabel()
        self._photo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._photo_label.setMinimumHeight(300)
        self._photo_label.setStyleSheet("background-color: #0a0a14;")
        layout.addWidget(self._photo_label)

        return section

    def _create_info_section(self) -> QFrame:
        """Create the circuit information section."""
        section = QFrame()
        section.setStyleSheet("""
            QFrame {
                background-color: #1a1a2e;
            }
        """)

        layout = QVBoxLayout(section)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(20)

        # Title
        title = QLabel("Circuit Information")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #ffffff;")
        layout.addWidget(title)

        # Info grid
        info_grid = QHBoxLayout()
        info_grid.setSpacing(40)

        self._country_box = self._create_info_box("Country", "-")
        info_grid.addWidget(self._country_box)

        self._location_box = self._create_info_box("Location", "-")
        info_grid.addWidget(self._location_box)

        self._altitude_box = self._create_info_box("Altitude", "-")
        info_grid.addWidget(self._altitude_box)

        self._coords_box = self._create_info_box("Coordinates", "-")
        info_grid.addWidget(self._coords_box)

        info_grid.addStretch()
        layout.addLayout(info_grid)

        return section

    def _create_info_box(self, label: str, value: str) -> QWidget:
        """Create a small info box with label and value."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)

        value_label = QLabel(value)
        value_label.setObjectName("infoValue")
        value_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        value_label.setStyleSheet("color: #e10600;")
        layout.addWidget(value_label)

        text_label = QLabel(label)
        text_label.setStyleSheet("color: #888; font-size: 11px;")
        layout.addWidget(text_label)

        return widget

    def _create_stats_section(self) -> QFrame:
        """Create the statistics section."""
        section = QFrame()
        section.setStyleSheet("""
            QFrame {
                background-color: #0f1729;
            }
        """)

        layout = QVBoxLayout(section)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(15)

        # Title
        title = QLabel("Circuit Statistics")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #ffffff;")
        layout.addWidget(title)

        # Stats grid
        stats_grid = QHBoxLayout()
        stats_grid.setSpacing(15)

        self._stat_boxes = {}
        stats = [
            ("total_races", "Races Held", "#ffffff"),
            ("first_race", "First Race", "#00d4ff"),
            ("last_race", "Last Race", "#00d4ff"),
            ("most_wins", "Most Wins", "#ffd700"),
            ("most_poles", "Most Poles", "#cd7f32"),
            ("top_constructor", "Top Constructor", "#9b59b6"),
        ]

        for key, label_text, color in stats:
            stat_box = self._create_stat_box(label_text, "-", color)
            stats_grid.addWidget(stat_box)
            value_label = stat_box.findChild(QLabel, "statValue")
            self._stat_boxes[key] = value_label

        layout.addLayout(stats_grid)
        return section

    def _create_stat_box(self, label: str, value: str, color: str) -> QFrame:
        """Create a stat box with value and label."""
        box = QFrame()
        box.setStyleSheet("""
            QFrame {
                background-color: #1a1a2e;
                border-radius: 8px;
            }
        """)
        box.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        box.setMinimumHeight(90)

        layout = QVBoxLayout(box)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(5)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Value
        value_label = QLabel(value)
        value_label.setObjectName("statValue")
        value_label.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        value_label.setStyleSheet(f"color: {color};")
        value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        value_label.setWordWrap(True)
        layout.addWidget(value_label)

        # Label
        text_label = QLabel(label)
        text_label.setStyleSheet("color: #888; font-size: 11px;")
        text_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(text_label)

        return box

    def _create_track_section(self) -> QFrame:
        """Create the track layout section."""
        section = QFrame()
        section.setStyleSheet("""
            QFrame {
                background-color: #1a1a2e;
            }
        """)

        layout = QVBoxLayout(section)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(15)

        # Title
        title = QLabel("Track Layout")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #ffffff;")
        layout.addWidget(title)

        # Track image
        self._track_label = QLabel()
        self._track_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._track_label.setMinimumHeight(500)
        self._track_label.setStyleSheet("""
            QLabel {
                background-color: #252542;
                border-radius: 12px;
            }
        """)
        layout.addWidget(self._track_label)

        return section

    def _create_history_section(self) -> QFrame:
        """Create the race history section."""
        section = QFrame()
        section.setStyleSheet("""
            QFrame {
                background-color: #0f1729;
            }
        """)

        layout = QVBoxLayout(section)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(15)

        # Title
        title = QLabel("Race History")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #ffffff;")
        layout.addWidget(title)

        # Table
        self._history_table = QTableWidget()
        self._history_table.setColumnCount(4)
        self._history_table.setHorizontalHeaderLabels(["Year", "Grand Prix", "Winner", "Constructor"])

        self._history_table.setStyleSheet("""
            QTableWidget {
                background-color: #1a1a2e;
                color: #ffffff;
                border: none;
                border-radius: 8px;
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
                background-color: #252542;
                color: #888;
                border: none;
                padding: 12px;
                font-weight: bold;
            }
        """)

        self._history_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._history_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._history_table.verticalHeader().setVisible(False)
        self._history_table.setMinimumHeight(300)
        self._history_table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        header = self._history_table.horizontalHeader()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)

        layout.addWidget(self._history_table)
        return section

    # Data loading methods

    def load_circuit(self, circuit_id: int):
        """Load and display circuit data."""
        circuit = self.qm.get_circuit_by_id(circuit_id)

        if not circuit:
            return

        self.current_circuit = circuit

        # Update banner
        self._name_label.setText(circuit.get('name', 'Unknown Circuit'))
        location = circuit.get('location', '')
        country = circuit.get('country', '')
        location_text = f"{location}, {country}" if location and country else location or country or '-'
        self._location_label.setText(location_text)

        # Load photo
        self._load_photo(circuit)

        # Update info boxes
        self._update_info_boxes(circuit)

        # Load statistics
        self._load_statistics(circuit_id)

        # Load track image
        self._load_track(circuit)

        # Load race history
        self._load_history(circuit_id)

    def _load_photo(self, circuit: dict):
        """Load and display circuit photo."""
        photo_data = circuit.get('photo')
        if photo_data:
            if isinstance(photo_data, memoryview):
                photo_data = bytes(photo_data)
            pixmap = QPixmap()
            if pixmap.loadFromData(photo_data):
                # Scale to fit width while maintaining aspect ratio
                scaled_pixmap = pixmap.scaledToHeight(
                    300,
                    Qt.TransformationMode.SmoothTransformation
                )
                self._photo_label.setPixmap(scaled_pixmap)
            else:
                self._photo_label.setText("No Photo Available")
                self._photo_label.setStyleSheet("""
                    QLabel {
                        background-color: #0a0a14;
                        color: #666;
                        font-size: 16px;
                    }
                """)
        else:
            self._photo_label.setText("No Photo Available")
            self._photo_label.setStyleSheet("""
                QLabel {
                    background-color: #0a0a14;
                    color: #666;
                    font-size: 16px;
                }
            """)

    def _update_info_boxes(self, circuit: dict):
        """Update the info boxes with circuit data."""
        country = circuit.get('country') or '-'
        self._country_box.findChild(QLabel, "infoValue").setText(country)

        location = circuit.get('location') or '-'
        self._location_box.findChild(QLabel, "infoValue").setText(location)

        alt = circuit.get('alt')
        alt_str = f"{alt}m" if alt is not None else '-'
        self._altitude_box.findChild(QLabel, "infoValue").setText(alt_str)

        lat = circuit.get('lat')
        lng = circuit.get('lng')
        if lat is not None and lng is not None:
            coords_str = f"{lat:.3f}, {lng:.3f}"
        else:
            coords_str = '-'
        self._coords_box.findChild(QLabel, "infoValue").setText(coords_str)

    def _load_statistics(self, circuit_id: int):
        """Load circuit statistics."""
        stats = self.qm.get_circuit_statistics(circuit_id)

        self._stat_boxes['total_races'].setText(str(stats.get('total_races', 0)))
        self._stat_boxes['first_race'].setText(str(stats.get('first_race', '-')))
        self._stat_boxes['last_race'].setText(str(stats.get('last_race', '-')))

        most_wins_driver = stats.get('most_wins_driver', '-')
        most_wins_count = stats.get('most_wins_count', 0)
        if most_wins_driver and most_wins_driver != '-':
            self._stat_boxes['most_wins'].setText(f"{most_wins_driver}\n({most_wins_count})")
        else:
            self._stat_boxes['most_wins'].setText('-')

        most_poles_driver = stats.get('most_poles_driver', '-')
        most_poles_count = stats.get('most_poles_count', 0)
        if most_poles_driver and most_poles_driver != '-':
            self._stat_boxes['most_poles'].setText(f"{most_poles_driver}\n({most_poles_count})")
        else:
            self._stat_boxes['most_poles'].setText('-')

        top_constructor = stats.get('most_wins_constructor', '-')
        top_constructor_count = stats.get('most_wins_constructor_count', 0)
        if top_constructor and top_constructor != '-':
            self._stat_boxes['top_constructor'].setText(f"{top_constructor}\n({top_constructor_count})")
        else:
            self._stat_boxes['top_constructor'].setText('-')

    def _load_track(self, circuit: dict):
        """Load and display track layout image."""
        track_data = circuit.get('track')
        if track_data:
            if isinstance(track_data, memoryview):
                track_data = bytes(track_data)
            pixmap = QPixmap()
            if pixmap.loadFromData(track_data):
                scaled_pixmap = pixmap.scaled(
                    800, 500,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                self._track_label.setPixmap(scaled_pixmap)
            else:
                self._track_label.setText("No Track Layout Available")
                self._track_label.setStyleSheet("""
                    QLabel {
                        background-color: #252542;
                        border-radius: 12px;
                        color: #666;
                        font-size: 16px;
                    }
                """)
        else:
            self._track_label.setText("No Track Layout Available")
            self._track_label.setStyleSheet("""
                QLabel {
                    background-color: #252542;
                    border-radius: 12px;
                    color: #666;
                    font-size: 16px;
                }
            """)

    def _load_history(self, circuit_id: int):
        """Load race history for the circuit."""
        history = self.qm.get_circuit_race_history(circuit_id)

        self._history_table.setRowCount(len(history))

        for row, record in enumerate(history):
            # Year
            year_item = QTableWidgetItem(str(record.get('year', '-')))
            year_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self._history_table.setItem(row, 0, year_item)

            # Grand Prix name
            name_item = QTableWidgetItem(record.get('name', '-'))
            self._history_table.setItem(row, 1, name_item)

            # Winner
            winner = record.get('winner', '-')
            winner_item = QTableWidgetItem(winner)
            if winner != '-':
                winner_item.setForeground(Qt.GlobalColor.green)
            self._history_table.setItem(row, 2, winner_item)

            # Constructor
            constructor_item = QTableWidgetItem(record.get('constructor', '-'))
            constructor_item.setForeground(Qt.GlobalColor.cyan)
            self._history_table.setItem(row, 3, constructor_item)

    # Event handlers

    def _on_back_clicked(self):
        """Handle back button click."""
        self.back_requested.emit()
