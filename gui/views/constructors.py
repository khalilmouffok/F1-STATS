"""Constructors list view"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QScrollArea, QGridLayout, QTableWidget,
    QTableWidgetItem, QFrame, QStackedWidget, QHeaderView,
    QLineEdit, QDialog
)
from PyQt6.QtCore import Qt, pyqtSignal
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


class FilterDialog(QDialog):
    """Filter dialog"""

    def __init__(self, parent, nationalities: list, current_nationality: str = None):
        super().__init__(parent)
        self.setWindowTitle("Filter Constructors")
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
        title = QLabel("Filter Constructors")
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

    def get_filters(self) -> dict:
        return {
            'nationality': self.nationality_combo.currentData()
        }


class ConstructorCard(QFrame):
    """
    Carte individuelle représentant un constructeur.
    """

    # Signal émis au clic avec constructor_id
    clicked = pyqtSignal(int)

    def __init__(self, constructor: dict):
        """Initialise la carte du constructeur."""
        super().__init__()
        self.constructor = constructor
        self.setObjectName("constructorCard")
        self.setMinimumHeight(160)
        self.setMaximumHeight(160)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._setup_ui()

    def _setup_ui(self):
        """Configure l'interface de la carte."""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)

        # Constructor photo on the left
        photo_data = self.constructor.get('photo')
        if photo_data:
            if isinstance(photo_data, memoryview):
                photo_data = bytes(photo_data)
            photo_label = QLabel()
            pixmap = QPixmap()
            if pixmap.loadFromData(photo_data):
                scaled_pixmap = pixmap.scaled(
                    80, 80,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                photo_label.setPixmap(scaled_pixmap)
                photo_label.setFixedSize(80, 80)
                photo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                layout.addWidget(photo_label)

        # Info section on the right
        info_layout = QVBoxLayout()
        info_layout.setSpacing(5)

        # Nom du constructeur
        name = QLabel(self.constructor.get('name', 'Unknown'))
        name.setFont(QFont("Arial", 13, QFont.Weight.Bold))
        name.setStyleSheet("color: #ffffff;")
        name.setWordWrap(True)
        info_layout.addWidget(name)

        # Nationalité du constructeur
        nationality = self.constructor.get('nationality') or 'Unknown'
        nat_label = QLabel(nationality)
        nat_label.setStyleSheet("color: #e10600; font-size: 12px;")
        info_layout.addWidget(nat_label)

        # Référence (identifiant technique)
        ref = self.constructor.get('constructor_ref', '-')
        ref_label = QLabel(ref)
        ref_label.setStyleSheet("color: #666; font-size: 10px;")
        info_layout.addWidget(ref_label)

        info_layout.addStretch()
        layout.addLayout(info_layout, 1)

        # Style de la carte avec effet hover
        self.setStyleSheet("""
            #constructorCard {
                background-color: #1a1a2e;
                border: 1px solid #2a2a4a;
                border-radius: 8px;
            }
            #constructorCard:hover {
                border-color: #e10600;
                background-color: #1f1f3a;
            }
        """)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            constructor_id = self.constructor.get('constructor_id')
            if constructor_id:
                self.clicked.emit(constructor_id)
        super().mousePressEvent(event)


class ConstructorsView(QWidget):
    """
    Vue principale des constructeurs avec filtre saison et grille de cartes.
    Affiche aussi une table complète en mode "All".
    """
    
    # Signal pour la navigation vers les détails
    constructor_selected = pyqtSignal(int)

    def __init__(self):
        """Initialise la vue des constructeurs."""
        super().__init__()

        # QueryManager pour accéder aux données
        self.qm = QueryManager()

        # État de la vue
        self.current_year = 2025  # Saison par défaut
        self.show_all = False     # Mode "tous les constructeurs"

        # Filter and search state
        self._search_term = None
        self._filter_nationality = None

        # Search debounce timer
        from PyQt6.QtCore import QTimer
        self._search_timer = QTimer()
        self._search_timer.setSingleShot(True)
        self._search_timer.timeout.connect(self._perform_search)

        # Construction de l'interface
        self._setup_ui()
        self._load_seasons()
        self._load_constructors()

    def _setup_ui(self):
        """Configure l'interface utilisateur."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        # EN-TÊTE
        header = QLabel("Constructors")
        header.setFont(QFont("Arial", 24, QFont.Weight.Bold))
        header.setStyleSheet("color: #ffffff;")
        layout.addWidget(header)

        # BARRE DE CONTRÔLES 
        controls = QHBoxLayout()
        controls.setSpacing(10) 

        # Sélecteur de saison   
        self.season_combo = QComboBox()
        self.season_combo.setFixedWidth(120)
        self.season_combo.currentTextChanged.connect(self._on_season_changed)
        controls.addWidget(self.season_combo)

        # Bouton "All" pour voir tous les constructeurs
        self.all_btn = QPushButton("All")
        self.all_btn.setObjectName("filterBtn")
        self.all_btn.setFixedWidth(80)
        self.all_btn.clicked.connect(self._on_all_clicked)
        controls.addWidget(self.all_btn)

        # Search bar (only visible in All mode) - positioned right after All button
        self.search_input = QLineEdit()
        self.search_input.setStyleSheet(SEARCH_STYLE)
        self.search_input.setPlaceholderText("Search by constructor name...")
        self.search_input.setFixedWidth(250)
        self.search_input.textChanged.connect(self._on_search_changed)
        self.search_input.setVisible(False)
        controls.addWidget(self.search_input)

        # Filter button (only visible in All mode) - separate from search bar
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

        # ZONE D'AFFICHAGE (Stack: Cartes ou Table) 
        self.stack = QStackedWidget()
        layout.addWidget(self.stack, 1)

        # Vue Cartes (grille scrollable) 
        self.card_scroll = QScrollArea()
        self.card_scroll.setWidgetResizable(True)
        self.card_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.card_scroll.setStyleSheet("""
            QScrollArea { 
                border: none; 
                background: transparent; 
            }
        """)

        self.card_container = QWidget()
        self.card_layout = QGridLayout(self.card_container)
        self.card_layout.setSpacing(15)
        self.card_layout.setContentsMargins(0, 0, 0, 0)
        # Set equal column stretch for 5 columns
        for i in range(5):
            self.card_layout.setColumnStretch(i, 1)
        self.card_scroll.setWidget(self.card_container)
        self.stack.addWidget(self.card_scroll)

        # Vue Table (pour "All") 
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Name", "Nationality", "Reference"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.doubleClicked.connect(self._on_table_double_click)
        self.stack.addWidget(self.table)

        # Style initial des boutons
        self._update_button_styles()

    def _load_seasons(self):
        """Charge les saisons disponibles dans le ComboBox."""
        years = self.qm.get_years()
        
        # Bloquer les signaux pendant le remplissage
        self.season_combo.blockSignals(True)
        self.season_combo.clear()
        
        for year in years:
            self.season_combo.addItem(str(year))
        
        # Sélectionner 2024 par défaut si disponible
        index = self.season_combo.findText("2024")
        if index >= 0:
            self.season_combo.setCurrentIndex(index)
            self.current_year = 2024
        elif years:
            self.current_year = years[0]
        
        self.season_combo.blockSignals(False)

    def _load_constructors(self):
        """
        Charge les constructeurs selon le mode actuel.
        """
        if self.show_all:
            # Mode "All": tous les constructeurs in table with optional filters
            if self._search_term or self._filter_nationality:
                constructors = self.qm.filter_constructors(
                    nationality=self._filter_nationality,
                    name=self._search_term
                )
            else:
                constructors = self.qm.get_all_constructors(limit=500)
            self._display_table(constructors)
            self.stack.setCurrentWidget(self.table)
        else:
            # Mode saison: constructeurs de l'année en cartes
            constructors = self.qm.get_constructors_by_season(self.current_year)
            self._display_cards(constructors)
            self.stack.setCurrentWidget(self.card_scroll)

    def _display_cards(self, constructors: list):
        """
        Affiche les constructeurs sous forme de cartes dans une grille.
        """
        # Nettoyer la grille existante
        while self.card_layout.count():
            item = self.card_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Créer et ajouter les cartes
        cols = 5  # 3 cartes par ligne
        for i, constructor in enumerate(constructors):
            card = ConstructorCard(constructor)
            # Connecter le signal de la carte au signal de la vue
            card.clicked.connect(self._on_card_clicked)
            
            row = i // cols
            col = i % cols
            self.card_layout.addWidget(card, row, col)

    def _display_table(self, constructors: list):
        """
        Affiche les constructeurs dans un tableau.
        """
        self.table.setRowCount(len(constructors))
        
        for i, constructor in enumerate(constructors):
            # Stocker l'ID dans la première colonne pour récupération au double-clic
            name_item = QTableWidgetItem(constructor.get('name', '-'))
            name_item.setData(Qt.ItemDataRole.UserRole, constructor.get('constructor_id'))
            self.table.setItem(i, 0, name_item)
            
            self.table.setItem(i, 1, QTableWidgetItem(
                constructor.get('nationality') or '-'
            ))
            self.table.setItem(i, 2, QTableWidgetItem(
                constructor.get('constructor_ref') or '-'

            ))

    # GESTIONNAIRES D'ÉVÉNEMENTS 

    def _on_season_changed(self, text: str):
        """Appelé quand la sélection de saison change."""
        if text:
            self.show_all = False
            self.current_year = int(text)
            # Hide search and filter controls in season mode
            self.search_input.setVisible(False)
            self.filter_btn.setVisible(False)
            self.filter_btn.setChecked(False)
            self.active_filters_label.setVisible(False)
            # Clear search and filters
            self._search_term = None
            self._filter_nationality = None
            self.search_input.clear()
            self._update_button_styles()
            self._load_constructors()

    def _on_all_clicked(self):
        """Appelé quand l'utilisateur clique sur le bouton 'All'."""
        self.show_all = True
        # Show search and filter controls
        self.search_input.setVisible(True)
        self.filter_btn.setVisible(True)
        self._update_button_styles()
        self._load_constructors()

    def _on_search_changed(self, text: str):
        """Handle search input change with debouncing."""
        self._search_timer.stop()
        self._search_timer.start(300)

    def _perform_search(self):
        """Execute the search after debounce."""
        self._search_term = self.search_input.text().strip() or None
        self._load_constructors()

    def _on_filter_clicked(self):
        """Open the filter dialog."""
        nationalities = self.qm.get_constructor_nationalities()

        dialog = FilterDialog(
            self,
            nationalities,
            self._filter_nationality
        )

        if dialog.exec():
            filters = dialog.get_filters()
            self._filter_nationality = filters['nationality']
            self._update_active_filters_label()
            self._load_constructors()

        # Update button checked state
        self.filter_btn.setChecked(self._filter_nationality is not None)

    def _update_active_filters_label(self):
        """Update the label showing active filters."""
        if self._filter_nationality:
            self.active_filters_label.setText(f"Nationality: {self._filter_nationality}")
            self.active_filters_label.setVisible(True)
        else:
            self.active_filters_label.setVisible(False)

    def _on_card_clicked(self, constructor_id: int):
        """
        Appelé quand une carte est cliquée.
        
        Args:
            constructor_id: ID du constructeur sélectionné
        """
        # Émettre le signal pour que MainWindow gère la navigation
        self.constructor_selected.emit(constructor_id)

    def _on_table_double_click(self, index):
        """
        Appelé lors d'un double-clic sur une ligne du tableau.
        
        Args:
            index: QModelIndex de la cellule cliquée
        """
        row = index.row()
        # Récupérer l'ID stocké dans la première colonne
        item = self.table.item(row, 0)
        if item:
            constructor_id = item.data(Qt.ItemDataRole.UserRole)
            if constructor_id:
                self.constructor_selected.emit(constructor_id)

    def _update_button_styles(self):
        """Met à jour le style des boutons selon l'état actuel."""
        if self.show_all:
            # Bouton "All" actif
            self.all_btn.setStyleSheet("""
                QPushButton {
                    background-color: #e10600;
                    color: white;
                    border: none;
                    border-radius: 4px;
                }
            """)
            self.season_combo.setStyleSheet("""
                QComboBox {
                    background-color: #1a1a2e;
                    color: #888;
                }
            """)
        else:
            # Sélecteur de saison actif
            self.all_btn.setStyleSheet("""
                QPushButton {
                    background-color: #1a1a2e;
                    color: #888;
                    border: 1px solid #2a2a4a;
                    border-radius: 4px;
                }
                QPushButton:hover {
                    background-color: #2a2a4a;
                    color: white;
                }
            """)
            self.season_combo.setStyleSheet("")

    # ==================== MÉTHODES PUBLIQUES ====================

    def refresh(self):
        """Rafraîchit l'affichage avec les données actuelles."""
        self._load_constructors()