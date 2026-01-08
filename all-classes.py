"""CSS du theme dark"""

MAIN_STYLESHEET = """
    QMainWindow {
        background-color: #0f1729;
    }

    #navbar {
        background-color: #1a1a2e;
        border-bottom: 1px solid #2a2a4a;
    }

    #logo {
        color: #e10600;
    }

    #navButton {
        background-color: transparent;
        color: #888;
        border: none;
        padding: 20px 20px;
        font-size: 14px;
        font-weight: 500;
    }

    #navButton:hover {
        color: #ffffff;
    }

    #navButton[active="true"] {
        color: #e10600;
        border-bottom: 2px solid #e10600;
    }

    #logoutButton {
        background-color: #e10600;
        color: white;
        border: none;
        padding: 10px 20px;
        border-radius: 6px;
        font-size: 13px;
        font-weight: 500;
    }

    #logoutButton:hover {
        background-color: #ff1a1a;
    }

    #content {
        background-color: #0f1729;
    }

    QLabel {
        color: #ffffff;
    }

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
        background-color: #1a1a2e;
        color: #888;
        border: none;
        border-bottom: 1px solid #2a2a4a;
        padding: 10px;
        font-weight: bold;
    }

    QScrollBar:vertical {
        background-color: #1a1a2e;
        width: 10px;
        border: none;
    }

    QScrollBar::handle:vertical {
        background-color: #2a2a4a;
        border-radius: 5px;
        min-height: 20px;
    }

    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
        height: 0;
    }

    QPushButton {
        background-color: #e10600;
        color: white;
        border: none;
        padding: 12px 24px;
        border-radius: 8px;
        font-size: 14px;
    }

    QPushButton:hover {
        background-color: #ff1a1a;
    }

    QLineEdit, QComboBox {
        background-color: #1a1a2e;
        color: white;
        border: 1px solid #2a2a4a;
        padding: 10px;
        border-radius: 8px;
    }

    QLineEdit:focus, QComboBox:focus {
        border-color: #e10600;
    }

    QComboBox::drop-down {
        border: none;
        padding-right: 10px;
    }

    QComboBox::down-arrow {
        image: none;
        border-left: 5px solid transparent;
        border-right: 5px solid transparent;
        border-top: 5px solid #888;
    }
"""




# CONNECION CONNECTION CONNECION CONNECTION CONNECION CONNECTION CONNECION CONNECTION


"""DB connexion simple"""

import psycopg2


class DatabaseConnection:
    """Connexion PostgreSQL"""

    def __init__(self):
        self.conn = psycopg2.connect(
            #database="f1_statistics",
            user="l3info_66",
            host="postgres",
            password="L3INFO_66"
        )
        self.cursor = self.conn.cursor()

    def execute(self, query: str, params: tuple = None) -> list:
        """Run query & get results"""
        self.cursor.execute(query, params)
        self.conn.commit()
        if self.cursor.description:
            return self.cursor.fetchall()
        return []

    def execute_one(self, query: str, params: tuple = None):
        """Run query get one result"""
        self.cursor.execute(query, params)
        self.conn.commit()
        if self.cursor.description:
            return self.cursor.fetchone()
        return None

    def close(self):
        """Close DB"""
        self.cursor.close()
        self.conn.close()
    
    
    
    
    




    #QUERIES QUERIES QUERIES QUERIES QUERIES QUERIES QUERIES QUERIES
    
    
    
"""SQL queries centralisees"""

from typing import List, Dict, Any, Optional
#from .connection import DatabaseConnection

