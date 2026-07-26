import json
import os
import tempfile
import shutil
from abc import ABC, abstractmethod
from typing import List
from src.aeroplane import Aeroplane


class BaseStorage(ABC):
    """Абстрактный класс для работы с хранилищем данных."""

    @abstractmethod
    def add_aeroplane(self, aeroplane: Aeroplane) -> None:
        """Добавить самолет в хранилище."""
        pass

    @abstractmethod
    def get_aeroplanes(self) -> List[Aeroplane]:
        """Получить все самолеты из хранилища."""
        pass

    @abstractmethod
    def delete_aeroplane(self, icao24: str) -> None:
        """Удалить самолет по ICAO24."""
        pass

    @abstractmethod
    def filter_aeroplanes(self, country: str) -> List[Aeroplane]:
        """Отфильтровать самолеты по стране регистрации."""
        pass


class JSONStorage(BaseStorage):
    """Реализация хранилища в JSON-файле."""

    def __init__(self, filename: str = "aeroplanes_data.json") -> None:
        self.filename: str = filename

    def add_aeroplane(self, aeroplane: Aeroplane) -> None:
        """Добавить самолет, если его еще нет в хранилище."""
        planes = self.get_aeroplanes()
        if not any(p.icao24 == aeroplane.icao24 for p in planes):
            planes.append(aeroplane)
            self._save(planes)

    def get_aeroplanes(self) -> List[Aeroplane]:
        """Загрузить все самолеты из JSON-файла."""
        if not os.path.exists(self.filename):
            return []
        try:
            with open(self.filename, "r", encoding="utf-8") as f:
                data = json.load(f)
            return [
                Aeroplane(
                    p["icao24"],
                    p["callsign"],
                    p["country"],
                    p["velocity"],
                    p["altitude"]
                )
                for p in data
            ]
        except (json.JSONDecodeError, KeyError, TypeError) as e:
            print(f"Ошибка чтения файла: {e}")
            return []

    def delete_aeroplane(self, icao24: str) -> None:
        """Удалить самолет по ICAO24."""
        planes = self.get_aeroplanes()
        planes = [p for p in planes if p.icao24 != icao24]
        self._save(planes)

    def filter_aeroplanes(self, country: str) -> List[Aeroplane]:
        """Отфильтровать самолеты по стране регистрации."""
        planes = self.get_aeroplanes()
        return [
            p for p in planes
            if country.lower() in p.country.lower()
        ]

    def _save(self, planes: List[Aeroplane]) -> None:
        """Сохранить список самолетов в JSON-файл (атомарная запись)."""
        data = [
            {
                "icao24": p.icao24,
                "callsign": p.callsign,
                "country": p.country,
                "velocity": p.velocity,
                "altitude": p.altitude
            }
            for p in planes
        ]

        # Создаем временный файл в той же директории
        fd, tmp_path = tempfile.mkstemp(
            suffix=".tmp",
            dir=os.path.dirname(os.path.abspath(self.filename))
        )

        try:
            with os.fdopen(fd, "w", encoding="utf-8") as tmp_file:
                json.dump(data, tmp_file, indent=4, ensure_ascii=False)

            # Атомарно заменяем старый файл новым
            shutil.move(tmp_path, self.filename)
        except Exception:
            # Если что-то пошло не так, удаляем временный файл
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
            raise
