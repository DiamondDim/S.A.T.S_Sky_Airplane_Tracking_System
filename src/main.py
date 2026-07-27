from src.api_adapter import AeroplanesAPI
from src.storage import JSONStorage


def user_interaction() -> None:
    """Функция для взаимодействия с пользователем через консоль."""
    api = AeroplanesAPI()
    storage = JSONStorage("saved_aeroplanes.json")

    print("=" * 50)
    print("S.A.T.S - Sky Airplane Tracking System")
    print("=" * 50)
    print("Введите 'Stop' для выхода из программы в любой момент.")
    print()

    country_input = input("Введите название страны (например, Spain или Germany): ").strip()

    # Проверка на стоп-слово
    if country_input.lower() == "stop":
        print("👋 Программа завершена по запросу пользователя.")
        return

    if not country_input:
        print("❌ Страна не указана. Завершение работы.")
        return

    try:
        print(f"\n🔍 Загрузка данных для страны: {country_input}...")
        aeroplanes = api.get_aeroplanes(country_input)
        print(f"✅ Найдено самолетов: {len(aeroplanes)}")

        # Сохраняем в JSON
        for plane in aeroplanes:
            storage.add_aeroplane(plane)
        print("💾 Данные успешно сохранены в JSON-файл.")

        # Топ N по высоте
        top_n_str = input(
            "\nВведите количество самолетов для вывода в топ N по высоте (или 'Stop' для выхода): ").strip()

        if top_n_str.lower() == "stop":
            print("👋 Программа завершена по запросу пользователя.")
            return

        try:
            top_n = int(top_n_str)
            if top_n <= 0:
                raise ValueError
        except ValueError:
            print("⚠️ Некорректное число, используем 5 по умолчанию.")
            top_n = 5

        # Сортировка по высоте (DESC)
        sorted_planes = sorted(aeroplanes, key=lambda x: x.altitude, reverse=True)
        top_planes = sorted_planes[:top_n]

        print(f"\n{'=' * 50}")
        print(f" ТОП {top_n} самолетов по высоте")
        print("=" * 50)
        for i, p in enumerate(top_planes, 1):
            print(
                f"{i}. Позывной: {p.callsign:<10} | "
                f"Высота: {p.altitude:>8.2f} м | "
                f"Скорость: {p.velocity:>7.2f} м/с | "
                f"Страна: {p.country}"
            )

        # Фильтрация по стране регистрации
        filter_country = input(
            "\n🔍 Введите страну регистрации для фильтрации "
            "(или нажмите Enter, чтобы пропустить, или 'Stop' для выхода): "
        ).strip()

        if filter_country.lower() == "stop":
            print("👋 Программа завершена по запросу пользователя.")
            return

        if filter_country:
            filtered = storage.filter_aeroplanes(filter_country)
            print(f"\n{'=' * 50}")
            print(f"📋 Самолеты, зарегистрированные в '{filter_country}'")
            print("=" * 50)
            if not filtered:
                print("⚠️ Самолеты не найдены.")
            else:
                for p in filtered:
                    print(
                        f"Позывной: {p.callsign:<10} | "
                        f"ICAO24: {p.icao24} | "
                        f"Высота: {p.altitude:.2f} м"
                    )

        print("\n✅ Работа программы завершена успешно!")

    except ValueError as e:
        print(f"\n❌ Ошибка валидации данных: {e}")
    except ConnectionError as e:
        print(f"\n❌ Ошибка подключения к API: {e}")
    except Exception as e:
        print(f"\n❌ Произошла непредвиденная ошибка: {e}")


if __name__ == "__main__":
    user_interaction()