class QueryManager:
    """All SQL stuff"""

    def __init__(self):
        self.db = DatabaseConnection()

    # ==================== DRIVERS ====================

    def get_all_drivers(self, limit: int = 100, offset: int = 0) -> List[Dict]:
        """All drivers"""
        query = """
            SELECT driver_id, driver_ref, number, code, forename, surname,
                   dob, nationality
            FROM drivers
            ORDER BY surname, forename
            LIMIT %s OFFSET %s
        """
        rows = self.db.execute(query, (limit, offset))
        return [self._row_to_driver(row) for row in rows]

    def search_drivers(self, search_term: str, nationality: str = None) -> List[Dict]:
        """Find drivers"""
        query = """
            SELECT driver_id, driver_ref, number, code, forename, surname,
                   dob, nationality
            FROM drivers
            WHERE (LOWER(forename) LIKE LOWER(%s) OR LOWER(surname) LIKE LOWER(%s))
        """
        params = [f'%{search_term}%', f'%{search_term}%']

        if nationality:
            query += " AND LOWER(nationality) = LOWER(%s)"
            params.append(nationality)

        query += " ORDER BY surname, forename"
        rows = self.db.execute(query, tuple(params))
        return [self._row_to_driver(row) for row in rows]

    def get_driver_by_id(self, driver_id: int) -> Optional[Dict]:
        """Get driver"""
        query = """
            SELECT driver_id, driver_ref, number, code, forename, surname,
                   dob, nationality, photo
            FROM drivers
            WHERE driver_id = %s
        """
        row = self.db.execute_one(query, (driver_id,))
        return self._row_to_driver(row) if row else None

    def get_driver_current_constructor(self, driver_id: int) -> Optional[Dict]:
        """Current constructor du driver"""
        query = """
            SELECT c.constructor_id, c.constructor_ref, c.name, c.nationality, c.photo
            FROM constructors c
            JOIN results res ON c.constructor_id = res.constructor_id
            JOIN races r ON res.race_id = r.race_id
            WHERE res.driver_id = %s
            ORDER BY r.year DESC, r.round DESC
            LIMIT 1
        """
        row = self.db.execute_one(query, (driver_id,))
        if row:
            return {
                'constructor_id': row[0],
                'constructor_ref': row[1],
                'name': row[2],
                'nationality': row[3],
                'photo': row[4]
            }
        return None

    def get_driver_statistics(self, driver_id: int) -> Dict:
        """Driver stats"""
        stats_query = """
            SELECT
                COUNT(DISTINCT r.race_id) as total_races,
                COUNT(CASE WHEN res.position = 1 THEN 1 END) as wins,
                COUNT(CASE WHEN res.position <= 3 THEN 1 END) as podiums,
                COUNT(CASE WHEN res.grid = 1 THEN 1 END) as pole_positions,
                SUM(COALESCE(res.points, 0)) as total_points,
                COUNT(CASE WHEN res.rank = 1 THEN 1 END) as fastest_laps
            FROM results res
            JOIN races r ON res.race_id = r.race_id
            WHERE res.driver_id = %s
        """
        row = self.db.execute_one(stats_query, (driver_id,))

        return {
            'total_races': row[0] or 0,
            'wins': row[1] or 0,
            'podiums': row[2] or 0,
            'pole_positions': row[3] or 0,
            'total_points': float(row[4] or 0),
            'fastest_laps': row[5] or 0
        }

    def get_driver_season_statistics(self, driver_id: int, year: int) -> Dict:
        """Stats for season"""
        stats_query = """
            SELECT
                COUNT(DISTINCT r.race_id) as total_races,
                COUNT(CASE WHEN res.position = 1 THEN 1 END) as wins,
                COUNT(CASE WHEN res.position <= 3 THEN 1 END) as podiums,
                COUNT(CASE WHEN res.grid = 1 THEN 1 END) as pole_positions,
                SUM(COALESCE(res.points, 0)) as total_points,
                COUNT(CASE WHEN res.rank = 1 THEN 1 END) as fastest_laps
            FROM results res
            JOIN races r ON res.race_id = r.race_id
            WHERE res.driver_id = %s AND r.year = %s
        """
        row = self.db.execute_one(stats_query, (driver_id, year))

        return {
            'total_races': row[0] or 0,
            'wins': row[1] or 0,
            'podiums': row[2] or 0,
            'pole_positions': row[3] or 0,
            'total_points': float(row[4] or 0),
            'fastest_laps': row[5] or 0
        }

    def get_driver_race_results(self, driver_id: int, limit: int = 50) -> List[Dict]:
        """Race results"""
        query = """
            SELECT r.race_id, r.year, r.name as race_name, c.name as circuit_name,
                   res.grid, res.position, res.points, res.laps,
                   s.status, con.name as constructor_name
            FROM results res
            JOIN races r ON res.race_id = r.race_id
            JOIN circuits c ON r.circuit_id = c.circuit_id
            JOIN status s ON res.status_id = s.status_id
            JOIN constructors con ON res.constructor_id = con.constructor_id
            WHERE res.driver_id = %s
            ORDER BY r.year DESC, r.round DESC
            LIMIT %s
        """
        rows = self.db.execute(query, (driver_id, limit))
        return [{
            'race_id': row[0],
            'year': row[1],
            'race_name': row[2],
            'circuit_name': row[3],
            'grid': row[4],
            'position': row[5],
            'points': float(row[6]) if row[6] else 0,
            'laps': row[7],
            'status': row[8],
            'constructor': row[9]
        } for row in rows]

    def get_driver_championships(self, driver_id: int) -> List[Dict]:
        """Championships history"""
        query = """
            SELECT ds.race_id, r.year, ds.points, ds.position, ds.wins
            FROM driver_standings ds
            JOIN races r ON ds.race_id = r.race_id
            WHERE ds.driver_id = %s
            AND r.round = (
                SELECT MAX(r2.round) FROM races r2 WHERE r2.year = r.year
            )
            ORDER BY r.year DESC
        """
        rows = self.db.execute(query, (driver_id,))
        return [{
            'race_id': row[0],
            'year': row[1],
            'points': float(row[2]) if row[2] else 0,
            'position': row[3],
            'wins': row[4]
        } for row in rows]

    def get_driver_latest_season(self, driver_id: int) -> int:
        """Last season driver raced"""
        query = """
            SELECT MAX(r.year)
            FROM results res
            JOIN races r ON res.race_id = r.race_id
            WHERE res.driver_id = %s
        """
        row = self.db.execute_one(query, (driver_id,))
        return row[0] if row and row[0] else 2024

    def get_drivers_by_season(self, year: int) -> List[Dict]:
        """Drivers in a year"""
        query = """
            SELECT DISTINCT d.driver_id, d.driver_ref, d.number, d.code,
                   d.forename, d.surname, d.dob, d.nationality, d.photo,
                   c.name as constructor_name
            FROM drivers d
            JOIN results res ON d.driver_id = res.driver_id
            JOIN races r ON res.race_id = r.race_id
            JOIN constructors c ON res.constructor_id = c.constructor_id
            WHERE r.year = %s
            AND res.race_id = (
                SELECT MAX(r2.race_id) FROM races r2
                JOIN results res2 ON r2.race_id = res2.race_id
                WHERE r2.year = %s AND res2.driver_id = d.driver_id
            )
            ORDER BY d.surname, d.forename
        """
        rows = self.db.execute(query, (year, year))
        return [{
            'driver_id': row[0],
            'driver_ref': row[1],
            'number': row[2],
            'code': row[3],
            'forename': row[4],
            'surname': row[5],
            'dob': row[6],
            'nationality': row[7],
            'photo': row[8],
            'constructor': row[9] if len(row) > 9 else None
        } for row in rows]

    def _row_to_driver(self, row: tuple) -> Dict:
        """Convert a database row to a driver dictionary."""
        return {
            'driver_id': row[0],
            'driver_ref': row[1],
            'number': row[2],
            'code': row[3],
            'forename': row[4],
            'surname': row[5],
            'dob': row[6],
            'nationality': row[7],
            'photo': row[8] if len(row) > 8 else None
        }

    # ==================== CONSTRUCTORS ====================

    def get_all_constructors(self, limit: int = 100, offset: int = 0) -> List[Dict]:
        """Get all constructors with pagination."""
        query = """
            SELECT constructor_id, constructor_ref, name, nationality, photo
            FROM constructors
            ORDER BY name
            LIMIT %s OFFSET %s
        """
        rows = self.db.execute(query, (limit, offset))
        return [self._row_to_constructor(row) for row in rows]

    def search_constructors(self, search_term: str) -> List[Dict]:
        """Search constructors by name."""
        query = """
            SELECT constructor_id, constructor_ref, name, nationality, photo
            FROM constructors
            WHERE LOWER(name) LIKE LOWER(%s)
            ORDER BY name
        """
        rows = self.db.execute(query, (f'%{search_term}%',))
        return [self._row_to_constructor(row) for row in rows]

    def get_constructor_by_id(self, constructor_id: int) -> Optional[Dict]:
        """Get a constructor by ID."""
        query = """
            SELECT constructor_id, constructor_ref, name, nationality, photo
            FROM constructors
            WHERE constructor_id = %s
        """
        row = self.db.execute_one(query, (constructor_id,))
        return self._row_to_constructor(row) if row else None

    def get_constructors_by_season(self, year: int) -> List[Dict]:
        """Get all constructors who participated in a specific season with their drivers."""
        query = """
            SELECT DISTINCT c.constructor_id, c.constructor_ref, c.name,
                   c.nationality, c.photo
            FROM constructors c
            JOIN results res ON c.constructor_id = res.constructor_id
            JOIN races r ON res.race_id = r.race_id
            WHERE r.year = %s
            ORDER BY c.name
        """
        rows = self.db.execute(query, (year,))
        constructors = [self._row_to_constructor(row) for row in rows]

        # Get drivers for each constructor in this season
        for constructor in constructors:
            drivers_query = """
                SELECT DISTINCT d.forename, d.surname
                FROM drivers d
                JOIN results res ON d.driver_id = res.driver_id
                JOIN races r ON res.race_id = r.race_id
                WHERE res.constructor_id = %s AND r.year = %s
                ORDER BY d.surname
            """
            driver_rows = self.db.execute(drivers_query, (constructor['constructor_id'], year))
            constructor['drivers'] = [f"{row[0]} {row[1]}" for row in driver_rows]

        return constructors

    def get_constructor_statistics(self, constructor_id: int) -> Dict:
        """Get comprehensive statistics for a constructor."""
        stats_query = """
            SELECT
                COUNT(DISTINCT r.race_id) as total_races,
                COUNT(CASE WHEN res.position = 1 THEN 1 END) as wins,
                COUNT(CASE WHEN res.position <= 3 THEN 1 END) as podiums,
                SUM(COALESCE(res.points, 0)) as total_points,
                COUNT(DISTINCT res.driver_id) as total_drivers
            FROM results res
            JOIN races r ON res.race_id = r.race_id
            WHERE res.constructor_id = %s
        """
        row = self.db.execute_one(stats_query, (constructor_id,))

        return {
            'total_races': row[0] or 0,
            'wins': row[1] or 0,
            'podiums': row[2] or 0,
            'total_points': float(row[3] or 0),
            'total_drivers': row[4] or 0
        }

    def get_constructor_latest_season(self, constructor_id: int) -> int:
        """Get the latest season a constructor participated in."""
        query = """
            SELECT MAX(r.year)
            FROM results res
            JOIN races r ON res.race_id = r.race_id
            WHERE res.constructor_id = %s
        """
        row = self.db.execute_one(query, (constructor_id,))
        return row[0] if row and row[0] else 2024

    def get_constructor_season_statistics(self, constructor_id: int, year: int = None) -> Dict:
        """Get statistics for a constructor in a specific season (or latest season if year is None)."""
        if year is None:
            year = self.get_constructor_latest_season(constructor_id)

        stats_query = """
            SELECT
                COUNT(DISTINCT r.race_id) as total_races,
                COUNT(CASE WHEN res.position = 1 THEN 1 END) as wins,
                COUNT(CASE WHEN res.position <= 3 THEN 1 END) as podiums,
                SUM(COALESCE(res.points, 0)) as total_points
            FROM results res
            JOIN races r ON res.race_id = r.race_id
            WHERE res.constructor_id = %s AND r.year = %s
        """
        row = self.db.execute_one(stats_query, (constructor_id, year))

        # Get championship position for that year
        position_query = """
            SELECT cs.position
            FROM constructor_standings cs
            JOIN races r ON cs.race_id = r.race_id
            WHERE cs.constructor_id = %s AND r.year = %s
            AND r.round = (SELECT MAX(r2.round) FROM races r2 WHERE r2.year = %s)
        """
        pos_row = self.db.execute_one(position_query, (constructor_id, year, year))

        return {
            'year': year,
            'races': row[0] or 0,
            'total_races': row[0] or 0,
            'wins': row[1] or 0,
            'podiums': row[2] or 0,
            'points': float(row[3] or 0),
            'total_points': float(row[3] or 0),
            'position': pos_row[0] if pos_row else None
        }

    def get_constructor_drivers_by_season(self, constructor_id: int, year: int) -> List[Dict]:
        """Get drivers for a constructor in a specific season."""
        query = """
            SELECT DISTINCT d.driver_id, d.forename, d.surname, d.code, d.number, d.nationality, d.photo
            FROM drivers d
            JOIN results res ON d.driver_id = res.driver_id
            JOIN races r ON res.race_id = r.race_id
            WHERE res.constructor_id = %s AND r.year = %s
            ORDER BY d.surname
        """
        rows = self.db.execute(query, (constructor_id, year))
        return [{
            'driver_id': row[0],
            'forename': row[1],
            'surname': row[2],
            'code': row[3],
            'number': row[4],
            'nationality': row[5],
            'photo': row[6] if len(row) > 6 else None
        } for row in rows]

    def get_constructor_current_drivers(self, constructor_id: int) -> List[Dict]:
        """Get drivers for a constructor in their latest season."""
        latest_year = self.get_constructor_latest_season(constructor_id)
        return self.get_constructor_drivers_by_season(constructor_id, latest_year)

    def get_constructor_championships(self, constructor_id: int) -> List[Dict]:
        """Get championship standings history for a constructor."""
        query = """
            SELECT cs.race_id, r.year, cs.points, cs.position, cs.wins
            FROM constructor_standings cs
            JOIN races r ON cs.race_id = r.race_id
            WHERE cs.constructor_id = %s
            AND r.round = (
                SELECT MAX(r2.round) FROM races r2 WHERE r2.year = r.year
            )
            ORDER BY r.year DESC
        """
        rows = self.db.execute(query, (constructor_id,))
        return [{
            'race_id': row[0],
            'year': row[1],
            'points': float(row[2]) if row[2] else 0,
            'position': row[3],
            'wins': row[4]
        } for row in rows]

    def _row_to_constructor(self, row: tuple) -> Dict:
        """Convert a database row to a constructor dictionary."""
        return {
            'constructor_id': row[0],
            'constructor_ref': row[1],
            'name': row[2],
            'nationality': row[3],
            'photo': row[4] if len(row) > 4 else None
        }

    # ==================== RACES ====================

    def get_all_races(self, year: int = None, limit: int = 100, offset: int = 0) -> List[Dict]:
        """Get all races with optional year filter."""
        query = """
            SELECT r.race_id, r.year, r.round, r.name, r.date, r.time,
                   c.circuit_id, c.name as circuit_name, c.location, c.country
            FROM races r
            JOIN circuits c ON r.circuit_id = c.circuit_id
        """
        params = []

        if year:
            query += " WHERE r.year = %s"
            params.append(year)

        query += " ORDER BY r.year DESC, r.round LIMIT %s OFFSET %s"
        params.extend([limit, offset])

        rows = self.db.execute(query, tuple(params))
        return [self._row_to_race(row) for row in rows]

    def get_races_with_winners(self, year: int = None, limit: int = 100) -> List[Dict]:
        """Get races with winner information for display."""
        query = """
            SELECT r.race_id, r.year, r.round, r.name, r.date,
                   d.forename, d.surname, con.name as constructor_name,
                   res.laps, res.time
            FROM races r
            LEFT JOIN results res ON r.race_id = res.race_id AND res.position = 1
            LEFT JOIN drivers d ON res.driver_id = d.driver_id
            LEFT JOIN constructors con ON res.constructor_id = con.constructor_id
        """
        params = []

        if year:
            query += " WHERE r.year = %s"
            params.append(year)

        query += " ORDER BY r.year DESC, r.round"
        if limit:
            query += " LIMIT %s"
            params.append(limit)

        rows = self.db.execute(query, tuple(params))
        return [{
            'race_id': row[0],
            'year': row[1],
            'round': row[2],
            'name': row[3],
            'date': row[4],
            'winner': f"{row[5]} {row[6]}" if row[5] and row[6] else '-',
            'team': row[7] or '-',
            'laps': row[8] or '-',
            'time': row[9] or '-'
        } for row in rows]

    def get_race_by_id(self, race_id: int) -> Optional[Dict]:
        """Get a race by ID."""
        query = """
            SELECT r.race_id, r.year, r.round, r.name, r.date, r.time,
                   c.circuit_id, c.name as circuit_name, c.location, c.country
            FROM races r
            JOIN circuits c ON r.circuit_id = c.circuit_id
            WHERE r.race_id = %s
        """
        row = self.db.execute_one(query, (race_id,))
        return self._row_to_race(row) if row else None

    def get_race_results(self, race_id: int) -> List[Dict]:
        """Get full results for a race."""
        query = """
            SELECT res.result_id, res.position, res.position_text, res.points,
                   res.grid, res.laps, res.time, res.milliseconds,
                   d.driver_id, d.forename, d.surname, d.code,
                   con.constructor_id, con.name as constructor_name,
                   s.status
            FROM results res
            JOIN drivers d ON res.driver_id = d.driver_id
            JOIN constructors con ON res.constructor_id = con.constructor_id
            JOIN status s ON res.status_id = s.status_id
            WHERE res.race_id = %s
            ORDER BY res.position_order
        """
        rows = self.db.execute(query, (race_id,))
        return [{
            'result_id': row[0],
            'position': row[1],
            'position_text': row[2],
            'points': float(row[3]) if row[3] else 0,
            'grid': row[4],
            'laps': row[5],
            'time': row[6],
            'milliseconds': row[7],
            'driver_id': row[8],
            'driver_name': f"{row[9]} {row[10]}",
            'driver_code': row[11],
            'constructor_id': row[12],
            'constructor_name': row[13],
            'status': row[14]
        } for row in rows]

    def get_race_qualifying(self, race_id: int) -> List[Dict]:
        """Get qualifying results for a race."""
        query = """
            SELECT q.qualify_id, q.position, q.q1, q.q2, q.q3,
                   d.driver_id, d.forename, d.surname, d.code,
                   con.constructor_id, con.name as constructor_name
            FROM qualifying q
            JOIN drivers d ON q.driver_id = d.driver_id
            JOIN constructors con ON q.constructor_id = con.constructor_id
            WHERE q.race_id = %s
            ORDER BY q.position
        """
        rows = self.db.execute(query, (race_id,))
        return [{
            'qualify_id': row[0],
            'position': row[1],
            'q1': row[2],
            'q2': row[3],
            'q3': row[4],
            'driver_id': row[5],
            'driver_name': f"{row[6]} {row[7]}",
            'driver_code': row[8],
            'constructor_id': row[9],
            'constructor_name': row[10]
        } for row in rows]

    def get_race_lap_times(self, race_id: int, driver_id: int = None) -> List[Dict]:
        """Get lap times for a race, optionally filtered by driver."""
        query = """
            SELECT lt.race_id, lt.driver_id, lt.lap, lt.position,
                   lt.time, lt.milliseconds,
                   d.forename, d.surname
            FROM lap_times lt
            JOIN drivers d ON lt.driver_id = d.driver_id
            WHERE lt.race_id = %s
        """
        params = [race_id]

        if driver_id:
            query += " AND lt.driver_id = %s"
            params.append(driver_id)

        query += " ORDER BY lt.driver_id, lt.lap"
        rows = self.db.execute(query, tuple(params))
        return [{
            'race_id': row[0],
            'driver_id': row[1],
            'lap': row[2],
            'position': row[3],
            'time': row[4],
            'milliseconds': row[5],
            'driver_name': f"{row[6]} {row[7]}"
        } for row in rows]

    def get_race_pit_stops(self, race_id: int) -> List[Dict]:
        """Get pit stops for a race."""
        query = """
            SELECT ps.race_id, ps.driver_id, ps.stop, ps.lap,
                   ps.time, ps.duration, ps.milliseconds,
                   d.forename, d.surname
            FROM pit_stops ps
            JOIN drivers d ON ps.driver_id = d.driver_id
            WHERE ps.race_id = %s
            ORDER BY ps.lap, ps.stop
        """
        rows = self.db.execute(query, (race_id,))
        return [{
            'race_id': row[0],
            'driver_id': row[1],
            'stop': row[2],
            'lap': row[3],
            'time': row[4],
            'duration': row[5],
            'milliseconds': row[6],
            'driver_name': f"{row[7]} {row[8]}"
        } for row in rows]

    def _row_to_race(self, row: tuple) -> Dict:
        """Convert a database row to a race dictionary."""
        return {
            'race_id': row[0],
            'year': row[1],
            'round': row[2],
            'name': row[3],
            'date': row[4],
            'time': row[5],
            'circuit_id': row[6],
            'circuit_name': row[7],
            'location': row[8],
            'country': row[9]
        }

    # ==================== SEASONS ====================

    def get_all_seasons(self) -> List[Dict]:
        """Get all seasons."""
        query = """
            SELECT year, url
            FROM seasons
            ORDER BY year DESC
        """
        rows = self.db.execute(query)
        return [{'year': row[0], 'url': row[1]} for row in rows]

    def get_season_summary(self, year: int) -> Dict:
        """Get summary statistics for a season."""
        races_query = """
            SELECT COUNT(*) FROM races WHERE year = %s
        """

        winner_query = """
            SELECT d.driver_id, d.forename, d.surname, ds.points
            FROM driver_standings ds
            JOIN drivers d ON ds.driver_id = d.driver_id
            JOIN races r ON ds.race_id = r.race_id
            WHERE r.year = %s
            AND r.round = (SELECT MAX(round) FROM races WHERE year = %s)
            ORDER BY ds.position
            LIMIT 1
        """

        constructor_query = """
            SELECT c.constructor_id, c.name, cs.points
            FROM constructor_standings cs
            JOIN constructors c ON cs.constructor_id = c.constructor_id
            JOIN races r ON cs.race_id = r.race_id
            WHERE r.year = %s
            AND r.round = (SELECT MAX(round) FROM races WHERE year = %s)
            ORDER BY cs.position
            LIMIT 1
        """

        race_count = self.db.execute_one(races_query, (year,))
        champion = self.db.execute_one(winner_query, (year, year))
        constructor_champion = self.db.execute_one(constructor_query, (year, year))

        result = {
            'year': year,
            'total_races': race_count[0] if race_count else 0,
            'driver_champion': None,
            'constructor_champion': None
        }

        if champion:
            result['driver_champion'] = {
                'driver_id': champion[0],
                'name': f"{champion[1]} {champion[2]}",
                'points': float(champion[3]) if champion[3] else 0
            }

        if constructor_champion:
            result['constructor_champion'] = {
                'constructor_id': constructor_champion[0],
                'name': constructor_champion[1],
                'points': float(constructor_champion[2]) if constructor_champion[2] else 0
            }

        return result

    def get_season_schedule(self, year: int) -> List[Dict]:
        """Get all races for a season with their schedule."""
        query = """
            SELECT r.race_id, r.round, r.name, r.date, r.time,
                   c.name as circuit_name, c.location, c.country
            FROM races r
            JOIN circuits c ON r.circuit_id = c.circuit_id
            WHERE r.year = %s
            ORDER BY r.round
        """
        rows = self.db.execute(query, (year,))
        return [{
            'race_id': row[0],
            'round': row[1],
            'name': row[2],
            'date': row[3],
            'time': row[4],
            'circuit_name': row[5],
            'location': row[6],
            'country': row[7]
        } for row in rows]

    def get_season_standings(self, year: int) -> Dict:
        """Get final driver and constructor standings for a season."""
        driver_query = """
            SELECT ds.position, d.driver_id, d.forename, d.surname,
                   ds.points, ds.wins
            FROM driver_standings ds
            JOIN drivers d ON ds.driver_id = d.driver_id
            JOIN races r ON ds.race_id = r.race_id
            WHERE r.year = %s
            AND r.round = (SELECT MAX(round) FROM races WHERE year = %s)
            ORDER BY ds.position
        """

        constructor_query = """
            SELECT cs.position, c.constructor_id, c.name, cs.points, cs.wins
            FROM constructor_standings cs
            JOIN constructors c ON cs.constructor_id = c.constructor_id
            JOIN races r ON cs.race_id = r.race_id
            WHERE r.year = %s
            AND r.round = (SELECT MAX(round) FROM races WHERE year = %s)
            ORDER BY cs.position
        """

        driver_rows = self.db.execute(driver_query, (year, year))
        constructor_rows = self.db.execute(constructor_query, (year, year))

        return {
            'drivers': [{
                'position': row[0],
                'driver_id': row[1],
                'name': f"{row[2]} {row[3]}",
                'points': float(row[4]) if row[4] else 0,
                'wins': row[5]
            } for row in driver_rows],
            'constructors': [{
                'position': row[0],
                'constructor_id': row[1],
                'name': row[2],
                'points': float(row[3]) if row[3] else 0,
                'wins': row[4]
            } for row in constructor_rows]
        }

    # ==================== CIRCUITS ====================

    def get_all_circuits(self, include_images: bool = False) -> List[Dict]:
        """Get all circuits. Set include_images=False for faster loading."""
        if include_images:
            query = """
                SELECT circuit_id, circuit_ref, name, location, country,
                       lat, lng, alt, photo, track
                FROM circuits
                ORDER BY name
            """
        else:
            query = """
                SELECT circuit_id, circuit_ref, name, location, country,
                       lat, lng, alt
                FROM circuits
                ORDER BY name
            """
        rows = self.db.execute(query)
        return [{
            'circuit_id': row[0],
            'circuit_ref': row[1],
            'name': row[2],
            'location': row[3],
            'country': row[4],
            'lat': row[5],
            'lng': row[6],
            'alt': row[7],
            'photo': row[8] if include_images and len(row) > 8 else None,
            'track': row[9] if include_images and len(row) > 9 else None
        } for row in rows]

    def get_circuit_track_image(self, circuit_id: int) -> Optional[bytes]:
        """Get track image for a single circuit (for lazy loading)."""
        query = """
            SELECT track FROM circuits WHERE circuit_id = %s
        """
        row = self.db.execute_one(query, (circuit_id,))
        return row[0] if row else None

    def get_circuits_by_season(self, year: int) -> List[Dict]:
        """Get all circuits used in a specific season."""
        query = """
            SELECT c.circuit_id, c.circuit_ref, c.name, c.location, c.country,
                   c.lat, c.lng, c.alt, c.photo, c.track, r.round
            FROM circuits c
            JOIN races r ON c.circuit_id = r.circuit_id
            WHERE r.year = %s
            ORDER BY r.round
        """
        rows = self.db.execute(query, (year,))
        return [{
            'circuit_id': row[0],
            'circuit_ref': row[1],
            'name': row[2],
            'location': row[3],
            'country': row[4],
            'lat': row[5],
            'lng': row[6],
            'alt': row[7],
            'photo': row[8] if len(row) > 8 else None,
            'track': row[9] if len(row) > 9 else None
        } for row in rows]

    def get_circuit_by_id(self, circuit_id: int) -> Optional[Dict]:
        """Get a circuit by ID."""
        query = """
            SELECT circuit_id, circuit_ref, name, location, country,
                   lat, lng, alt, photo, track
            FROM circuits
            WHERE circuit_id = %s
        """
        row = self.db.execute_one(query, (circuit_id,))
        if row:
            return {
                'circuit_id': row[0],
                'circuit_ref': row[1],
                'name': row[2],
                'location': row[3],
                'country': row[4],
                'lat': row[5],
                'lng': row[6],
                'alt': row[7],
                'photo': row[8] if len(row) > 8 else None,
                'track': row[9] if len(row) > 9 else None
            }
        return None

    def get_circuit_statistics(self, circuit_id: int) -> Dict:
        """Get statistics for a circuit."""
        # Total races held
        races_query = """
            SELECT COUNT(*) as total_races,
                   MIN(year) as first_race,
                   MAX(year) as last_race
            FROM races
            WHERE circuit_id = %s
        """
        races_row = self.db.execute_one(races_query, (circuit_id,))

        # Most wins at this circuit
        winner_query = """
            SELECT d.forename, d.surname, COUNT(*) as wins
            FROM results res
            JOIN races r ON res.race_id = r.race_id
            JOIN drivers d ON res.driver_id = d.driver_id
            WHERE r.circuit_id = %s AND res.position = 1
            GROUP BY d.driver_id, d.forename, d.surname
            ORDER BY wins DESC
            LIMIT 1
        """
        winner_row = self.db.execute_one(winner_query, (circuit_id,))

        # Most poles at this circuit
        pole_query = """
            SELECT d.forename, d.surname, COUNT(*) as poles
            FROM results res
            JOIN races r ON res.race_id = r.race_id
            JOIN drivers d ON res.driver_id = d.driver_id
            WHERE r.circuit_id = %s AND res.grid = 1
            GROUP BY d.driver_id, d.forename, d.surname
            ORDER BY poles DESC
            LIMIT 1
        """
        pole_row = self.db.execute_one(pole_query, (circuit_id,))

        # Constructor with most wins
        constructor_query = """
            SELECT c.name, COUNT(*) as wins
            FROM results res
            JOIN races r ON res.race_id = r.race_id
            JOIN constructors c ON res.constructor_id = c.constructor_id
            WHERE r.circuit_id = %s AND res.position = 1
            GROUP BY c.constructor_id, c.name
            ORDER BY wins DESC
            LIMIT 1
        """
        constructor_row = self.db.execute_one(constructor_query, (circuit_id,))

        return {
            'total_races': races_row[0] if races_row else 0,
            'first_race': races_row[1] if races_row else None,
            'last_race': races_row[2] if races_row else None,
            'most_wins_driver': f"{winner_row[0]} {winner_row[1]}" if winner_row else '-',
            'most_wins_count': winner_row[2] if winner_row else 0,
            'most_poles_driver': f"{pole_row[0]} {pole_row[1]}" if pole_row else '-',
            'most_poles_count': pole_row[2] if pole_row else 0,
            'most_wins_constructor': constructor_row[0] if constructor_row else '-',
            'most_wins_constructor_count': constructor_row[1] if constructor_row else 0
        }

    def get_circuit_race_history(self, circuit_id: int, limit: int = 20) -> List[Dict]:
        """Get race history for a circuit."""
        query = """
            SELECT r.race_id, r.year, r.name, r.date,
                   d.forename, d.surname, c.name as constructor_name
            FROM races r
            LEFT JOIN results res ON r.race_id = res.race_id AND res.position = 1
            LEFT JOIN drivers d ON res.driver_id = d.driver_id
            LEFT JOIN constructors c ON res.constructor_id = c.constructor_id
            WHERE r.circuit_id = %s
            ORDER BY r.year DESC
            LIMIT %s
        """
        rows = self.db.execute(query, (circuit_id, limit))
        return [{
            'race_id': row[0],
            'year': row[1],
            'name': row[2],
            'date': row[3],
            'winner': f"{row[4]} {row[5]}" if row[4] and row[5] else '-',
            'constructor': row[6] or '-'
        } for row in rows]

    # ==================== USERS & SAVED SEARCHES ====================

    def create_user(self, username: str, password_hash: str, email: str) -> int:
        """Create a new user and return their ID."""
        query = """
            INSERT INTO app_users (username, password_hash, email)
            VALUES (%s, %s, %s)
            RETURNING user_id
        """
        result = self.db.execute_one(query, (username, password_hash, email))
        return result[0] if result else None

    def get_user_by_username(self, username: str) -> Optional[Dict]:
        """Get a user by username."""
        query = """
            SELECT user_id, username, password_hash, email, created_at
            FROM app_users
            WHERE username = %s
        """
        row = self.db.execute_one(query, (username,))
        if row:
            return {
                'user_id': row[0],
                'username': row[1],
                'password_hash': row[2],
                'email': row[3],
                'created_at': row[4]
            }
        return None

    def get_user_by_email(self, email: str) -> Optional[Dict]:
        """Get a user by email."""
        query = """
            SELECT user_id, username, password_hash, email, created_at
            FROM app_users
            WHERE email = %s
        """
        row = self.db.execute_one(query, (email,))
        if row:
            return {
                'user_id': row[0],
                'username': row[1],
                'password_hash': row[2],
                'email': row[3],
                'created_at': row[4]
            }
        return None

    def authenticate_user(self, username_or_email: str, password_hash: str) -> Optional[Dict]:
        """Authenticate a user by username/email and password hash."""
        query = """
            SELECT user_id, username, email, created_at
            FROM app_users
            WHERE (username = %s OR email = %s) AND password_hash = %s
        """
        row = self.db.execute_one(query, (username_or_email, username_or_email, password_hash))
        if row:
            # Update last login timestamp
            update_query = """
                UPDATE app_users SET last_login = CURRENT_TIMESTAMP
                WHERE user_id = %s
            """
            self.db.execute(update_query, (row[0],))
            return {
                'user_id': row[0],
                'username': row[1],
                'email': row[2],
                'created_at': row[3]
            }
        return None

    def save_search(self, user_id: int, search_name: str, search_type: str,
                    search_params: str) -> int:
        """Save a search for a user."""
        query = """
            INSERT INTO saved_searches (user_id, search_name, search_type, search_params)
            VALUES (%s, %s, %s, %s)
            RETURNING search_id
        """
        result = self.db.execute_one(query, (user_id, search_name, search_type, search_params))
        return result[0] if result else None

    def get_user_saved_searches(self, user_id: int) -> List[Dict]:
        """Get all saved searches for a user."""
        query = """
            SELECT search_id, search_name, search_type, search_params, created_at
            FROM saved_searches
            WHERE user_id = %s
            ORDER BY created_at DESC
        """
        rows = self.db.execute(query, (user_id,))
        return [{
            'search_id': row[0],
            'search_name': row[1],
            'search_type': row[2],
            'search_params': row[3],
            'created_at': row[4]
        } for row in rows]

    def delete_saved_search(self, search_id: int, user_id: int) -> bool:
        """Delete a saved search (only if owned by user)."""
        query = """
            DELETE FROM saved_searches
            WHERE search_id = %s AND user_id = %s
        """
        self.db.execute(query, (search_id, user_id))
        return True

    # ==================== UTILITY ====================

    def get_nationalities(self) -> List[str]:
        """Get all unique driver nationalities."""
        query = """
            SELECT DISTINCT nationality
            FROM drivers
            WHERE nationality IS NOT NULL
            ORDER BY nationality
        """
        rows = self.db.execute(query)
        return [row[0] for row in rows]

    def get_constructor_nationalities(self) -> List[str]:
        """Get all unique constructor nationalities."""
        query = """
            SELECT DISTINCT nationality
            FROM constructors
            WHERE nationality IS NOT NULL
            ORDER BY nationality
        """
        rows = self.db.execute(query)
        return [row[0] for row in rows]

    def get_constructor_names(self) -> List[str]:
        """Get all constructor names for filter dropdown."""
        query = """
            SELECT DISTINCT name
            FROM constructors
            ORDER BY name
        """
        rows = self.db.execute(query)
        return [row[0] for row in rows]

    def filter_constructors(self, nationality: str = None, name: str = None) -> List[Dict]:
        """Filter constructors by nationality and/or name."""
        query = """
            SELECT constructor_id, constructor_ref, name, nationality, photo
            FROM constructors
            WHERE 1=1
        """
        params = []

        if nationality:
            query += " AND LOWER(nationality) = LOWER(%s)"
            params.append(nationality)

        if name:
            query += " AND LOWER(name) LIKE LOWER(%s)"
            params.append(f'%{name}%')

        query += " ORDER BY name"
        rows = self.db.execute(query, tuple(params))
        return [self._row_to_constructor(row) for row in rows]

    def filter_drivers(self, search_term: str = None, nationality: str = None,
                       constructor_name: str = None, sort_by_age: bool = False) -> List[Dict]:
        """Filter drivers with various criteria - without photos for performance."""
        query = """
            SELECT DISTINCT d.driver_id, d.driver_ref, d.number, d.code,
                   d.forename, d.surname, d.dob, d.nationality,
                   c.name as constructor_name
            FROM drivers d
            LEFT JOIN results res ON d.driver_id = res.driver_id
            LEFT JOIN constructors c ON res.constructor_id = c.constructor_id
            LEFT JOIN races r ON res.race_id = r.race_id
            WHERE 1=1
        """
        params = []

        if search_term:
            query += """ AND (LOWER(d.forename) LIKE LOWER(%s)
                         OR LOWER(d.surname) LIKE LOWER(%s)
                         OR LOWER(c.name) LIKE LOWER(%s))"""
            params.extend([f'%{search_term}%', f'%{search_term}%', f'%{search_term}%'])

        if nationality:
            query += " AND LOWER(d.nationality) = LOWER(%s)"
            params.append(nationality)

        if constructor_name:
            query += " AND LOWER(c.name) LIKE LOWER(%s)"
            params.append(f'%{constructor_name}%')

        if sort_by_age:
            query += " ORDER BY d.dob DESC NULLS LAST"
        else:
            query += " ORDER BY d.surname, d.forename"

        rows = self.db.execute(query, tuple(params))

        # Deduplicate (a driver may have multiple constructors)
        seen = set()
        result = []
        for row in rows:
            driver_id = row[0]
            if driver_id not in seen:
                seen.add(driver_id)
                result.append({
                    'driver_id': row[0],
                    'driver_ref': row[1],
                    'number': row[2],
                    'code': row[3],
                    'forename': row[4],
                    'surname': row[5],
                    'dob': row[6],
                    'nationality': row[7],
                    'photo': None,  # Not loaded for performance
                    'constructor': row[8] if len(row) > 8 else None
                })
        return result

    def get_all_drivers_sorted_by_age(self, limit: int = 1000) -> List[Dict]:
        """Get all drivers sorted by age (youngest to oldest) - without photos for performance."""
        query = """
            SELECT driver_id, driver_ref, number, code, forename, surname,
                   dob, nationality
            FROM drivers
            ORDER BY dob DESC NULLS LAST
            LIMIT %s
        """
        rows = self.db.execute(query, (limit,))
        return [{
            'driver_id': row[0],
            'driver_ref': row[1],
            'number': row[2],
            'code': row[3],
            'forename': row[4],
            'surname': row[5],
            'dob': row[6],
            'nationality': row[7],
            'photo': None  # Not loaded for performance
        } for row in rows]

    def get_circuit_countries(self) -> List[str]:
        """Get all unique circuit countries."""
        query = """
            SELECT DISTINCT country
            FROM circuits
            WHERE country IS NOT NULL
            ORDER BY country
        """
        rows = self.db.execute(query)
        return [row[0] for row in rows]

    def filter_circuits(self, search_term: str = None, country: str = None) -> List[Dict]:
        """Filter circuits by name and/or country - without images for performance."""
        query = """
            SELECT circuit_id, circuit_ref, name, location, country,
                   lat, lng, alt
            FROM circuits
            WHERE 1=1
        """
        params = []

        if search_term:
            query += " AND LOWER(name) LIKE LOWER(%s)"
            params.append(f'%{search_term}%')

        if country:
            query += " AND LOWER(country) = LOWER(%s)"
            params.append(country)

        query += " ORDER BY name"
        rows = self.db.execute(query, tuple(params))
        return [{
            'circuit_id': row[0],
            'circuit_ref': row[1],
            'name': row[2],
            'location': row[3],
            'country': row[4],
            'lat': row[5],
            'lng': row[6],
            'alt': row[7],
            'photo': None,  # Not loaded for performance
            'track': None   # Not loaded for performance
        } for row in rows]

    def get_race_winning_drivers(self) -> List[str]:
        """Get all drivers who have won a race."""
        query = """
            SELECT DISTINCT CONCAT(d.forename, ' ', d.surname) as name
            FROM drivers d
            JOIN results res ON d.driver_id = res.driver_id
            WHERE res.position = 1
            ORDER BY name
        """
        rows = self.db.execute(query)
        return [row[0] for row in rows]

    def get_race_winning_constructors(self) -> List[str]:
        """Get all constructors who have won a race."""
        query = """
            SELECT DISTINCT c.name
            FROM constructors c
            JOIN results res ON c.constructor_id = res.constructor_id
            WHERE res.position = 1
            ORDER BY c.name
        """
        rows = self.db.execute(query)
        return [row[0] for row in rows]

    def filter_races(self, search_term: str = None, winning_driver: str = None,
                     winning_constructor: str = None, limit: int = 1000) -> List[Dict]:
        """Filter races with winner information."""
        query = """
            SELECT r.race_id, r.year, r.round, r.name, r.date,
                   d.forename, d.surname, con.name as constructor_name,
                   res.laps, res.time
            FROM races r
            LEFT JOIN results res ON r.race_id = res.race_id AND res.position = 1
            LEFT JOIN drivers d ON res.driver_id = d.driver_id
            LEFT JOIN constructors con ON res.constructor_id = con.constructor_id
            WHERE 1=1
        """
        params = []

        if search_term:
            query += " AND LOWER(r.name) LIKE LOWER(%s)"
            params.append(f'%{search_term}%')

        if winning_driver:
            query += " AND CONCAT(d.forename, ' ', d.surname) = %s"
            params.append(winning_driver)

        if winning_constructor:
            query += " AND con.name = %s"
            params.append(winning_constructor)

        query += " ORDER BY r.year DESC, r.round"
        if limit:
            query += " LIMIT %s"
            params.append(limit)

        rows = self.db.execute(query, tuple(params))
        return [{
            'race_id': row[0],
            'year': row[1],
            'round': row[2],
            'name': row[3],
            'date': row[4],
            'winner': f"{row[5]} {row[6]}" if row[5] and row[6] else '-',
            'team': row[7] or '-',
            'laps': row[8] or '-',
            'time': row[9] or '-'
        } for row in rows]

    def get_years(self) -> List[int]:
        """Get all years with races."""
        query = """
            SELECT DISTINCT year
            FROM races
            ORDER BY year DESC
        """
        rows = self.db.execute(query)
        return [row[0] for row in rows]

    # ==================== HOME PAGE STATISTICS ====================

    def get_latest_season_year(self) -> int:
        """Get the most recent season year."""
        query = "SELECT MAX(year) FROM races"
        row = self.db.execute_one(query)
        return row[0] if row and row[0] else 2024

    def get_current_season_info(self) -> Dict:
        """Get information about the current/latest season."""
        year = self.get_latest_season_year()
        summary = self.get_season_summary(year)

        # Get total races in season
        races_query = """
            SELECT COUNT(*) FROM races WHERE year = %s
        """
        races_row = self.db.execute_one(races_query, (year,))

        # Get completed races count
        completed_query = """
            SELECT COUNT(DISTINCT r.race_id)
            FROM races r
            JOIN results res ON r.race_id = res.race_id
            WHERE r.year = %s
        """
        completed_row = self.db.execute_one(completed_query, (year,))

        return {
            'year': year,
            'total_races': races_row[0] if races_row else 0,
            'completed_races': completed_row[0] if completed_row else 0,
            'driver_champion': summary.get('driver_champion'),
            'constructor_champion': summary.get('constructor_champion')
        }

    def get_random_circuit_photo(self, year: int = None) -> Optional[bytes]:
        """Get a random circuit photo from circuits used in a season."""
        if year:
            query = """
                SELECT c.photo FROM circuits c
                JOIN races r ON c.circuit_id = r.circuit_id
                WHERE r.year = %s AND c.photo IS NOT NULL
                ORDER BY RANDOM()
                LIMIT 1
            """
            row = self.db.execute_one(query, (year,))
        else:
            query = """
                SELECT photo FROM circuits
                WHERE photo IS NOT NULL
                ORDER BY RANDOM()
                LIMIT 1
            """
            row = self.db.execute_one(query)
        return row[0] if row else None

    def get_season_leader_driver(self, year: int = None) -> Optional[Dict]:
        """Get the leading driver of a season with their photo."""
        if year is None:
            year = self.get_latest_season_year()

        query = """
            SELECT d.driver_id, d.forename, d.surname, d.nationality, d.photo,
                   ds.points, ds.wins
            FROM driver_standings ds
            JOIN drivers d ON ds.driver_id = d.driver_id
            JOIN races r ON ds.race_id = r.race_id
            WHERE r.year = %s
            AND r.round = (SELECT MAX(r2.round) FROM races r2
                          JOIN results res ON r2.race_id = res.race_id
                          WHERE r2.year = %s)
            ORDER BY ds.position
            LIMIT 1
        """
        row = self.db.execute_one(query, (year, year))
        if row:
            return {
                'driver_id': row[0],
                'name': f"{row[1]} {row[2]}",
                'forename': row[1],
                'surname': row[2],
                'nationality': row[3],
                'photo': row[4],
                'points': float(row[5]) if row[5] else 0,
                'wins': row[6] or 0
            }
        return None

    def get_season_leader_constructor(self, year: int = None) -> Optional[Dict]:
        """Get the leading constructor of a season with their photo."""
        if year is None:
            year = self.get_latest_season_year()

        query = """
            SELECT c.constructor_id, c.name, c.nationality, c.photo,
                   cs.points, cs.wins
            FROM constructor_standings cs
            JOIN constructors c ON cs.constructor_id = c.constructor_id
            JOIN races r ON cs.race_id = r.race_id
            WHERE r.year = %s
            AND r.round = (SELECT MAX(r2.round) FROM races r2
                          JOIN results res ON r2.race_id = res.race_id
                          WHERE r2.year = %s)
            ORDER BY cs.position
            LIMIT 1
        """
        row = self.db.execute_one(query, (year, year))
        if row:
            return {
                'constructor_id': row[0],
                'name': row[1],
                'nationality': row[2],
                'photo': row[3],
                'points': float(row[4]) if row[4] else 0,
                'wins': row[5] or 0
            }
        return None

    def get_circuit_with_most_races(self) -> Optional[Dict]:
        """Get the circuit that has hosted the most races."""
        query = """
            SELECT c.circuit_id, c.name, c.location, c.country, c.track,
                   COUNT(r.race_id) as race_count,
                   MIN(r.year) as first_race,
                   MAX(r.year) as last_race
            FROM circuits c
            JOIN races r ON c.circuit_id = r.circuit_id
            GROUP BY c.circuit_id, c.name, c.location, c.country, c.track
            ORDER BY race_count DESC
            LIMIT 1
        """
        row = self.db.execute_one(query)
        if row:
            return {
                'circuit_id': row[0],
                'name': row[1],
                'location': row[2],
                'country': row[3],
                'track': row[4],
                'race_count': row[5],
                'first_race': row[6],
                'last_race': row[7]
            }
        return None

    def get_driver_with_most_wins(self) -> Optional[Dict]:
        """Get the driver with the most wins all-time."""
        query = """
            SELECT d.driver_id, d.forename, d.surname, d.nationality, d.photo,
                   COUNT(*) as wins
            FROM drivers d
            JOIN results res ON d.driver_id = res.driver_id
            WHERE res.position = 1
            GROUP BY d.driver_id, d.forename, d.surname, d.nationality, d.photo
            ORDER BY wins DESC
            LIMIT 1
        """
        row = self.db.execute_one(query)
        if row:
            return {
                'driver_id': row[0],
                'name': f"{row[1]} {row[2]}",
                'forename': row[1],
                'surname': row[2],
                'nationality': row[3],
                'photo': row[4],
                'wins': row[5]
            }
        return None

    def get_constructor_with_most_wins(self) -> Optional[Dict]:
        """Get the constructor with the most wins all-time."""
        query = """
            SELECT c.constructor_id, c.name, c.nationality, c.photo,
                   COUNT(*) as wins
            FROM constructors c
            JOIN results res ON c.constructor_id = res.constructor_id
            WHERE res.position = 1
            GROUP BY c.constructor_id, c.name, c.nationality, c.photo
            ORDER BY wins DESC
            LIMIT 1
        """
        row = self.db.execute_one(query)
        if row:
            return {
                'constructor_id': row[0],
                'name': row[1],
                'nationality': row[2],
                'photo': row[3],
                'wins': row[4]
            }
        return None
    
    


