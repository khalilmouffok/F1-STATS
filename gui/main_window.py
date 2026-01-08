"""Main window avec navbar horizontal"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QStackedWidget, QLabel, QFrame
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

from .styles import MAIN_STYLESHEET


class MainWindow(QMainWindow):
    """App window avec navigation en haut"""

    logout_requested = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.setWindowTitle("F1 Stats")
        self.setMinimumSize(1200, 800)

        # dark theme
        self.setStyleSheet(MAIN_STYLESHEET)

        # keep track des views et buttons (before navbar)
        self.views = {}
        self.nav_buttons = {}

        # widget principal
        central = QWidget()
        self.setCentralWidget(central)

        # layout: navbar + content
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # nav bar
        navbar = self._create_navbar()
        layout.addWidget(navbar)

        # contenu area avec stacked widget
        self.content_stack = QStackedWidget()
        self.content_stack.setObjectName("content")
        layout.addWidget(self.content_stack, 1)

    def _create_navbar(self) -> QWidget:
        """Build la navbar"""
        navbar = QFrame()
        navbar.setObjectName("navbar")
        navbar.setFixedHeight(60)

        layout = QHBoxLayout(navbar)
        layout.setContentsMargins(20, 0, 20, 0)
        layout.setSpacing(0)

        # logo
        logo = QLabel("F1 Stats")
        logo.setObjectName("logo")
        logo.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        layout.addWidget(logo)

        layout.addSpacing(40)

        # nav buttons
        nav_items = [
            ("home", "Home"),
            ("drivers", "Drivers"),
            ("constructors", "Constructors"),
            ("races", "Races"),
            ("seasons", "Seasons"),
            ("circuits", "Circuits"),
        ]

        for key, label in nav_items:
            btn = QPushButton(label)
            btn.setObjectName("navButton")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda checked, k=key: self._navigate(k))
            layout.addWidget(btn)
            self.nav_buttons[key] = btn

        layout.addStretch()

        # logout button on the right
        logout_btn = QPushButton("Logout")
        logout_btn.setObjectName("logoutButton")
        logout_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        logout_btn.clicked.connect(self._on_logout)
        layout.addWidget(logout_btn)

        return navbar

    def _navigate(self, view_name: str):
        """Switch to view"""
        if view_name in self.views:
            self.content_stack.setCurrentWidget(self.views[view_name])

            # update buttons states
            for key, btn in self.nav_buttons.items():
                # keep parent button active dans detail views
                if view_name == "driver_detail":
                    btn.setProperty("active", key == "drivers")
                elif view_name == "constructor_details":
                    btn.setProperty("active", key == "constructors")
                elif view_name == "race_detail":
                    btn.setProperty("active", key == "races")
                elif view_name == "circuit_detail":
                    btn.setProperty("active", key == "circuits")
                else:
                    btn.setProperty("active", key == view_name)
                btn.style().unpolish(btn)
                btn.style().polish(btn)

    def _on_logout(self):
        """Handle logout button click"""
        self.logout_requested.emit()

    def add_view(self, name: str, widget: QWidget):
        """Ajouter une view"""
        self.views[name] = widget
        self.content_stack.addWidget(widget)

        # show first view
        if len(self.views) == 1:
            self._navigate(name)

    def show_driver_detail(self, driver_id: int):
        """Show driver details"""
        from gui.views.driver_detail import DriverDetailView

        # create if not exists
        if "driver_detail" not in self.views:
            detail_view = DriverDetailView()
            detail_view.back_requested.connect(lambda: self._navigate("drivers"))
            self.add_view("driver_detail", detail_view)

        # load data et show
        self.views["driver_detail"].load_driver(driver_id)
        self._navigate("driver_detail")

   

    def show_constructor_details(self, constructor_id: int):
        """Show constructor infos"""
        from gui.views.constructor_details import ConstructorDetailsView

        # Create detail view if it doesn't exist
        if "constructor_details" not in self.views:
            detail_view = ConstructorDetailsView()
            detail_view.back_requested.connect(lambda: self._navigate("constructors"))
            self.add_view("constructor_details", detail_view)

        # Load constructor data and show view
        self.views["constructor_details"].load_constructor(constructor_id)
        self._navigate("constructor_details")

    def show_race_detail(self, race_id: int):
        """Show race infos"""
        from gui.views.race_detail import RaceDetailView

        # Create detail view if it doesn't exist
        if "race_detail" not in self.views:
            detail_view = RaceDetailView()
            detail_view.back_requested.connect(lambda: self._navigate("races"))
            self.add_view("race_detail", detail_view)

        # Load race data and show view
        self.views["race_detail"].load_race(race_id)
        self._navigate("race_detail")

    def show_circuit_detail(self, circuit_id: int):
        """Show circuit infos"""
        from gui.views.circuit_detail import CircuitDetailView

        # Create detail view if it doesn't exist
        if "circuit_detail" not in self.views:
            detail_view = CircuitDetailView()
            detail_view.back_requested.connect(lambda: self._navigate("circuits"))
            self.add_view("circuit_detail", detail_view)

        # Load circuit data and show view
        self.views["circuit_detail"].load_circuit(circuit_id)
        self._navigate("circuit_detail")
