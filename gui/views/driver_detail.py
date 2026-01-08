"""Driver detail page"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QScrollArea, QTableWidget, QTableWidgetItem,
    QHeaderView, QAbstractItemView, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal, QSize, QMargins
from PyQt6.QtGui import QFont, QPixmap

from database.queries import QueryManager


class DriverDetailView(QWidget):
    """Driver profile page"""

    back_requested = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.qm = QueryManager()
        self.current_driver = None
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
        self._content_layout.setContentsMargins(30, 25, 30, 30)
        self._content_layout.setSpacing(20)

        # Driver photo section
        self._photo_section = self._create_photo_section()
        self._content_layout.addWidget(self._photo_section)

        # Season statistics section
        self._season_stats_section = self._create_season_stats_section()
        self._content_layout.addWidget(self._season_stats_section)

        # Career statistics section
        self._career_stats_section = self._create_career_stats_section()
        self._content_layout.addWidget(self._career_stats_section)

        # Championship history section
        self._history_section = self._create_history_section()
        self._content_layout.addWidget(self._history_section)

        # Spacer at bottom
        self._content_layout.addStretch()

        scroll.setWidget(container)
        main_layout.addWidget(scroll)

    def _create_banner(self) -> QFrame:
        """Banner header with driver info"""
        BANNER_HEIGHT = 100
        BUTTON_SIZE = QSize(40, 40)
        MARGINS = QMargins(20, 10, 20, 10)

        STYLES = {
            "banner": """
                QFrame#driverBanner {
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
            "favorite_button": """
                QPushButton#favoriteBtn {
                    background-color: transparent;
                    color: #666;
                    border: 2px solid #444;
                    border-radius: 20px;
                    font-size: 18px;
                    padding: 0;
                }
                QPushButton#favoriteBtn:hover {
                    color: #ffd700;
                    border-color: #ffd700;
                }
                QPushButton#favoriteBtn:checked {
                    color: #ffd700;
                    border-color: #ffd700;
                    background-color: rgba(255, 215, 0, 0.1);
                }
            """,
            "name_label": """
                QLabel#driverName {
                    color: #ffffff;
                    background-color: transparent;
                    border: none;
                    padding: 0;
                    margin: 0;
                }
            """,
            "info_label": """
                QLabel#driverInfo {
                    color: #e10600;
                    background-color: transparent;
                    border: none;
                    padding: 0;
                    margin: 0;
                }
            """
        }

        banner = QFrame()
        banner.setObjectName("driverBanner")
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
        back_btn.setToolTip("Back to drivers list")
        back_btn.setStyleSheet(STYLES["back_button"])
        back_btn.clicked.connect(self._on_back_clicked)

        main_layout.addWidget(back_btn, 0, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        main_layout.addSpacing(15)

        # Center section
        center_widget = QWidget()
        center_widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        center_layout = QVBoxLayout(center_widget)
        center_layout.setContentsMargins(0, 0, 0, 0)
        center_layout.setSpacing(0)

        # Driver name
        self._name_label = QLabel("Driver Name")
        self._name_label.setObjectName("driverName")
        self._name_label.setFont(QFont("Arial", 24, QFont.Weight.Bold))
        self._name_label.setStyleSheet(STYLES["name_label"])
        self._name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._name_label.setTextInteractionFlags(Qt.TextInteractionFlag.NoTextInteraction)

        # Driver info (code, number, nationality)
        self._info_label = QLabel("Code | #Number | Nationality")
        self._info_label.setObjectName("driverInfo")
        self._info_label.setFont(QFont("Arial", 12))
        self._info_label.setStyleSheet(STYLES["info_label"])
        self._info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._info_label.setTextInteractionFlags(Qt.TextInteractionFlag.NoTextInteraction)

        center_layout.addSpacing(5)
        center_layout.addWidget(self._name_label, 0, Qt.AlignmentFlag.AlignCenter)
        center_layout.addSpacing(2)
        center_layout.addWidget(self._info_label, 0, Qt.AlignmentFlag.AlignCenter)
        center_layout.addSpacing(5)

        main_layout.addWidget(center_widget, 1)

        # Favorite button (right)
        self._favorite_btn = QPushButton("☆")
        self._favorite_btn.setObjectName("favoriteBtn")
        self._favorite_btn.setFixedSize(BUTTON_SIZE)
        self._favorite_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._favorite_btn.setCheckable(True)
        self._favorite_btn.setToolTip("Add to favorites")
        self._favorite_btn.setStyleSheet(STYLES["favorite_button"])
        self._favorite_btn.toggled.connect(self._on_favorite_toggled)

        main_layout.addSpacing(15)
        main_layout.addWidget(self._favorite_btn, 0, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        return banner

    def _create_photo_section(self) -> QFrame:
        """Create the driver photo section with constructor info."""
        section = QFrame()
        section.setStyleSheet("background-color: transparent;")

        layout = QHBoxLayout(section)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)

        # Driver photo container
        self._photo_label = QLabel()
        self._photo_label.setFixedSize(200, 200)
        self._photo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._photo_label.setStyleSheet("""
            QLabel {
                background-color: #1a1a2e;
                border: 2px solid #2a2a4a;
                border-radius: 100px;
            }
        """)
        layout.addWidget(self._photo_label)

        # Info card next to photo
        info_card = QFrame()
        info_card.setStyleSheet("""
            QFrame {
                background-color: #1a1a2e;
                border-radius: 12px;
            }
        """)
        info_card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        info_card.setMinimumHeight(200)

        info_layout = QVBoxLayout(info_card)
        info_layout.setContentsMargins(25, 25, 25, 25)
        info_layout.setSpacing(15)

        # Title
        info_title = QLabel("Driver Information")
        info_title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        info_title.setStyleSheet("color: #ffffff;")
        info_layout.addWidget(info_title)

        # Info grid
        info_grid = QHBoxLayout()
        info_grid.setSpacing(30)

        self._dob_box = self._create_info_box("Date of Birth", "-")
        info_grid.addWidget(self._dob_box)

        self._nationality_box = self._create_info_box("Nationality", "-")
        info_grid.addWidget(self._nationality_box)

        self._number_box = self._create_info_box("Number", "-")
        info_grid.addWidget(self._number_box)

        self._code_box = self._create_info_box("Code", "-")
        info_grid.addWidget(self._code_box)

        info_grid.addStretch()
        info_layout.addLayout(info_grid)
        info_layout.addStretch()

        layout.addWidget(info_card, 1)

        # Constructor card on the right
        constructor_card = QFrame()
        constructor_card.setStyleSheet("""
            QFrame {
                background-color: #1a1a2e;
                border-radius: 12px;
            }
        """)
        constructor_card.setFixedWidth(200)
        constructor_card.setMinimumHeight(200)

        constructor_layout = QVBoxLayout(constructor_card)
        constructor_layout.setContentsMargins(20, 20, 20, 20)
        constructor_layout.setSpacing(10)
        constructor_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Constructor photo
        self._constructor_photo_label = QLabel()
        self._constructor_photo_label.setFixedSize(100, 100)
        self._constructor_photo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._constructor_photo_label.setStyleSheet("""
            QLabel {
                background-color: #252542;
                border-radius: 8px;
            }
        """)
        constructor_layout.addWidget(self._constructor_photo_label, 0, Qt.AlignmentFlag.AlignCenter)

        # Constructor name
        self._constructor_name_label = QLabel("-")
        self._constructor_name_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        self._constructor_name_label.setStyleSheet("color: #ffffff;")
        self._constructor_name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._constructor_name_label.setWordWrap(True)
        constructor_layout.addWidget(self._constructor_name_label)

        # Constructor label
        constructor_label = QLabel("Constructor")
        constructor_label.setStyleSheet("color: #888; font-size: 10px;")
        constructor_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        constructor_layout.addWidget(constructor_label)

        layout.addWidget(constructor_card)

        return section

    def _create_info_box(self, label: str, value: str) -> QWidget:
        """Create a small info box with label and value."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)

        value_label = QLabel(value)
        value_label.setObjectName("infoValue")
        value_label.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        value_label.setStyleSheet("color: #e10600;")
        layout.addWidget(value_label)

        text_label = QLabel(label)
        text_label.setStyleSheet("color: #888; font-size: 11px;")
        layout.addWidget(text_label)

        return widget

    def _create_season_stats_section(self) -> QFrame:
        """Create the season statistics section."""
        section = QFrame()
        section.setStyleSheet("""
            QFrame {
                background-color: #1a1a2e;
                border-radius: 12px;
            }
        """)

        layout = QVBoxLayout(section)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Title with year (updated dynamically)
        self._season_title = QLabel("2024 Season Statistics")
        self._season_title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        self._season_title.setStyleSheet("color: #ffffff;")
        layout.addWidget(self._season_title)

        # Stats grid
        stats_grid = QHBoxLayout()
        stats_grid.setSpacing(15)

        self._season_stat_boxes = {}
        season_stats = [
            ("races", "Races", "#ffffff"),
            ("wins", "Wins", "#ffd700"),
            ("podiums", "Podiums", "#cd7f32"),
            ("poles", "Poles", "#00d4ff"),
            ("points", "Points", "#e10600"),
            ("position", "Championship", "#9b59b6"),
        ]

        for key, label_text, color in season_stats:
            stat_box = self._create_stat_box(label_text, "0", color)
            stats_grid.addWidget(stat_box)
            value_label = stat_box.findChild(QLabel, "statValue")
            self._season_stat_boxes[key] = value_label

        layout.addLayout(stats_grid)
        return section

    def _create_career_stats_section(self) -> QFrame:
        """Create the career statistics section."""
        section = QFrame()
        section.setStyleSheet("""
            QFrame {
                background-color: #1a1a2e;
                border-radius: 12px;
            }
        """)

        layout = QVBoxLayout(section)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Title
        title = QLabel("Career Statistics")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #ffffff;")
        layout.addWidget(title)

        # Stats grid
        stats_grid = QHBoxLayout()
        stats_grid.setSpacing(15)

        self._career_stat_boxes = {}
        career_stats = [
            ("total_races", "Total Races", "#ffffff"),
            ("wins", "Wins", "#ffd700"),
            ("podiums", "Podiums", "#cd7f32"),
            ("poles", "Pole Positions", "#00d4ff"),
            ("total_points", "Total Points", "#ffffff"),
            ("championships", "Titles", "#9b59b6"),
        ]

        for key, label_text, color in career_stats:
            stat_box = self._create_stat_box(label_text, "0", color)
            stats_grid.addWidget(stat_box)
            value_label = stat_box.findChild(QLabel, "statValue")
            self._career_stat_boxes[key] = value_label

        layout.addLayout(stats_grid)
        return section

    def _create_stat_box(self, label: str, value: str, color: str) -> QFrame:
        """Create a stat box with value and label."""
        box = QFrame()
        box.setStyleSheet("""
            QFrame {
                background-color: #252542;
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
        value_label.setFont(QFont("Arial", 26, QFont.Weight.Bold))
        value_label.setStyleSheet(f"color: {color};")
        value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(value_label)

        # Label
        text_label = QLabel(label)
        text_label.setStyleSheet("color: #888; font-size: 11px;")
        text_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(text_label)

        return box

    def _create_history_section(self) -> QFrame:
        """Create the championship history section."""
        section = QFrame()
        section.setStyleSheet("""
            QFrame {
                background-color: #1a1a2e;
                border-radius: 12px;
            }
        """)

        layout = QVBoxLayout(section)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Title
        title = QLabel("Championship History")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #ffffff;")
        layout.addWidget(title)

        # Table
        self._history_table = QTableWidget()
        self._history_table.setColumnCount(4)
        self._history_table.setHorizontalHeaderLabels(["Year", "Position", "Points", "Wins"])

        self._history_table.setStyleSheet("""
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
        self._history_table.setMinimumHeight(250)
        self._history_table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        header = self._history_table.horizontalHeader()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        layout.addWidget(self._history_table)
        return section

    # Data loading methods

    def load_driver(self, driver_id: int):
        """Load and display driver data."""
        driver = self.qm.get_driver_by_id(driver_id)

        if not driver:
            return

        self.current_driver = driver

        # Update banner
        self._name_label.setText(f"{driver.get('forename', '')} {driver.get('surname', '')}")

        code = driver.get('code') or '-'
        number = driver.get('number') or '-'
        nationality = driver.get('nationality') or 'Unknown'
        self._info_label.setText(f"{code} | #{number} | {nationality}")

        # Load photo
        self._load_photo(driver)

        # Update info boxes
        self._update_info_boxes(driver)

        # Load constructor info
        self._load_constructor(driver_id)

        # Load season statistics
        self._load_season_statistics(driver_id)

        # Load career statistics
        self._load_career_statistics(driver_id)

        # Load championship history
        self._load_history(driver_id)

    def _load_photo(self, driver: dict):
        """Load and display driver photo."""
        photo_data = driver.get('photo')
        if photo_data:
            if isinstance(photo_data, memoryview):
                photo_data = bytes(photo_data)
            pixmap = QPixmap()
            if pixmap.loadFromData(photo_data):
                scaled_pixmap = pixmap.scaled(
                    196, 196,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                self._photo_label.setPixmap(scaled_pixmap)
            else:
                self._photo_label.setText("No Photo")
                self._photo_label.setStyleSheet("""
                    QLabel {
                        background-color: #1a1a2e;
                        border: 2px solid #2a2a4a;
                        border-radius: 100px;
                        color: #666;
                        font-size: 14px;
                    }
                """)
        else:
            self._photo_label.setText("No Photo")
            self._photo_label.setStyleSheet("""
                QLabel {
                    background-color: #1a1a2e;
                    border: 2px solid #2a2a4a;
                    border-radius: 100px;
                    color: #666;
                    font-size: 14px;
                }
            """)

    def _update_info_boxes(self, driver: dict):
        """Update the info boxes with driver data."""
        dob = driver.get('dob')
        dob_str = str(dob) if dob else '-'
        self._dob_box.findChild(QLabel, "infoValue").setText(dob_str)

        nationality = driver.get('nationality') or '-'
        self._nationality_box.findChild(QLabel, "infoValue").setText(nationality)

        number = driver.get('number')
        number_str = f"#{number}" if number else '-'
        self._number_box.findChild(QLabel, "infoValue").setText(number_str)

        code = driver.get('code') or '-'
        self._code_box.findChild(QLabel, "infoValue").setText(code)

    def _load_constructor(self, driver_id: int):
        """Load and display driver's current constructor."""
        constructor = self.qm.get_driver_current_constructor(driver_id)

        if constructor:
            # Update constructor name
            self._constructor_name_label.setText(constructor.get('name', '-'))

            # Load constructor photo
            photo_data = constructor.get('photo')
            if photo_data:
                if isinstance(photo_data, memoryview):
                    photo_data = bytes(photo_data)
                pixmap = QPixmap()
                if pixmap.loadFromData(photo_data):
                    scaled_pixmap = pixmap.scaled(
                        90, 90,
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation
                    )
                    self._constructor_photo_label.setPixmap(scaled_pixmap)
                else:
                    self._constructor_photo_label.setText("-")
            else:
                self._constructor_photo_label.setText("-")
        else:
            self._constructor_name_label.setText("-")
            self._constructor_photo_label.setText("-")

    def _load_season_statistics(self, driver_id: int):
        """Load season statistics for the driver."""
        # Get latest season for this driver
        latest_year = self.qm.get_driver_latest_season(driver_id)
        stats = self.qm.get_driver_season_statistics(driver_id, latest_year)

        if stats:
            self._season_title.setText(f"{latest_year} Season Statistics")

            self._season_stat_boxes['races'].setText(str(stats.get('total_races', 0)))
            self._season_stat_boxes['wins'].setText(str(stats.get('wins', 0)))
            self._season_stat_boxes['podiums'].setText(str(stats.get('podiums', 0)))
            self._season_stat_boxes['poles'].setText(str(stats.get('pole_positions', 0)))
            self._season_stat_boxes['points'].setText(f"{stats.get('total_points', 0):.0f}")

            # Get championship position for that year
            championships = self.qm.get_driver_championships(driver_id)
            season_champ = next((c for c in championships if c.get('year') == latest_year), None)
            if season_champ and season_champ.get('position'):
                self._season_stat_boxes['position'].setText(f"P{season_champ['position']}")
            else:
                self._season_stat_boxes['position'].setText("-")
        else:
            self._season_title.setText("Season Statistics")
            for key in self._season_stat_boxes:
                self._season_stat_boxes[key].setText("-")

    def _load_career_statistics(self, driver_id: int):
        """Load career statistics for the driver."""
        stats = self.qm.get_driver_statistics(driver_id)

        self._career_stat_boxes['total_races'].setText(str(stats.get('total_races', 0)))
        self._career_stat_boxes['wins'].setText(str(stats.get('wins', 0)))
        self._career_stat_boxes['podiums'].setText(str(stats.get('podiums', 0)))
        self._career_stat_boxes['poles'].setText(str(stats.get('pole_positions', 0)))
        self._career_stat_boxes['total_points'].setText(f"{stats.get('total_points', 0):.0f}")

        # Count titles (position #1)
        championships = self.qm.get_driver_championships(driver_id)
        titles = sum(1 for c in championships if c.get('position') == 1)
        self._career_stat_boxes['championships'].setText(str(titles))

    def _load_history(self, driver_id: int):
        """Load championship history for the driver."""
        history = self.qm.get_driver_championships(driver_id)

        self._history_table.setRowCount(len(history))

        for row, record in enumerate(history):
            # Year
            year_item = QTableWidgetItem(str(record.get('year', '-')))
            year_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self._history_table.setItem(row, 0, year_item)

            # Position
            position = record.get('position')
            pos_item = QTableWidgetItem(str(position) if position else '-')
            pos_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if position == 1:
                pos_item.setForeground(Qt.GlobalColor.yellow)
            elif position and position <= 3:
                pos_item.setForeground(Qt.GlobalColor.cyan)
            self._history_table.setItem(row, 1, pos_item)

            # Points
            points = record.get('points', 0)
            points_item = QTableWidgetItem(f"{points:.0f}")
            points_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self._history_table.setItem(row, 2, points_item)

            # Wins
            wins = record.get('wins', 0)
            wins_item = QTableWidgetItem(str(wins))
            wins_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if wins and wins > 0:
                wins_item.setForeground(Qt.GlobalColor.green)
            self._history_table.setItem(row, 3, wins_item)

    # Event handlers

    def _on_back_clicked(self):
        """Handle back button click."""
        self.back_requested.emit()

    def _on_favorite_toggled(self, checked: bool):
        """Handle favorite button toggle."""
        if checked:
            self._favorite_btn.setText("★")
            self._favorite_btn.setToolTip("Remove from favorites")
        else:
            self._favorite_btn.setText("☆")
            self._favorite_btn.setToolTip("Add to favorites")