"""Circuit detail page"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QScrollArea, QTableWidget, QTableWidgetItem,
    QHeaderView, QAbstractItemView, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal, QSize, QMargins
from PyQt6.QtGui import QFont, QPixmap

#from database.queries import QueryManager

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





"""Circuits view"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QScrollArea, QGridLayout, QFrame, QSizePolicy,
    QLineEdit, QDialog
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QFont, QPixmap

#from database.queries import QueryManager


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





"""Constructor detail page"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QGridLayout, QTableWidget, QTableWidgetItem,
    QHeaderView, QScrollArea, QAbstractItemView, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal, QUrl, QSize, QMargins
from PyQt6.QtGui import QFont, QDesktopServices, QPixmap

#from database.queries import QueryManager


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




"""Constructors list view"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QScrollArea, QGridLayout, QTableWidget,
    QTableWidgetItem, QFrame, QStackedWidget, QHeaderView,
    QLineEdit, QDialog
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QPixmap

#from database.queries import QueryManager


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




"""Driver detail page"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QScrollArea, QTableWidget, QTableWidgetItem,
    QHeaderView, QAbstractItemView, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal, QSize, QMargins
from PyQt6.QtGui import QFont, QPixmap

#from database.queries import QueryManager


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





"""Drivers list view"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QScrollArea, QGridLayout, QTableWidget,
    QTableWidgetItem, QFrame, QStackedWidget, QHeaderView,
    QLineEdit, QDialog
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QFont, QPixmap

