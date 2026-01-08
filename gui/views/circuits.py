"""Circuits view"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QScrollArea, QGridLayout, QFrame, QSizePolicy,
    QLineEdit, QDialog
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QFont, QPixmap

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


class CircuitFilterDialog(QDialog):
    """Dialog for applying circuit filters."""

    def __init__(self, parent, countries: list, current_country: str = None):
        super().__init__(parent)
        self.setWindowTitle("Filter Circuits")
        self.setModal(True)
        self.setFixedSize(400, 200)
        self.setStyleSheet("""
            QDialog {
                background-color: #0f1729;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)

        # Title
        title = QLabel("Filter Circuits")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #ffffff;")
        layout.addWidget(title)

        # Country filter
        country_layout = QHBoxLayout()
        country_label = QLabel("Country:")
        country_label.setStyleSheet("color: #888; font-size: 13px; min-width: 100px;")
        country_layout.addWidget(country_label)

        self.country_combo = QComboBox()
        self.country_combo.setStyleSheet(COMBO_STYLE)
        self.country_combo.addItem("All", None)
        for country in countries:
            self.country_combo.addItem(country, country)
        if current_country:
            index = self.country_combo.findData(current_country)
            if index >= 0:
                self.country_combo.setCurrentIndex(index)
        country_layout.addWidget(self.country_combo, 1)
        layout.addLayout(country_layout)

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
        self.country_combo.setCurrentIndex(0)

    def get_filters(self) -> dict:
        return {
            'country': self.country_combo.currentData()
        }


class CircuitCard(QFrame):
    """Big circuit card widget displaying circuit information with lazy image loading."""

    clicked = pyqtSignal(int)

    def __init__(self, circuit: dict, query_manager=None):
        super().__init__()
        self.circuit = circuit
        self.qm = query_manager
        self._track_loaded = False
        self._track_label = None
        self.setObjectName("circuitCard")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setMinimumHeight(450)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(12)

        # Circuit name (large)
        name = QLabel(self.circuit.get('name', 'Unknown Circuit'))
        name.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        name.setStyleSheet("color: #ffffff;")
        name.setWordWrap(True)
        layout.addWidget(name)

        # Location
        location = self.circuit.get('location', '')
        country = self.circuit.get('country', '')
        location_text = f"{location}, {country}" if location and country else location or country or '-'
        location_label = QLabel(location_text)
        location_label.setStyleSheet("color: #e10600; font-size: 14px; font-weight: bold;")
        layout.addWidget(location_label)

        # Separator line
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet("background-color: #2a2a4a;")
        separator.setFixedHeight(1)
        layout.addWidget(separator)

        # Info row
        info_layout = QHBoxLayout()
        info_layout.setSpacing(30)

        # Altitude
        alt = self.circuit.get('alt')
        if alt is not None:
            alt_widget = self._create_info_item("Altitude", f"{alt}m")
            info_layout.addWidget(alt_widget)

        # Coordinates
        lat = self.circuit.get('lat')
        lng = self.circuit.get('lng')
        if lat is not None and lng is not None:
            coords_widget = self._create_info_item("Coordinates", f"{lat:.2f}, {lng:.2f}")
            info_layout.addWidget(coords_widget)

        # Circuit ref
        circuit_ref = self.circuit.get('circuit_ref', '')
        if circuit_ref:
            ref_widget = self._create_info_item("Reference", circuit_ref)
            info_layout.addWidget(ref_widget)

        info_layout.addStretch()
        layout.addLayout(info_layout)

        # Track image placeholder (will be lazy loaded)
        self._track_label = QLabel()
        self._track_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._track_label.setMinimumHeight(300)
        self._track_label.setStyleSheet("color: #666; font-size: 12px;")
        layout.addWidget(self._track_label)

        # Load track immediately if data is present, otherwise will be lazy loaded
        track_data = self.circuit.get('track')
        if track_data:
            self._load_track_image(track_data)

        layout.addStretch()

        self.setStyleSheet("""
            #circuitCard {
                background-color: #1a1a2e;
                border: 1px solid #2a2a4a;
                border-radius: 12px;
            }
            #circuitCard:hover {
                border-color: #e10600;
                background-color: #1f1f3a;
            }
        """)

    def _create_info_item(self, label: str, value: str) -> QWidget:
        """Create a small info item with label and value."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)

        label_widget = QLabel(label)
        label_widget.setStyleSheet("color: #666; font-size: 11px;")
        layout.addWidget(label_widget)

        value_widget = QLabel(str(value))
        value_widget.setStyleSheet("color: #888; font-size: 13px;")
        layout.addWidget(value_widget)

        return widget

    def _load_track_image(self, track_data):
        """Load and display track image."""
        if self._track_loaded:
            return
        self._track_loaded = True

        if isinstance(track_data, memoryview):
            track_data = bytes(track_data)

        pixmap = QPixmap()
        if pixmap.loadFromData(track_data):
            scaled_pixmap = pixmap.scaled(
                484, 396,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self._track_label.setPixmap(scaled_pixmap)
        else:
            self._track_label.setText("Track image unavailable")

    def load_track_lazy(self):
        """Lazy load the track image from database."""
        if self._track_loaded or not self.qm:
            return
        circuit_id = self.circuit.get('circuit_id')
        if circuit_id:
            track_data = self.qm.get_circuit_track_image(circuit_id)
            if track_data:
                self._load_track_image(track_data)
            else:
                self._track_loaded = True
                self._track_label.setText("")

    def showEvent(self, event):
        """Load track image when card becomes visible."""
        super().showEvent(event)
        if not self._track_loaded:
            # Use a timer to defer loading slightly for smoother scrolling
            QTimer.singleShot(50, self.load_track_lazy)

    def mousePressEvent(self, event):
        """Handle click to emit signal."""
        if event.button() == Qt.MouseButton.LeftButton:
            circuit_id = self.circuit.get('circuit_id')
            if circuit_id:
                self.clicked.emit(circuit_id)
        super().mousePressEvent(event)


class CircuitsView(QWidget):
    """Circuits page with season filter and big card layout."""

    circuit_selected = pyqtSignal(int)

    def __init__(self):
        super().__init__()
        self.qm = QueryManager()
        self.current_year = 2025
        self.show_all = False

        # Search and filter state
        self._search_term = None
        self._filter_country = None

        # Search debounce timer
        self._search_timer = QTimer()
        self._search_timer.setSingleShot(True)
        self._search_timer.timeout.connect(self._perform_search)

        self._setup_ui()
        self._load_seasons()
        self._load_circuits()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        # Header
        header = QLabel("Circuits")
        header.setFont(QFont("Arial", 24, QFont.Weight.Bold))
        header.setStyleSheet("color: #ffffff;")
        layout.addWidget(header)

        # Controls row
        controls = QHBoxLayout()
        controls.setSpacing(10)

        # Season selector
        self.season_combo = QComboBox()
        self.season_combo.setFixedWidth(120)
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
        self.search_input.setPlaceholderText("Search by circuit name...")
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

        # Active filters label (only visible in All mode)
        self.active_filters_label = QLabel()
        self.active_filters_label.setStyleSheet("color: #e10600; font-size: 12px;")
        self.active_filters_label.setVisible(False)
        controls.addWidget(self.active_filters_label)

        controls.addStretch()
        layout.addLayout(controls)

        # Scroll area for cards
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        self.card_container = QWidget()
        self.card_layout = QGridLayout(self.card_container)
        self.card_layout.setSpacing(20)
        self.card_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.scroll.setWidget(self.card_container)

        layout.addWidget(self.scroll, 1)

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

    def _load_circuits(self):
        """Load circuits based on current selection."""
        if self._search_term or self._filter_country:
            # Use filtered query when search or filter is active
            circuits = self.qm.filter_circuits(
                search_term=self._search_term,
                country=self._filter_country
            )
        elif self.show_all:
            circuits = self.qm.get_all_circuits()
        else:
            circuits = self.qm.get_circuits_by_season(self.current_year)
        self._display_cards(circuits)

    def _display_cards(self, circuits: list):
        """Display circuits as big cards in a grid (3 per row)."""
        # Clear existing cards
        while self.card_layout.count():
            item = self.card_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Add circuit cards (3 per row)
        cols = 3
        for i, circuit in enumerate(circuits):
            # Pass query manager for lazy loading of track images
            card = CircuitCard(circuit, query_manager=self.qm)
            card.clicked.connect(self._on_card_clicked)
            row = i // cols
            col = i % cols
            self.card_layout.addWidget(card, row, col)

        # Add stretch to fill remaining columns in last row if needed
        remaining = len(circuits) % cols
        if remaining > 0:
            last_row = len(circuits) // cols
            for col in range(remaining, cols):
                spacer = QWidget()
                spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
                self.card_layout.addWidget(spacer, last_row, col)

    def _on_card_clicked(self, circuit_id: int):
        """Handle card click."""
        self.circuit_selected.emit(circuit_id)

    def _on_season_changed(self, text: str):
        """Handle season selection change."""
        if text:
            self.show_all = False
            self.current_year = int(text)
            # Hide search and filter controls in season mode
            self.search_input.setVisible(False)
            self.filter_btn.setVisible(False)
            self.active_filters_label.setVisible(False)
            # Clear search and filter state
            self.search_input.clear()
            self._search_term = None
            self._filter_country = None
            self.filter_btn.setChecked(False)
            self._update_button_styles()
            self._load_circuits()

    def _on_all_clicked(self):
        """Handle All button click."""
        self.show_all = True
        # Show search and filter controls in All mode
        self.search_input.setVisible(True)
        self.filter_btn.setVisible(True)
        self._update_button_styles()
        self._load_circuits()

    def _on_search_changed(self, text: str):
        """Handle search input change with debouncing."""
        self._search_timer.stop()
        self._search_timer.start(300)

    def _perform_search(self):
        """Execute the search after debounce."""
        self._search_term = self.search_input.text().strip() or None
        self._load_circuits()

    def _on_filter_clicked(self):
        """Open the filter dialog."""
        countries = self.qm.get_circuit_countries()

        dialog = CircuitFilterDialog(
            self,
            countries,
            self._filter_country
        )

        if dialog.exec():
            filters = dialog.get_filters()
            self._filter_country = filters['country']
            self._update_active_filters_label()
            self._load_circuits()

        # Update button checked state
        self.filter_btn.setChecked(self._filter_country is not None)

    def _update_active_filters_label(self):
        """Update the label showing active filters."""
        if self._filter_country:
            self.active_filters_label.setText(f"Country: {self._filter_country}")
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
