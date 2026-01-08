"""F1 Stats app - entry point"""

import sys
from PyQt6.QtWidgets import QApplication, QStackedWidget, QWidget, QVBoxLayout

from gui.main_window import MainWindow
from gui.views.constructors import ConstructorsView
from gui.views.home import HomeView
from gui.views.drivers import DriversView
from gui.views.races import RacesView
from gui.views.seasons import SeasonsView
from gui.views.circuits import CircuitsView
from gui.views.login import LoginView


class App(QWidget):
    """App principal avec login"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("F1 Stats")
        self.setMinimumSize(1200, 800)

        # dark theme for login
        self.setStyleSheet("""
            QWidget {
                background-color: #0f1729;
            }
        """)

        # layout principal
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # stack pour switch entre login et app
        self.stack = QStackedWidget()
        layout.addWidget(self.stack)

        # login view
        self.login_view = LoginView()
        self.login_view.login_successful.connect(self._on_login_success)
        self.login_view.guest_access.connect(self._on_guest_access)
        self.stack.addWidget(self.login_view)

        # created lazily
        self.main_window = None
        self.current_user = None

    def _setup_main_window(self):
        """Setup la fenêtre principale"""
        if self.main_window is not None:
            return

        self.main_window = MainWindow()
        # connect logout signal
        self.main_window.logout_requested.connect(self._on_logout)

        # add all views
        self.main_window.add_view("home", HomeView())

        # drivers avec click handlers
        drivers_view = DriversView()
        drivers_view.driver_selected.connect(self.main_window.show_driver_detail)
        self.main_window.add_view("drivers", drivers_view)

        # races view
        races_view = RacesView()
        races_view.race_selected.connect(self.main_window.show_race_detail)
        self.main_window.add_view("races", races_view)

        # seasons
        self.main_window.add_view("seasons", SeasonsView())

        # circuits view
        circuits_view = CircuitsView()
        circuits_view.circuit_selected.connect(self.main_window.show_circuit_detail)
        self.main_window.add_view("circuits", circuits_view)

        # constructors
        constructors_view = ConstructorsView()
        constructors_view.constructor_selected.connect(self.main_window.show_constructor_details)
        self.main_window.add_view("constructors", constructors_view)

        # add to stack
        self.stack.addWidget(self.main_window)

    def _on_login_success(self, user: dict):
        """quand user login"""
        self.current_user = user
        self._setup_main_window()
        self.stack.setCurrentWidget(self.main_window)

    def _on_guest_access(self):
        """guest mode"""
        self.current_user = None
        self._setup_main_window()
        self.stack.setCurrentWidget(self.main_window)

    def _on_logout(self):
        """Handle logout - return to login page"""
        self.current_user = None
        self.stack.setCurrentWidget(self.login_view)


def main():
    """launch l'app"""
    app = QApplication(sys.argv)

    # create app
    window = App()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