#from database.queries import QueryManager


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


class DriverFilterDialog(QDialog):
    """Filter dialog for drivers"""

    def __init__(self, parent, nationalities: list, constructors: list,
                 current_nationality: str = None, current_constructor: str = None):
        super().__init__(parent)
        self.setWindowTitle("Filter Drivers")
        self.setModal(True)
        self.setFixedSize(400, 250)
        self.setStyleSheet("""
            QDialog {
                background-color: #0f1729;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)

        # Title
        title = QLabel("Filter Drivers")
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

        # Constructor filter
        const_layout = QHBoxLayout()
        const_label = QLabel("Constructor:")
        const_label.setStyleSheet("color: #888; font-size: 13px; min-width: 100px;")
        const_layout.addWidget(const_label)

        self.constructor_combo = QComboBox()
        self.constructor_combo.setStyleSheet(COMBO_STYLE)
        self.constructor_combo.addItem("All", None)
        for const in constructors:
            self.constructor_combo.addItem(const, const)
        if current_constructor:
            index = self.constructor_combo.findData(current_constructor)
            if index >= 0:
                self.constructor_combo.setCurrentIndex(index)
        const_layout.addWidget(self.constructor_combo, 1)
        layout.addLayout(const_layout)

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
        self.constructor_combo.setCurrentIndex(0)

    def get_filters(self) -> dict:
        return {
            'nationality': self.nationality_combo.currentData(),
            'constructor': self.constructor_combo.currentData()
        }


class DriverCard(QFrame):
    """Individual driver card widget."""

    clicked = pyqtSignal(int)

    def __init__(self, driver: dict):
        super().__init__()
        self.driver = driver
        self.setObjectName("driverCard")
        self.setMinimumHeight(340)
        self.setMaximumHeight(340)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(5)

        # Driver name
        name = QLabel(f"{self.driver['forename']} {self.driver['surname']}")
        name.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        name.setStyleSheet("color: #ffffff;")
        layout.addWidget(name)
        
        # driver photo on the left
        photo_data = self.driver.get('photo')
        if photo_data:
            if isinstance(photo_data, memoryview):
                photo_data = bytes(photo_data)
            photo_label = QLabel()
            pixmap = QPixmap()
            if pixmap.loadFromData(photo_data):
                scaled_pixmap = pixmap.scaled(
                    220, 220,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                photo_label.setPixmap(scaled_pixmap)
                photo_label.setFixedSize(220, 220)
                photo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                layout.addWidget(photo_label)

        # Driver code and number
        code = self.driver.get('code') or '-'
        number = self.driver.get('number') or '-'
        info = QLabel(f"{code}  •  #{number}")
        info.setStyleSheet("color: #e10600; font-size: 13px;")
        layout.addWidget(info)

        # Constructor (team)
        if self.driver.get('constructor'):
            team = QLabel(self.driver['constructor'])
            team.setStyleSheet("color: #888; font-size: 11px;")
            layout.addWidget(team)

        # Nationality
        nationality = QLabel(self.driver.get('nationality') or '-')
        nationality.setStyleSheet("color: #666; font-size: 11px;")
        layout.addWidget(nationality)

        layout.addStretch()

        self.setStyleSheet("""
            #driverCard {
                background-color: #1a1a2e;
                border: 1px solid #2a2a4a;
                border-radius: 8px;
            }
            #driverCard:hover {
                border-color: #e10600;
                background-color: #1f1f3a;
            }
        """)

    def mousePressEvent(self, event):
        """Handle click to emit signal."""
        if event.button() == Qt.MouseButton.LeftButton:
            driver_id = self.driver.get('driver_id')
            if driver_id:
                self.clicked.emit(driver_id)
        super().mousePressEvent(event)


class DriversView(QWidget):
    """Drivers page with season filter and card/table views."""

    driver_selected = pyqtSignal(int)

    def __init__(self):
        super().__init__()
        self.qm = QueryManager()
        self.current_year = 2025
        self.show_all = False

        # Filter and search state
        self._search_term = None
        self._filter_nationality = None
        self._filter_constructor = None

        # Search debounce timer
        self._search_timer = QTimer()
        self._search_timer.setSingleShot(True)
        self._search_timer.timeout.connect(self._perform_search)

        self._setup_ui()
        self._load_seasons()
        self._load_drivers()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        # Header
        header = QLabel("Drivers")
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

        # All button
        self.all_btn = QPushButton("All")
        self.all_btn.setObjectName("filterBtn")
        self.all_btn.setFixedWidth(80)
        self.all_btn.clicked.connect(self._on_all_clicked)
        controls.addWidget(self.all_btn)

        # Search bar (only visible in All mode)
        self.search_input = QLineEdit()
        self.search_input.setStyleSheet(SEARCH_STYLE)
        self.search_input.setPlaceholderText("Search by driver name or team...")
        self.search_input.setFixedWidth(280)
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

        # Active filters label
        self.active_filters_label = QLabel()
        self.active_filters_label.setStyleSheet("color: #e10600; font-size: 12px;")
        self.active_filters_label.setVisible(False)
        controls.addWidget(self.active_filters_label)

        controls.addStretch()
        layout.addLayout(controls)

        # Stacked widget for card/table views
        self.stack = QStackedWidget()
        layout.addWidget(self.stack, 1)

        # Card view (scroll area with grid)
        self.card_scroll = QScrollArea()
        self.card_scroll.setWidgetResizable(True)
        self.card_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.card_scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        self.card_container = QWidget()
        self.card_layout = QGridLayout(self.card_container)
        self.card_layout.setSpacing(15)
        self.card_layout.setContentsMargins(0, 0, 0, 0)
        # Set equal column stretch for 6 columns
        for i in range(6):
            self.card_layout.setColumnStretch(i, 1)
        self.card_scroll.setWidget(self.card_container)
        self.stack.addWidget(self.card_scroll)

        # Table view
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Name", "Code", "Number", "Nationality", "DOB"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.doubleClicked.connect(self._on_table_double_click)
        self.stack.addWidget(self.table)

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

    def _load_drivers(self):
        """Load drivers based on current selection."""
        if self.show_all:
            # Check if any filters or search are active
            if self._search_term or self._filter_nationality or self._filter_constructor:
                drivers = self.qm.filter_drivers(
                    search_term=self._search_term,
                    nationality=self._filter_nationality,
                    constructor_name=self._filter_constructor,
                    sort_by_age=True  # Always sort by age in All mode
                )
            else:
                # Default: sorted by age (youngest to oldest)
                drivers = self.qm.get_all_drivers_sorted_by_age(limit=1000)
            self._display_table(drivers)
            self.stack.setCurrentWidget(self.table)
        else:
            drivers = self.qm.get_drivers_by_season(self.current_year)
            self._display_cards(drivers)
            self.stack.setCurrentWidget(self.card_scroll)

    def _display_cards(self, drivers: list):
        """Display drivers as cards in a grid."""
        while self.card_layout.count():
            item = self.card_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        cols = 6
        for i, driver in enumerate(drivers):
            card = DriverCard(driver)
            card.clicked.connect(self._on_card_clicked)
            row = i // cols
            col = i % cols
            self.card_layout.addWidget(card, row, col)

    def _display_table(self, drivers: list):
        """Display drivers in a table."""
        self.table.setRowCount(len(drivers))
        for i, driver in enumerate(drivers):
            name_item = QTableWidgetItem(f"{driver['forename']} {driver['surname']}")
            name_item.setData(Qt.ItemDataRole.UserRole, driver.get('driver_id'))
            self.table.setItem(i, 0, name_item)
            self.table.setItem(i, 1, QTableWidgetItem(driver.get('code') or '-'))
            self.table.setItem(i, 2, QTableWidgetItem(
                str(driver.get('number')) if driver.get('number') else '-'
            ))
            self.table.setItem(i, 3, QTableWidgetItem(driver.get('nationality') or '-'))
            self.table.setItem(i, 4, QTableWidgetItem(
                str(driver.get('dob')) if driver.get('dob') else '-'
            ))

    def _on_card_clicked(self, driver_id: int):
        """Handle card click."""
        self.driver_selected.emit(driver_id)

    def _on_table_double_click(self, index):
        """Handle table double click."""
        row = index.row()
        item = self.table.item(row, 0)
        if item:
            driver_id = item.data(Qt.ItemDataRole.UserRole)
            if driver_id:
                self.driver_selected.emit(driver_id)

    def _on_season_changed(self, text: str):
        """Handle season selection change."""
        if text:
            self.show_all = False
            self.current_year = int(text)
            # Hide search and filter controls in season mode
            self.search_input.setVisible(False)
            self.filter_btn.setVisible(False)
            self.filter_btn.setChecked(False)
            self.active_filters_label.setVisible(False)
            # Clear filters
            self._search_term = None
            self._filter_nationality = None
            self._filter_constructor = None
            self.search_input.clear()
            self._update_button_styles()
            self._load_drivers()

    def _on_all_clicked(self):
        """Handle All button click."""
        self.show_all = True
        # Show search and filter controls
        self.search_input.setVisible(True)
        self.filter_btn.setVisible(True)
        self._update_button_styles()
        self._load_drivers()

    def _on_search_changed(self, text: str):
        """Handle search input change with debouncing."""
        # Restart the timer on each keystroke
        self._search_timer.stop()
        self._search_timer.start(300)  # 300ms debounce

    def _perform_search(self):
        """Execute the search after debounce."""
        self._search_term = self.search_input.text().strip() or None
        self._load_drivers()

    def _on_filter_clicked(self):
        """Open the filter dialog."""
        nationalities = self.qm.get_nationalities()
        constructors = self.qm.get_constructor_names()

        dialog = DriverFilterDialog(
            self,
            nationalities,
            constructors,
            self._filter_nationality,
            self._filter_constructor
        )

        if dialog.exec():
            filters = dialog.get_filters()
            self._filter_nationality = filters['nationality']
            self._filter_constructor = filters['constructor']
            self._update_active_filters_label()
            self._load_drivers()

        # Update button checked state
        self.filter_btn.setChecked(
            self._filter_nationality is not None or self._filter_constructor is not None
        )

    def _update_active_filters_label(self):
        """Update the label showing active filters."""
        filters = []
        if self._filter_nationality:
            filters.append(f"Nationality: {self._filter_nationality}")
        if self._filter_constructor:
            filters.append(f"Team: {self._filter_constructor}")

        if filters:
            self.active_filters_label.setText(" | ".join(filters))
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





"""Home dashboard"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QScrollArea, QSizePolicy
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPixmap

