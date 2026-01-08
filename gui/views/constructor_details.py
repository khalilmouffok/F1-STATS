"""Constructor detail page"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QGridLayout, QTableWidget, QTableWidgetItem,
    QHeaderView, QScrollArea, QAbstractItemView, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal, QUrl, QSize, QMargins
from PyQt6.QtGui import QFont, QDesktopServices, QPixmap

from database.queries import QueryManager


class CurrentDriverCard(QFrame):

    def __init__(self, driver: dict, parent=None):
        super().__init__(parent)
        self.driver = driver
        self.setObjectName("currentDriverCard")
        self._setup_ui()

    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Driver photo on the left
        photo_data = self.driver.get('photo')
        photo_label = QLabel()
        photo_label.setFixedSize(80, 80)
        photo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        photo_label.setStyleSheet("""
            QLabel {
                background-color: #252542;
                border-radius: 40px;
            }
        """)

        if photo_data:
            if isinstance(photo_data, memoryview):
                photo_data = bytes(photo_data)
            pixmap = QPixmap()
            if pixmap.loadFromData(photo_data):
                scaled_pixmap = pixmap.scaled(
                    76, 76,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                photo_label.setPixmap(scaled_pixmap)

        layout.addWidget(photo_label)

        # Info section on the right
        info_layout = QVBoxLayout()
        info_layout.setSpacing(5)

        # Number
        number = self.driver.get('number') or '-'
        number_label = QLabel(f"#{number}")
        number_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        number_label.setStyleSheet("color: #e10600;")
        info_layout.addWidget(number_label)

        # Nom complet
        forename = self.driver.get('forename', '')
        surname = self.driver.get('surname', '')
        name_label = QLabel(f"{forename} {surname}")
        name_label.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        name_label.setStyleSheet("color: #ffffff;")
        name_label.setWordWrap(True)
        info_layout.addWidget(name_label)

        # Nationalité
        nationality = self.driver.get('nationality', 'Unknown')
        nat_label = QLabel(nationality)
        nat_label.setStyleSheet("color: #888; font-size: 12px;")
        info_layout.addWidget(nat_label)

        info_layout.addStretch()
        layout.addLayout(info_layout, 1)

        # Style de la carte
        self.setStyleSheet("""
            #currentDriverCard {
                background-color: #1a1a2e;
                border: 1px solid #2a2a4a;
                border-radius: 12px;
            }
            #currentDriverCard:hover {
                border-color: #e10600;
                background-color: #1f1f3a;
            }
        """)


class ConstructorDetailsView(QWidget):
   
    back_requested = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.qm = QueryManager()
        self.current_constructor = None
        self.wikipedia_url = None
        self._setup_ui()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # BANNIÈRE EN-TÊTE (fixe, pas dans le scroll) 
        self._banner = self._create_banner()
        main_layout.addWidget(self._banner)

        # ZONE SCROLLABLE pour le reste 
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

        # CONSTRUCTOR PHOTO SECTION
        self._photo_section = self._create_photo_section()
        self._content_layout.addWidget(self._photo_section)

        # CARTES DES DEUX PILOTES ACTUELS
        self._drivers_cards_section = self._create_drivers_cards_section()
        self._content_layout.addWidget(self._drivers_cards_section)

        # STATISTIQUES SAISON RÉCENTE 
        self._season_stats_section = self._create_season_stats_section()
        self._content_layout.addWidget(self._season_stats_section)

        # STATISTIQUES DE CARRIÈRE 
        self._career_stats_section = self._create_career_stats_section()
        self._content_layout.addWidget(self._career_stats_section)

        # HISTORIQUE CHAMPIONNATS 
        self._history_section = self._create_history_section()
        self._content_layout.addWidget(self._history_section)

        # BOUTON MORE (Wikipedia) 
        self._more_btn = self._create_more_button()
        self._content_layout.addWidget(self._more_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        # Espaceur en bas
        self._content_layout.addStretch()

        scroll.setWidget(container)
        main_layout.addWidget(scroll)

    # CRÉATION DES SECTIONS 

    def _create_banner(self) -> QFrame:
        
        # CONSTANTES 
        BANNER_HEIGHT = 100
        BUTTON_SIZE = QSize(40, 40)
        MARGINS = QMargins(20, 10, 20, 10)
        
        #  STYLES 
        STYLES = {
            "banner": """
                QFrame#constructorBanner {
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
                QLabel#constructorName {
                    color: #ffffff;
                    background-color: transparent;
                    border: none;
                    padding: 0;
                    margin: 0;
                }
            """,
            "nationality_label": """
                QLabel#constructorNationality {
                    color: #e10600;
                    background-color: transparent;
                    border: none;
                    padding: 0;
                    margin: 0;
                }
            """
        }
        
        # CRÉATION DU CONTENEUR PRINCIPAL 
        banner = QFrame()
        banner.setObjectName("constructorBanner")
        banner.setFixedHeight(BANNER_HEIGHT)
        banner.setStyleSheet(STYLES["banner"])
        
        # Layout principal
        main_layout = QHBoxLayout(banner)
        main_layout.setContentsMargins(MARGINS)
        main_layout.setSpacing(0)
        
        # BOUTON RETOUR (GAUCHE) 
        back_btn = QPushButton("←")
        back_btn.setObjectName("backBtn")
        back_btn.setFixedSize(BUTTON_SIZE)
        back_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        back_btn.setToolTip("Retour à la liste des constructeurs")
        back_btn.setStyleSheet(STYLES["back_button"])
        back_btn.clicked.connect(self._on_back_clicked)
        
        main_layout.addWidget(back_btn, 0, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        main_layout.addSpacing(15)
        
        # PARTIE CENTRALE 
        center_widget = QWidget()
        center_widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        center_layout = QVBoxLayout(center_widget)
        center_layout.setContentsMargins(0, 0, 0, 0)
        center_layout.setSpacing(0)
        
        # Nom du constructeur (sans effet de surlignage)
        self._name_label = QLabel("Nom du constructeur")
        self._name_label.setObjectName("constructorName")
        self._name_label.setFont(QFont("Arial", 24, QFont.Weight.Bold))
        self._name_label.setStyleSheet(STYLES["name_label"])
        self._name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._name_label.setTextInteractionFlags(Qt.TextInteractionFlag.NoTextInteraction)  # Désactive la sélection
        
        # Nationalité
        self._nationality_label = QLabel("Nationalité")
        self._nationality_label.setObjectName("constructorNationality")
        self._nationality_label.setFont(QFont("Arial", 12))
        self._nationality_label.setStyleSheet(STYLES["nationality_label"])
        self._nationality_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._nationality_label.setTextInteractionFlags(Qt.TextInteractionFlag.NoTextInteraction)
        
        # Espacement vertical entre les labels
        center_layout.addSpacing(5)
        center_layout.addWidget(self._name_label, 0, Qt.AlignmentFlag.AlignCenter)
        center_layout.addSpacing(2)
        center_layout.addWidget(self._nationality_label, 0, Qt.AlignmentFlag.AlignCenter)
        center_layout.addSpacing(5)
        
        # Ajout avec stretching pour centrage
        main_layout.addWidget(center_widget, 1)
        
        # BOUTON FAVORI (DROITE)
        self._favorite_btn = QPushButton("☆")
        self._favorite_btn.setObjectName("favoriteBtn")
        self._favorite_btn.setFixedSize(BUTTON_SIZE)
        self._favorite_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._favorite_btn.setCheckable(True)
        self._favorite_btn.setToolTip("Ajouter aux favoris")
        self._favorite_btn.setStyleSheet(STYLES["favorite_button"])
        self._favorite_btn.toggled.connect(self._on_favorite_toggled)
        
        main_layout.addSpacing(15)
        main_layout.addWidget(self._favorite_btn, 0, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        
        # ACCESSIBILITÉ 
        banner.setAccessibleName("En-tête du constructeur")
        back_btn.setAccessibleName("Bouton retour")
        self._favorite_btn.setAccessibleName("Bouton favori")
        
        return banner

    def _on_favorite_toggled(self, checked: bool) -> None:
        if checked:
            self._favorite_btn.setText("★")
            self._favorite_btn.setToolTip("Retirer des favoris")
        else:
            self._favorite_btn.setText("☆")
            self._favorite_btn.setToolTip("Ajouter aux favoris")

    def _create_photo_section(self) -> QFrame:
        """Create the constructor photo section."""
        section = QFrame()
        section.setStyleSheet("background-color: transparent;")

        layout = QHBoxLayout(section)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)

        # Constructor photo
        self._photo_label = QLabel()
        self._photo_label.setFixedSize(150, 150)
        self._photo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._photo_label.setStyleSheet("""
            QLabel {
                background-color: #1a1a2e;
                border: 2px solid #2a2a4a;
                border-radius: 12px;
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
        info_card.setMinimumHeight(150)

        info_layout = QVBoxLayout(info_card)
        info_layout.setContentsMargins(25, 25, 25, 25)
        info_layout.setSpacing(15)

        # Title
        info_title = QLabel("Constructor Information")
        info_title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        info_title.setStyleSheet("color: #ffffff;")
        info_layout.addWidget(info_title)

        # Info grid
        info_grid = QHBoxLayout()
        info_grid.setSpacing(30)

        self._nationality_info_box = self._create_info_box("Nationality", "-")
        info_grid.addWidget(self._nationality_info_box)

        self._ref_box = self._create_info_box("Reference", "-")
        info_grid.addWidget(self._ref_box)

        info_grid.addStretch()
        info_layout.addLayout(info_grid)
        info_layout.addStretch()

        layout.addWidget(info_card, 1)

        return section

    def _create_info_box(self, label: str, value: str) -> QWidget:
        """Create a small info box with label and value."""
        widget = QWidget()
        box_layout = QVBoxLayout(widget)
        box_layout.setContentsMargins(0, 0, 0, 0)
        box_layout.setSpacing(5)

        value_label = QLabel(value)
        value_label.setObjectName("infoValue")
        value_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        value_label.setStyleSheet("color: #e10600;")
        box_layout.addWidget(value_label)

        text_label = QLabel(label)
        text_label.setStyleSheet("color: #888; font-size: 11px;")
        box_layout.addWidget(text_label)

        return widget

    def _create_drivers_cards_section(self) -> QFrame:
        section = QFrame()
        section.setStyleSheet("background-color: transparent;")

        layout = QVBoxLayout(section)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        # Titre de section
        title = QLabel("Drivers")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #ffffff;")
        layout.addWidget(title)

        # Container pour les 2 cartes côte à côte
        self._drivers_cards_container = QHBoxLayout()
        self._drivers_cards_container.setSpacing(20)
        layout.addLayout(self._drivers_cards_container)

        return section

    def _create_season_stats_section(self) -> QFrame:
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

        # Titre avec année (sera mis à jour dynamiquement)
        self._season_title = QLabel("2024 Season Statistics")
        self._season_title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        self._season_title.setStyleSheet("color: #ffffff;")
        layout.addWidget(self._season_title)

        # Grille de stats saison
        stats_grid = QHBoxLayout()
        stats_grid.setSpacing(15)

        self._season_stat_boxes = {}
        season_stats = [
            ("races", "Races", "#ffffff"),
            ("wins", "Wins", "#ffd700"),
            ("podiums", "Podiums", "#cd7f32"),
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

        # Titre
        title = QLabel("Career Statistics")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #ffffff;")
        layout.addWidget(title)

        # Grille de stats carrière
        stats_grid = QHBoxLayout()
        stats_grid.setSpacing(15)

        self._career_stat_boxes = {}
        career_stats = [
            ("total_races", "Total Races", "#ffffff"),
            ("wins", "Wins", "#ffd700"),
            ("podiums", "Podiums", "#cd7f32"),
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

        # Valeur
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

        # Titre
        title = QLabel("Championship History")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #ffffff;")
        layout.addWidget(title)

        # Tableau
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

    def _create_more_button(self) -> QPushButton:
        btn = QPushButton("MORE")
        btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #666;
                border: 1px solid #2a2a4a;
                border-radius: 15px;
                padding: 8px 25px;
                font-size: 12px;
            }
            QPushButton:hover {
                color: #e10600;
                border-color: #e10600;
            }
        """)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.clicked.connect(self._on_more_clicked)
        return btn

    # CHARGEMENT DES DONNÉES        
    def load_constructor(self, constructor_id: int):
        constructor = self.qm.get_constructor_by_id(constructor_id)
        
        if not constructor:
            return
        
        self.current_constructor = constructor
        self.wikipedia_url = constructor.get('url')

        # Mettre à jour la bannière
        self._name_label.setText(constructor.get('name', 'Unknown'))
        nationality = constructor.get('nationality', 'Unknown')
        self._nationality_label.setText(f"🏴 {nationality}")

        # Load constructor photo
        self._load_photo(constructor)

        # Update info boxes
        self._nationality_info_box.findChild(QLabel, "infoValue").setText(nationality)
        self._ref_box.findChild(QLabel, "infoValue").setText(constructor.get('constructor_ref', '-'))

        # Charger les pilotes actuels
        self._load_current_drivers(constructor_id)

        # Charger les stats saison récente
        self._load_season_statistics(constructor_id)

        # Charger les stats carrière
        self._load_career_statistics(constructor_id)

        # Charger l'historique
        self._load_history(constructor_id)

    def _load_photo(self, constructor: dict):
        """Load and display constructor photo."""
        photo_data = constructor.get('photo')
        if photo_data:
            if isinstance(photo_data, memoryview):
                photo_data = bytes(photo_data)
            pixmap = QPixmap()
            if pixmap.loadFromData(photo_data):
                scaled_pixmap = pixmap.scaled(
                    140, 140,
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
                        border-radius: 12px;
                        color: #666;
                        font-size: 12px;
                    }
                """)
        else:
            self._photo_label.setText("No Photo")
            self._photo_label.setStyleSheet("""
                QLabel {
                    background-color: #1a1a2e;
                    border: 2px solid #2a2a4a;
                    border-radius: 12px;
                    color: #666;
                    font-size: 12px;
                }
            """)

    def _load_current_drivers(self, constructor_id: int):
        # Nettoyer les cartes existantes
        while self._drivers_cards_container.count():
            item = self._drivers_cards_container.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Récupérer les pilotes de la saison la plus récente
        drivers = self.qm.get_constructor_current_drivers(constructor_id)

        if not drivers:
            return

        # Créer une carte pour chaque pilote (max 2)
        for driver in drivers[:2]:
            card = CurrentDriverCard(driver)
            card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            card.setMinimumHeight(150)
            self._drivers_cards_container.addWidget(card)

    def _load_season_statistics(self, constructor_id: int):
        stats = self.qm.get_constructor_season_statistics(constructor_id)

        if stats:
            year = stats.get('year', 'N/A')
            self._season_title.setText(f"{year} Season Statistics")
            
            self._season_stat_boxes['races'].setText(str(stats.get('races', 0)))
            self._season_stat_boxes['wins'].setText(str(stats.get('wins', 0)))
            self._season_stat_boxes['podiums'].setText(str(stats.get('podiums', 0)))
            self._season_stat_boxes['points'].setText(f"{stats.get('points', 0):.0f}")
            
            position = stats.get('position')
            if position:
                pos_text = f"P{position}"
            else:
                pos_text = "-"
            self._season_stat_boxes['position'].setText(pos_text)
        else:
            self._season_title.setText("Season Statistics")
            for key in self._season_stat_boxes:
                self._season_stat_boxes[key].setText("-")

    def _load_career_statistics(self, constructor_id: int):
        stats = self.qm.get_constructor_statistics(constructor_id)

        self._career_stat_boxes['total_races'].setText(str(stats.get('total_races', 0)))
        self._career_stat_boxes['wins'].setText(str(stats.get('wins', 0)))
        self._career_stat_boxes['podiums'].setText(str(stats.get('podiums', 0)))
        self._career_stat_boxes['total_points'].setText(f"{stats.get('total_points', 0):.0f}")
        
        # Compter les titres (positions #1)
        championships = self.qm.get_constructor_championships(constructor_id)
        titles = sum(1 for c in championships if c.get('position') == 1)
        self._career_stat_boxes['championships'].setText(str(titles))

    def _load_history(self, constructor_id: int):
        history = self.qm.get_constructor_championships(constructor_id)

        self._history_table.setRowCount(len(history))

        for row, record in enumerate(history):
            # Année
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

            # Victoires
            wins = record.get('wins', 0)
            wins_item = QTableWidgetItem(str(wins))
            wins_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if wins and wins > 0:
                wins_item.setForeground(Qt.GlobalColor.green)
            self._history_table.setItem(row, 3, wins_item)

    # GESTIONNAIRES D'ÉVÉNEMENTS 

    def _on_back_clicked(self):
        self.back_requested.emit()

    def _on_more_clicked(self):
        if self.wikipedia_url:
            QDesktopServices.openUrl(QUrl(self.wikipedia_url))