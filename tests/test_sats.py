import pytest
import unittest.mock as mock

from src.aeroplane import Aeroplane
from src.storage import JSONStorage
from src.api_adapter import AeroplanesAPI
from src.main import user_interaction


class TestAeroplane:
    """Тесты для класса Aeroplane."""

    def test_aeroplane_creation(self):
        """Проверка создания самолета."""
        plane = Aeroplane("123456", "TEST1", "USA", 250.0, 10000.0)
        assert plane.icao24 == "123456"
        assert plane.callsign == "TEST1"
        assert plane.country == "USA"
        assert plane.velocity == 250.0
        assert plane.altitude == 10000.0

    def test_aeroplane_validation_empty_icao24(self):
        """Проверка валидации пустого ICAO24."""
        with pytest.raises(ValueError, match="ICAO24 должен быть непустой строкой"):
            Aeroplane("", "TEST", "USA", 100.0, 100.0)

    def test_aeroplane_comparison_by_altitude(self):
        """Проверка сравнения самолетов по высоте."""
        p1 = Aeroplane("1", "A", "USA", 100.0, 5000.0)
        p2 = Aeroplane("2", "B", "USA", 200.0, 10000.0)

        assert p1 < p2
        assert p2 > p1
        assert p1 != p2
        assert p1 <= p2
        assert p2 >= p1

    def test_aeroplane_equality(self):
        """Проверка равенства самолетов по ICAO24."""
        p1 = Aeroplane("abc123", "A", "USA", 100.0, 5000.0)
        p2 = Aeroplane("abc123", "B", "USA", 200.0, 10000.0)
        p3 = Aeroplane("xyz789", "A", "USA", 100.0, 5000.0)

        assert p1 == p2
        assert p1 != p3

    def test_aeroplane_comparison_methods(self):
        """Проверка явных методов сравнения по скорости и высоте."""
        p1 = Aeroplane("1", "A", "USA", 100.0, 5000.0)
        p2 = Aeroplane("2", "B", "USA", 200.0, 10000.0)

        # Сравнение по скорости
        assert p2.is_faster_than(p1) is True
        assert p1.is_faster_than(p2) is False

        # Сравнение по высоте
        assert p2.is_higher_than(p1) is True
        assert p1.is_higher_than(p2) is False


class TestJSONStorage:
    """Тесты для класса JSONStorage."""

    def test_add_and_get_aeroplane(self, tmp_path):
        """Проверка добавления и получения самолета."""
        filename = tmp_path / "test.json"
        storage = JSONStorage(str(filename))
        plane = Aeroplane("abc123", "FLY1", "Germany", 300.0, 8000.0)

        storage.add_aeroplane(plane)
        loaded = storage.get_aeroplanes()

        assert len(loaded) == 1
        assert loaded[0].icao24 == "abc123"
        assert loaded[0].altitude == 8000.0

    def test_delete_aeroplane(self, tmp_path):
        """Проверка удаления самолета."""
        filename = tmp_path / "test2.json"
        storage = JSONStorage(str(filename))
        plane = Aeroplane("xyz789", "FLY2", "France", 150.0, 4000.0)

        storage.add_aeroplane(plane)
        storage.delete_aeroplane("xyz789")

        assert len(storage.get_aeroplanes()) == 0

    def test_filter_aeroplanes(self, tmp_path):
        """Проверка фильтрации самолетов."""
        filename = tmp_path / "test3.json"
        storage = JSONStorage(str(filename))
        p1 = Aeroplane("1", "A", "France", 100.0, 5000.0)
        p2 = Aeroplane("2", "B", "Germany", 200.0, 6000.0)

        storage.add_aeroplane(p1)
        storage.add_aeroplane(p2)

        filtered = storage.filter_aeroplanes("France")
        assert len(filtered) == 1
        assert filtered[0].country == "France"

    def test_empty_storage(self, tmp_path):
        """Проверка работы с пустым хранилищем."""
        filename = tmp_path / "test5.json"
        storage = JSONStorage(str(filename))

        assert len(storage.get_aeroplanes()) == 0
        assert len(storage.filter_aeroplanes("USA")) == 0


