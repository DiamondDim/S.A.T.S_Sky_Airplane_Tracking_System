import pytest
import os
import json
from src.aeroplane import Aeroplane
from src.storage import JSONStorage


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
        with pytest.raises(ValueError):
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

    def test_filter_aeroplanes_case_insensitive(self, tmp_path):
        """Проверка регистронезависимой фильтрации."""
        filename = tmp_path / "test4.json"
        storage = JSONStorage(str(filename))
        p1 = Aeroplane("1", "A", "United States", 100.0, 5000.0)

        storage.add_aeroplane(p1)

        filtered = storage.filter_aeroplanes("united states")
        assert len(filtered) == 1

    def test_empty_storage(self, tmp_path):
        """Проверка работы с пустым хранилищем."""
        filename = tmp_path / "test5.json"
        storage = JSONStorage(str(filename))

        assert len(storage.get_aeroplanes()) == 0
        assert len(storage.filter_aeroplanes("USA")) == 0