#from database.queries import QueryManager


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





"""Login page"""

import hashlib
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QFrame, QStackedWidget, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

#from database.queries import QueryManager


# Styles
INPUT_STYLE = """
    QLineEdit {
        background-color: #252542;
        color: #ffffff;
        border: 1px solid #2a2a4a;
        border-radius: 8px;
        padding: 12px 16px;
        font-size: 14px;
    }
    QLineEdit:focus {
        border-color: #e10600;
    }
    QLineEdit::placeholder {
        color: #666;
    }
"""

PRIMARY_BTN_STYLE = """
    QPushButton {
        background-color: #e10600;
        color: #ffffff;
        border: none;
        border-radius: 8px;
        padding: 14px 24px;
        font-size: 14px;
        font-weight: bold;
    }
    QPushButton:hover {
        background-color: #ff1a1a;
    }
    QPushButton:pressed {
        background-color: #b80500;
    }
"""

SECONDARY_BTN_STYLE = """
    QPushButton {
        background-color: transparent;
        color: #888;
        border: 1px solid #2a2a4a;
        border-radius: 8px;
        padding: 14px 24px;
        font-size: 14px;
    }
    QPushButton:hover {
        border-color: #e10600;
        color: #ffffff;
    }
"""

LINK_BTN_STYLE = """
    QPushButton {
        background-color: transparent;
        color: #e10600;
        border: none;
        padding: 8px;
        font-size: 13px;
    }
    QPushButton:hover {
        color: #ff1a1a;
        text-decoration: underline;
    }
"""


