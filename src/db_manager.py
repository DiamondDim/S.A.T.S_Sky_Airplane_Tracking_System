import psycopg2
from typing import List, Tuple, Optional, Any


class DBManager:
    """
    Класс для управления подключением и выполнения запросов к базе данных PostgreSQL.
    Реализует методы для получения статистики и фильтрации данных о самолетах.
    """

    def __init__(self, dbname: str, user: str, password: str, host: str, port: int) -> None:
        self.dbname = dbname
        self.user = user
        self.password = password
        self.host = host
        self.port = port
        self.conn: Optional[psycopg2.extensions.connection] = None

    def connect(self) -> None:
        """Устанавливает соединение с базой данных."""
        self.conn = psycopg2.connect(
            dbname=self.dbname,
            user=self.user,
            password=self.password,
            host=self.host,
            port=self.port
        )

    def disconnect(self) -> None:
        """Закрывает соединение с базой данных."""
        if self.conn:
            self.conn.close()
            self.conn = None

    def get_countries_and_aeroplanes_count(self) -> List[Tuple[str, int]]:
        """
        Получает список всех стран и количество самолетов в их воздушных пространствах.
        Использует JOIN и GROUP BY.
        """
        if not self.conn:
            raise ConnectionError("Нет подключения к базе данных")

        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT c.name, COUNT(a.id) 
                FROM countries c
                LEFT JOIN aeroplanes a ON c.id = a.country_id
                GROUP BY c.name
                ORDER BY COUNT(a.id) DESC
            """)
            return cur.fetchall()

    def get_all_aeroplanes(self) -> List[Tuple[Any, ...]]:
        """Получает список всех воздушных судов с информацией о стране."""
        if not self.conn:
            raise ConnectionError("Нет подключения к базе данных")

        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT a.icao24, a.callsign, c.name AS country, a.velocity, a.altitude
                FROM aeroplanes a
                JOIN countries c ON a.country_id = c.id
            """)
            return cur.fetchall()

    def get_avg_speed(self) -> Optional[float]:
        """Получает среднюю скорость по всем самолетам."""
        if not self.conn:
            raise ConnectionError("Нет подключения к базе данных")

        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT AVG(velocity) 
                FROM aeroplanes 
                WHERE velocity IS NOT NULL
            """)
            result = cur.fetchone()
            return float(result[0]) if result and result[0] is not None else 0.0

    def get_aeroplanes_with_higher_speed(self) -> List[Tuple[Any, ...]]:
        """Получает список всех самолетов, у которых скорость выше средней."""
        if not self.conn:
            raise ConnectionError("Нет подключения к базе данных")

        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT a.icao24, a.callsign, c.name AS country, a.velocity, a.altitude
                FROM aeroplanes a
                JOIN countries c ON a.country_id = c.id
                WHERE a.velocity > (
                    SELECT AVG(velocity) 
                    FROM aeroplanes 
                    WHERE velocity IS NOT NULL
                )
                ORDER BY a.velocity DESC
            """)
            return cur.fetchall()

    def get_aeroplanes_with_keyword(self, keyword: str) -> List[Tuple[Any, ...]]:
        """
        Получает список всех самолетов, в позывном которых содержатся переданные символы.
        Использует ILIKE для регистронезависимого поиска.
        """
        if not self.conn:
            raise ConnectionError("Нет подключения к базе данных")

        search_pattern = f"%{keyword}%"
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT a.icao24, a.callsign, c.name AS country, a.velocity, a.altitude
                FROM aeroplanes a
                JOIN countries c ON a.country_id = c.id
                WHERE a.callsign ILIKE %s
            """, (search_pattern,))
            return cur.fetchall()