class TestAPIAdapter:
    """Тесты для класса AeroplanesAPI с использованием моков."""

    def test_get_aeroplanes_success(self, monkeypatch):
        """Проверка успешного получения данных от API."""
        # Мок ответа от Nominatim
        mock_geo_response = mock.Mock()
        mock_geo_response.json.return_value = [{"boundingbox": ["40.0", "42.0", "-5.0", "-3.0"]}]
        mock_geo_response.raise_for_status = mock.Mock()

        # Мок ответа от OpenSky
        mock_sky_response = mock.Mock()
        mock_sky_response.json.return_value = {
            "states": [
                ["123456", "TEST1  ", "Spain", None, None, None, None, None, None, 250.0, None, None, None, 10000.0,
                 None, None, None]]
        }
        mock_sky_response.raise_for_status = mock.Mock()

        def mock_get(url, **kwargs):
            if "nominatim" in url:
                return mock_geo_response
            return mock_sky_response

        monkeypatch.setattr("requests.get", mock_get)

        api = AeroplanesAPI()
        planes = api.get_aeroplanes("Spain")

        assert len(planes) == 1
        assert planes[0].icao24 == "123456"
        assert planes[0].altitude == 10000.0
        assert planes[0].velocity == 250.0

    def test_get_aeroplanes_country_not_found(self, monkeypatch):
        """Проверка обработки ошибки, если страна не найдена."""
        mock_response = mock.Mock()
        mock_response.json.return_value = []
        mock_response.raise_for_status = mock.Mock()
        monkeypatch.setattr("requests.get", lambda url, **kwargs: mock_response)

        api = AeroplanesAPI()
        with pytest.raises(ValueError, match="не найдена"):
            api.get_aeroplanes("NonExistentCountry123")


class TestMainInteraction:
    """Тесты для функции user_interaction."""

    def test_user_interaction_success(self, monkeypatch, capsys):
        """Проверка успешного выполнения пользовательского сценария."""
        # Мокаем API, чтобы он возвращал 1 самолет
        mock_api_instance = mock.Mock()
        mock_plane = Aeroplane("123", "TEST", "Spain", 200.0, 5000.0)
        mock_api_instance.get_aeroplanes.return_value = [mock_plane]
        monkeypatch.setattr("src.main.AeroplanesAPI", lambda: mock_api_instance)

        # Мокаем Storage, чтобы он не создавал реальные файлы во время теста
        mock_storage_instance = mock.Mock()
        monkeypatch.setattr("src.main.JSONStorage", lambda filename="saved_aeroplanes.json": mock_storage_instance)

        # Мокаем ввод пользователя: Страна="Spain", Топ N="1", Фильтр=""
        inputs = iter(["Spain", "1", ""])
        monkeypatch.setattr("builtins.input", lambda prompt="": next(inputs))

        # Запускаем функцию
        user_interaction()

        # Проверяем вывод в консоль
        captured = capsys.readouterr()
        assert "S.A.T.S" in captured.out
        assert "Найдено самолетов: 1" in captured.out
        assert "Данные успешно сохранены" in captured.out
        assert "ТОП 1" in captured.out


def test_user_interaction_invalid_country(monkeypatch, capsys):
    """Проверка обработки ошибки при вводе неверной страны."""
    # Мокаем API, чтобы он бросал исключение
    mock_api_instance = mock.Mock()
    mock_api_instance.get_aeroplanes.side_effect = ValueError("Страна не найдена")
    monkeypatch.setattr("src.main.AeroplanesAPI", lambda: mock_api_instance)

    # Мокаем Storage
    mock_storage_instance = mock.Mock()
    monkeypatch.setattr("src.main.JSONStorage", lambda filename="saved_aeroplanes.json": mock_storage_instance)

    # Мокаем ввод: Страна="NonExistent", Топ N="1", Фильтр=""
    inputs = iter(["NonExistent", "1", ""])
    monkeypatch.setattr("builtins.input", lambda prompt="": next(inputs))

    # Запускаем функцию
    user_interaction()

    # Проверяем вывод в консоль
    captured = capsys.readouterr()
    assert "Ошибка" in captured.out
    assert "Страна не найдена" in captured.out
    assert "Работа программы завершена успешно!" not in captured.out