def hash_password(password: str) -> str:
    """Simple password hashing using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()


class LoginView(QWidget):
    """Login page with authentication options."""

    login_successful = pyqtSignal(dict)  # Emits user data on successful login
    guest_access = pyqtSignal()  # Emits when guest access is selected

    def __init__(self):
        super().__init__()
        self.qm = QueryManager()
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Center container
        center_container = QWidget()
        center_layout = QVBoxLayout(center_container)
        center_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Card frame
        card = QFrame()
        card.setFixedWidth(400)
        card.setStyleSheet("""
            QFrame {
                background-color: #1a1a2e;
                border-radius: 16px;
                border: 1px solid #2a2a4a;
            }
        """)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(40, 40, 40, 40)
        card_layout.setSpacing(20)

        # Logo/Title
        logo = QLabel("F1 Stats")
        logo.setFont(QFont("Arial", 28, QFont.Weight.Bold))
        logo.setStyleSheet("color: #e10600; border: none;")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(logo)

        subtitle = QLabel("Formula 1 Statistics")
        subtitle.setStyleSheet("color: #888; font-size: 14px; border: none;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(subtitle)

        card_layout.addSpacing(20)

        # Stacked widget for login/signup forms
        self.form_stack = QStackedWidget()
        self.form_stack.setStyleSheet("background: transparent; border: none;")

        # Login form
        login_form = self._create_login_form()
        self.form_stack.addWidget(login_form)

        # Sign up form
        signup_form = self._create_signup_form()
        self.form_stack.addWidget(signup_form)

        card_layout.addWidget(self.form_stack)

        # Guest access button
        card_layout.addSpacing(10)

        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet("background-color: #2a2a4a; border: none;")
        separator.setFixedHeight(1)
        card_layout.addWidget(separator)

        card_layout.addSpacing(10)

        guest_btn = QPushButton("Continue as Guest")
        guest_btn.setStyleSheet(SECONDARY_BTN_STYLE)
        guest_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        guest_btn.clicked.connect(self._on_guest_clicked)
        card_layout.addWidget(guest_btn)

        center_layout.addWidget(card)
        layout.addWidget(center_container)

    def _create_login_form(self) -> QWidget:
        """Create the login form."""
        form = QWidget()
        form.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(form)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)

        # Username/Email input
        self.login_username = QLineEdit()
        self.login_username.setPlaceholderText("Username or Email")
        self.login_username.setStyleSheet(INPUT_STYLE)
        layout.addWidget(self.login_username)

        # Password input
        self.login_password = QLineEdit()
        self.login_password.setPlaceholderText("Password")
        self.login_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.login_password.setStyleSheet(INPUT_STYLE)
        self.login_password.returnPressed.connect(self._on_login_clicked)
        layout.addWidget(self.login_password)

        # Error label
        self.login_error = QLabel()
        self.login_error.setStyleSheet("color: #e10600; font-size: 12px; border: none;")
        self.login_error.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.login_error.setVisible(False)
        layout.addWidget(self.login_error)

        # Login button
        login_btn = QPushButton("Login")
        login_btn.setStyleSheet(PRIMARY_BTN_STYLE)
        login_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        login_btn.clicked.connect(self._on_login_clicked)
        layout.addWidget(login_btn)

        # Switch to signup
        switch_layout = QHBoxLayout()
        switch_label = QLabel("Don't have an account?")
        switch_label.setStyleSheet("color: #888; font-size: 13px; border: none;")
        switch_layout.addWidget(switch_label)

        switch_btn = QPushButton("Sign Up")
        switch_btn.setStyleSheet(LINK_BTN_STYLE)
        switch_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        switch_btn.clicked.connect(lambda: self._switch_form(1))
        switch_layout.addWidget(switch_btn)

        switch_layout.addStretch()
        layout.addLayout(switch_layout)

        return form

    def _create_signup_form(self) -> QWidget:
        """Create the sign up form."""
        form = QWidget()
        form.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(form)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)

        # Username input
        self.signup_username = QLineEdit()
        self.signup_username.setPlaceholderText("Username")
        self.signup_username.setStyleSheet(INPUT_STYLE)
        layout.addWidget(self.signup_username)

        # Email input
        self.signup_email = QLineEdit()
        self.signup_email.setPlaceholderText("Email")
        self.signup_email.setStyleSheet(INPUT_STYLE)
        layout.addWidget(self.signup_email)

        # Password input
        self.signup_password = QLineEdit()
        self.signup_password.setPlaceholderText("Password")
        self.signup_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.signup_password.setStyleSheet(INPUT_STYLE)
        layout.addWidget(self.signup_password)

        # Confirm password input
        self.signup_confirm = QLineEdit()
        self.signup_confirm.setPlaceholderText("Confirm Password")
        self.signup_confirm.setEchoMode(QLineEdit.EchoMode.Password)
        self.signup_confirm.setStyleSheet(INPUT_STYLE)
        self.signup_confirm.returnPressed.connect(self._on_signup_clicked)
        layout.addWidget(self.signup_confirm)

        # Error label
        self.signup_error = QLabel()
        self.signup_error.setStyleSheet("color: #e10600; font-size: 12px; border: none;")
        self.signup_error.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.signup_error.setVisible(False)
        layout.addWidget(self.signup_error)

        # Sign up button
        signup_btn = QPushButton("Create Account")
        signup_btn.setStyleSheet(PRIMARY_BTN_STYLE)
        signup_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        signup_btn.clicked.connect(self._on_signup_clicked)
        layout.addWidget(signup_btn)

        # Switch to login
        switch_layout = QHBoxLayout()
        switch_label = QLabel("Already have an account?")
        switch_label.setStyleSheet("color: #888; font-size: 13px; border: none;")
        switch_layout.addWidget(switch_label)

        switch_btn = QPushButton("Login")
        switch_btn.setStyleSheet(LINK_BTN_STYLE)
        switch_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        switch_btn.clicked.connect(lambda: self._switch_form(0))
        switch_layout.addWidget(switch_btn)

        switch_layout.addStretch()
        layout.addLayout(switch_layout)

        return form

    def _switch_form(self, index: int):
        """Switch between login and signup forms."""
        self.form_stack.setCurrentIndex(index)
        # Clear errors and fields
        self.login_error.setVisible(False)
        self.signup_error.setVisible(False)
        self.login_username.clear()
        self.login_password.clear()
        self.signup_username.clear()
        self.signup_email.clear()
        self.signup_password.clear()
        self.signup_confirm.clear()

    def _on_login_clicked(self):
        """Handle login button click."""
        username = self.login_username.text().strip()
        password = self.login_password.text()

        # Validate inputs
        if not username or not password:
            self._show_login_error("Please enter username and password")
            return

        # Check credentials
        user = self.qm.authenticate_user(username, hash_password(password))

        if user:
            self.login_successful.emit(user)
        else:
            self._show_login_error("Invalid username or password")

    def _on_signup_clicked(self):
        """Handle sign up button click."""
        username = self.signup_username.text().strip()
        email = self.signup_email.text().strip()
        password = self.signup_password.text()
        confirm = self.signup_confirm.text()

        # Validate inputs
        if not username or not email or not password:
            self._show_signup_error("Please fill in all fields")
            return

        if len(username) < 3:
            self._show_signup_error("Username must be at least 3 characters")
            return

        if '@' not in email or '.' not in email:
            self._show_signup_error("Please enter a valid email address")
            return

        if len(password) < 4:
            self._show_signup_error("Password must be at least 4 characters")
            return

        if password != confirm:
            self._show_signup_error("Passwords do not match")
            return

        # Check if username exists
        existing = self.qm.get_user_by_username(username)
        if existing:
            self._show_signup_error("Username already exists")
            return

        # Check if email exists
        existing_email = self.qm.get_user_by_email(email)
        if existing_email:
            self._show_signup_error("Email already registered")
            return

        # Create user
        try:
            user_id = self.qm.create_user(username, hash_password(password), email)
            if user_id:
                user = {
                    'user_id': user_id,
                    'username': username,
                    'email': email
                }
                self.login_successful.emit(user)
            else:
                self._show_signup_error("Failed to create account")
        except Exception as e:
            self._show_signup_error("Failed to create account")

    def _on_guest_clicked(self):
        """Handle guest access button click."""
        self.guest_access.emit()

    def _show_login_error(self, message: str):
        """Show error message on login form."""
        self.login_error.setText(message)
        self.login_error.setVisible(True)

    def _show_signup_error(self, message: str):
        """Show error message on signup form."""
        self.signup_error.setText(message)
        self.signup_error.setVisible(True)





"""Race detail page"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QScrollArea, QTableWidget, QTableWidgetItem, QHeaderView,
    QTabWidget
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

