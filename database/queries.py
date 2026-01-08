"""SQL queries centralisees"""

from typing import List, Dict, Any, Optional
from .connection import DatabaseConnection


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
        query = """None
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
