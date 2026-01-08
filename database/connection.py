"""DB connexion simple"""

import psycopg2


class DatabaseConnection:
    """Connexion PostgreSQL"""

    def __init__(self):
        self.conn = psycopg2.connect(
            database="f1_statistics",
            user="l3info_66",
            host="localhost",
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