#from database.queries import QueryManager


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
        race_info_text = "\n".join([f"{k}: {v}" for k, v in race_info.items()])
        race_card = InfoCard("Race Information", race_info_text)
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
            winner_info_text = "\n".join([f"{k}: {v}" for k, v in winner_info.items()])
            winner_card = InfoCard("Race Winner", winner_info_text)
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





"""Races list view"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QTableWidget, QTableWidgetItem, QHeaderView,
    QFrame, QAbstractItemView, QLineEdit, QDialog
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QFont

#from database.queries import QueryManager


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


class RaceFilterDialog(QDialog):
    """Dialog for applying race filters."""

    def __init__(self, parent, winning_drivers: list, winning_constructors: list,
                 current_driver: str = None, current_constructor: str = None):
        super().__init__(parent)
        self.setWindowTitle("Filter Races")
        self.setModal(True)
        self.setFixedSize(400, 280)
        self.setStyleSheet("""
            QDialog {
                background-color: #0f1729;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)

        # Title
        title = QLabel("Filter Races")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #ffffff;")
        layout.addWidget(title)

        # Winning driver filter
        driver_layout = QHBoxLayout()
        driver_label = QLabel("Winning Driver:")
        driver_label.setStyleSheet("color: #888; font-size: 13px; min-width: 120px;")
        driver_layout.addWidget(driver_label)

        self.driver_combo = QComboBox()
        self.driver_combo.setStyleSheet(COMBO_STYLE)
        self.driver_combo.addItem("All", None)
        for driver in winning_drivers:
            self.driver_combo.addItem(driver, driver)
        if current_driver:
            index = self.driver_combo.findData(current_driver)
            if index >= 0:
                self.driver_combo.setCurrentIndex(index)
        driver_layout.addWidget(self.driver_combo, 1)
        layout.addLayout(driver_layout)

        # Winning constructor filter
        const_layout = QHBoxLayout()
        const_label = QLabel("Winning Team:")
        const_label.setStyleSheet("color: #888; font-size: 13px; min-width: 120px;")
        const_layout.addWidget(const_label)

        self.constructor_combo = QComboBox()
        self.constructor_combo.setStyleSheet(COMBO_STYLE)
        self.constructor_combo.addItem("All", None)
        for const in winning_constructors:
            self.constructor_combo.addItem(const, const)
        if current_constructor:
            index = self.constructor_combo.findData(current_constructor)
            if index >= 0:
                self.constructor_combo.setCurrentIndex(index)
        const_layout.addWidget(self.constructor_combo, 1)
        layout.addLayout(const_layout)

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
        self.driver_combo.setCurrentIndex(0)
        self.constructor_combo.setCurrentIndex(0)

    def get_filters(self) -> dict:
        return {
            'winning_driver': self.driver_combo.currentData(),
            'winning_constructor': self.constructor_combo.currentData()
        }


class RacesView(QWidget):
    """Races page with season filter and table view."""

    race_selected = pyqtSignal(int)

    def __init__(self):
        super().__init__()
        self.qm = QueryManager()
        self.current_year = 2024
        self.show_all = False

        # Search and filter state
        self._search_term = None
        self._filter_winning_driver = None
        self._filter_winning_constructor = None

        # Search debounce timer
        self._search_timer = QTimer()
        self._search_timer.setSingleShot(True)
        self._search_timer.timeout.connect(self._perform_search)

        self._setup_ui()
        self._load_seasons()
        self._load_races()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        # Header title
        header = QLabel("Races")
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

        # All button
        self.all_btn = QPushButton("All")
        self.all_btn.setObjectName("filterBtn")
        self.all_btn.setFixedWidth(80)
        self.all_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.all_btn.clicked.connect(self._on_all_clicked)
        controls.addWidget(self.all_btn)

        # Search bar (only visible in All mode)
        self.search_input = QLineEdit()
        self.search_input.setStyleSheet(SEARCH_STYLE)
        self.search_input.setPlaceholderText("Search by Grand Prix name...")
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

        # Active filters label
        self.active_filters_label = QLabel()
        self.active_filters_label.setStyleSheet("color: #e10600; font-size: 12px;")
        self.active_filters_label.setVisible(False)
        controls.addWidget(self.active_filters_label)

        controls.addStretch()
        layout.addLayout(controls)

        # Table section
        table_section = QFrame()
        table_section.setStyleSheet("""
            QFrame {
                background-color: #1a1a2e;
                border-radius: 12px;
            }
        """)
        table_layout = QVBoxLayout(table_section)
        table_layout.setContentsMargins(0, 0, 0, 0)

        # Table view
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["Grand Prix", "Date", "Winner", "Team", "Laps", "Time"])

        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #1a1a2e;
                color: #ffffff;
                border: none;
                gridline-color: #2a2a4a;
                border-radius: 12px;
            }
            QTableWidget::item {
                padding: 12px;
                border-bottom: 1px solid #2a2a4a;
            }
            QTableWidget::item:selected {
                background-color: #e10600;
            }
            QTableWidget::item:hover {
                background-color: #252542;
            }
            QHeaderView::section {
                background-color: #252542;
                color: #888;
                border: none;
                padding: 14px;
                font-weight: bold;
                font-size: 12px;
            }
            QScrollBar:vertical {
                background-color: #1a1a2e;
                width: 10px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background-color: #2a2a4a;
                border-radius: 5px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #3a3a5a;
            }
        """)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)

        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        self.table.doubleClicked.connect(self._on_table_double_click)

        table_layout.addWidget(self.table)
        layout.addWidget(table_section, 1)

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

    def _load_races(self):
        """Load races based on current selection."""
        if self.show_all:
            # Check if any filters or search are active
            if self._search_term or self._filter_winning_driver or self._filter_winning_constructor:
                races = self.qm.filter_races(
                    search_term=self._search_term,
                    winning_driver=self._filter_winning_driver,
                    winning_constructor=self._filter_winning_constructor,
                    limit=1000
                )
            else:
                races = self.qm.get_races_with_winners(limit=1000)
        else:
            races = self.qm.get_races_with_winners(year=self.current_year, limit=100)
        self._display_table(races)

    def _display_table(self, races: list):
        """Display races in a table."""
        self.table.setRowCount(len(races))
        for i, race in enumerate(races):
            # Grand Prix (store race_id in UserRole)
            gp_item = QTableWidgetItem(race.get('name', '-'))
            gp_item.setData(Qt.ItemDataRole.UserRole, race.get('race_id'))
            self.table.setItem(i, 0, gp_item)

            # Date
            date_item = QTableWidgetItem(str(race.get('date', '-')))
            date_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 1, date_item)

            # Winner
            winner_item = QTableWidgetItem(race.get('winner', '-'))
            if race.get('winner') and race.get('winner') != '-':
                winner_item.setForeground(Qt.GlobalColor.green)
            self.table.setItem(i, 2, winner_item)

            # Team
            team_item = QTableWidgetItem(race.get('team', '-'))
            team_item.setForeground(Qt.GlobalColor.cyan)
            self.table.setItem(i, 3, team_item)

            # Laps
            laps_item = QTableWidgetItem(str(race.get('laps', '-')))
            laps_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 4, laps_item)

            # Time
            time_item = QTableWidgetItem(str(race.get('time', '-')))
            time_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 5, time_item)

    def _on_table_double_click(self, index):
        """Handle table double click."""
        row = index.row()
        item = self.table.item(row, 0)
        if item:
            race_id = item.data(Qt.ItemDataRole.UserRole)
            if race_id:
                self.race_selected.emit(race_id)

    def _on_season_changed(self, text: str):
        """Handle season selection change."""
        if text:
            self.show_all = False
            self.current_year = int(text)
            # Hide search and filter controls in season mode
            self.search_input.setVisible(False)
            self.filter_btn.setVisible(False)
            self.filter_btn.setChecked(False)
            self.active_filters_label.setVisible(False)
            # Clear filters
            self._search_term = None
            self._filter_winning_driver = None
            self._filter_winning_constructor = None
            self.search_input.clear()
            self._update_button_styles()
            self._load_races()

    def _on_all_clicked(self):
        """Handle All button click."""
        self.show_all = True
        # Show search and filter controls
        self.search_input.setVisible(True)
        self.filter_btn.setVisible(True)
        self._update_button_styles()
        self._load_races()

    def _on_search_changed(self, text: str):
        """Handle search input change with debouncing."""
        self._search_timer.stop()
        self._search_timer.start(300)

    def _perform_search(self):
        """Execute the search after debounce."""
        self._search_term = self.search_input.text().strip() or None
        self._load_races()

    def _on_filter_clicked(self):
        """Open the filter dialog."""
        winning_drivers = self.qm.get_race_winning_drivers()
        winning_constructors = self.qm.get_race_winning_constructors()

        dialog = RaceFilterDialog(
            self,
            winning_drivers,
            winning_constructors,
            self._filter_winning_driver,
            self._filter_winning_constructor
        )

        if dialog.exec():
            filters = dialog.get_filters()
            self._filter_winning_driver = filters['winning_driver']
            self._filter_winning_constructor = filters['winning_constructor']
            self._update_active_filters_label()
            self._load_races()

        # Update button checked state
        self.filter_btn.setChecked(
            self._filter_winning_driver is not None or self._filter_winning_constructor is not None
        )

    def _update_active_filters_label(self):
        """Update the label showing active filters."""
        filters = []
        if self._filter_winning_driver:
            filters.append(f"Winner: {self._filter_winning_driver}")
        if self._filter_winning_constructor:
            filters.append(f"Team: {self._filter_winning_constructor}")

        if filters:
            self.active_filters_label.setText(" | ".join(filters))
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
                    border: none;
                    border-radius: 6px;
                    padding: 8px 15px;
                    font-size: 13px;
                    font-weight: bold;
                }
            """)
        else:
            self.all_btn.setStyleSheet("""
                QPushButton {
                    background-color: #252542;
                    color: #888;
                    border: 1px solid #2a2a4a;
                    border-radius: 6px;
                    padding: 8px 15px;
                    font-size: 13px;
                }
                QPushButton:hover {
                    background-color: #2a2a4a;
                    color: white;
                    border-color: #e10600;
                }
            """)





