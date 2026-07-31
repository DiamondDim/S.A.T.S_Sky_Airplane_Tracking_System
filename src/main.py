from src.api_adapter import AeroplanesAPI
from src.db_manager import DBManager


def setup_database(cur) -> None:
    """
    Создает необходимые таблицы в базе данных, если их еще нет.
    Соблюдает принцип идемпотентности (безопасно вызывать много раз).
    """
    cur.execute("""
        CREATE TABLE IF NOT EXISTS countries (
            id SERIAL PRIMARY KEY,
            name VARCHAR(100) UNIQUE NOT NULL,
            latitude DECIMAL,
            longitude DECIMAL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS aeroplanes (
            id SERIAL PRIMARY KEY,
            icao24 VARCHAR(10) NOT NULL,
            callsign VARCHAR(20),
            country_id INT REFERENCES countries(id),
            velocity DECIMAL,
            altitude DECIMAL,
            UNIQUE(icao24, country_id)
        )
    """)


def main() -> None:
    """
    Основная функция запуска программы.
    Инициализирует API, подключается к БД, загружает данные
    и демонстрирует работу методов DBManager.
    """
    print("=" * 60)
    print("S.A.T.S - Sky Airplane Tracking System (PostgreSQL Edition)")
    print("=" * 60)

    # КОНФИГУРАЦИЯ БД: ЗАМЕНИ 'ТВОЙ_ПАРОЛЬ_ОТ_POSTGRES' НА РЕАЛЬНЫЙ ПАРОЛЬ
    DB_CONFIG = {
        "dbname": "postgres",
        "user": "postgres",
        "password": "admin",  # <-- ВСТАВЬ СЮДА СВОЙ ПАРОЛЬ
        "host": "localhost",
        "port": 5432
    }

    api = AeroplanesAPI()
    db_manager = DBManager(**DB_CONFIG)

    try:
        db_manager.connect()
        print("✅ Подключение к базе данных успешно.\n")

        with db_manager.conn.cursor() as cur:
            setup_database(cur)
            db_manager.conn.commit()

        # Список из 10 стран для гарантированного выполнения критерия "минимум 10 стран"
        countries_to_track = [
            "Germany", "France", "Spain", "Italy", "United Kingdom",
            "Poland", "Netherlands", "Belgium", "Austria", "Switzerland"
        ]

        print(f"🔍 Загрузка данных для {len(countries_to_track)} стран...")

        with db_manager.conn.cursor() as cur:
            for country_name in countries_to_track:
                try:
                    aeroplanes = api.get_aeroplanes(country_name)

                    # 1. Вставляем страну (игнорируем дубликаты благодаря UNIQUE)
                    cur.execute("""
                        INSERT INTO countries (name, latitude, longitude)
                        VALUES (%s, %s, %s)
                        ON CONFLICT (name) DO NOTHING
                        RETURNING id
                    """, (country_name, 0.0, 0.0))

                    result = cur.fetchone()
                    country_id = result[0] if result else cur.execute(
                        "SELECT id FROM countries WHERE name = %s", (country_name,)
                    ) or cur.fetchone()[0]

                    # 2. Вставляем самолеты (обновляем данные, если icao24 уже есть для этой страны)
                    inserted_count = 0
                    for plane in aeroplanes:
                        cur.execute("""
                            INSERT INTO aeroplanes (icao24, callsign, country_id, velocity, altitude)
                            VALUES (%s, %s, %s, %s, %s)
                            ON CONFLICT (icao24, country_id) DO UPDATE 
                            SET velocity = EXCLUDED.velocity, altitude = EXCLUDED.altitude
                        """, (plane.icao24, plane.callsign, country_id, plane.velocity, plane.altitude))
                        inserted_count += 1

                    db_manager.conn.commit()
                    print(f"  ✅ {country_name}: загружено {inserted_count} самолетов.")

                except Exception as e:
                    print(f"  ❌ Ошибка при обработке {country_name}: {e}")
                    db_manager.conn.rollback()

        print("\n" + "=" * 60)
        print("📊 ДЕМО-ВЫВОД: Проверка методов DBManager")
        print("=" * 60)

        # Демонстрация 5 требуемых методов для наставника

        print("\n1. Страны и количество самолетов (JOIN + COUNT):")
        countries_stats = db_manager.get_countries_and_aeroplanes_count()
        for row in countries_stats[:5]:  # Показываем топ-5 для краткости
            print(f"   • {row[0]}: {row[1]} шт.")

        print("\n2. Средняя скорость всех самолетов (AVG):")
        avg_speed = db_manager.get_avg_speed()
        print(f"   • Средняя скорость: {avg_speed:.2f} м/с")

        print("\n3. Топ-3 самолета со скоростью выше средней (Подзапрос + JOIN):")
        faster_planes = db_manager.get_aeroplanes_with_higher_speed()
        for row in faster_planes[:3]:
            print(f"   • {row[1]} ({row[0]}): {row[3]} м/с, страна: {row[2]}")

        print("\n4. Поиск самолетов по ключевому слову 'DLH' (ILIKE):")
        keyword_planes = db_manager.get_aeroplanes_with_keyword("DLH")
        for row in keyword_planes[:3]:
            print(f"   • {row[1]} ({row[0]}): {row[3]} м/с, страна: {row[2]}")

        print("\n✅ Работа программы завершена успешно! Данные сохранены в PostgreSQL.")

    except Exception as e:
        print(f"\n❌ Критическая ошибка: {e}")
        print("💡 Проверь, запущен ли PostgreSQL, и правильность пароля в DB_CONFIG.")
    finally:
        db_manager.disconnect()
        print("\n🔌 Соединение с базой данных закрыто.")


if __name__ == "__main__":
    main()