"""Seasons view"""

from datetime import date
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QTableWidget, QTableWidgetItem, QHeaderView,
    QFrame, QTabWidget, QScrollArea
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor

#from database.queries import QueryManager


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

# SEASONS SEASONS SEASONS SEASONS SEASONS SEASONS SEASONS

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


# MAIN WINDOW MAIN WINDOW MAIN WINDOW MAIN WINDOW MAIN WINDOW MAIN WINDOW MAIN WINDOW

"""Main window avec navbar horizontal"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QStackedWidget, QLabel, QFrame
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

#from gui.styles import MAIN_STYLESHEET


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
        #from gui.views.driver_detail import DriverDetailView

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
        #from gui.views.constructor_details import ConstructorDetailsView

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
        #from gui.views.race_detail import RaceDetailView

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
        #from gui.views.circuit_detail import CircuitDetailView

        # Create detail view if it doesn't exist
        if "circuit_detail" not in self.views:
            detail_view = CircuitDetailView()
            detail_view.back_requested.connect(lambda: self._navigate("circuits"))
            self.add_view("circuit_detail", detail_view)

        # Load circuit data and show view
        self.views["circuit_detail"].load_circuit(circuit_id)
        self._navigate("circuit_detail")
        
        
        
#MAIN APP MAIN APP MAIN APP MAIN APP MAIN APP MAIN APP MAIN APP

"""F1 Stats app - entry point"""

import sys
from PyQt6.QtWidgets import QApplication, QStackedWidget, QWidget, QVBoxLayout

#from gui.main_window import MainWindow
#from gui.views.constructors import ConstructorsView
#from gui.views.home import HomeView
#from gui.views.drivers import DriversView
#from gui.views.races import RacesView
#from gui.views.seasons import SeasonsView
#from gui.views.circuits import CircuitsView
#from gui.views.login import LoginView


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
    
    
    
    
    
    
    
    
    
    
    
    
    
    



    

    
    

    
