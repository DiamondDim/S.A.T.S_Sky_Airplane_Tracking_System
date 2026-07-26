import requests
from abc import ABC, abstractmethod
from typing import List
from src.aeroplane import Aeroplane


class BaseAPI(ABC):
    """Абстрактный базовый класс для работы с API."""

    @abstractmethod
    def get_aeroplanes(self, country: str) -> List[Aeroplane]:
        """Получить список самолетов для указанной страны."""
        pass


class AeroplanesAPI(BaseAPI):
    """Класс для получения данных о самолетах через Nominatim и OpenSky."""

    def __init__(self) -> None:
        self.nominatim_url: str = "https://nominatim.openstreetmap.org/search"
        self.opensky_url: str = "https://opensky-network.org/api/states/all"

    def get_aeroplanes(self, country: str) -> List[Aeroplane]:
        """
        Получить список самолетов в воздушном пространстве страны.

        Args:
            country: Название страны

        Returns:
            Список объектов Aeroplane

        Raises:
            ValueError: Если страна не найдена
            ConnectionError: Если произошла ошибка сети
        """
        try:
            headers: dict = {"User-Agent": "SATS/1.0"}

            # 1. Получаем координаты страны через Nominatim
            params_nominatim: dict = {
                "q": country,
                "format": "json",
                "limit": 1
            }
            response_geo = requests.get(
                self.nominatim_url,
                params=params_nominatim,
                headers=headers,
                timeout=10
            )
            response_geo.raise_for_status()
            geo_data = response_geo.json()

            if not geo_data:
                raise ValueError(f"Страна '{country}' не найдена в Nominatim.")

            bbox = geo_data[0].get("boundingbox")
            if not bbox or len(bbox) != 4:
                raise ValueError(f"Не удалось получить координаты для страны '{country}'.")

            # 2. Получаем самолеты в bounding box через OpenSky
            params_opensky: dict = {
                "lamin": bbox[0],
                "lamax": bbox[1],
                "lomin": bbox[2],
                "lomax": bbox[3]
            }
            response_planes = requests.get(
                self.opensky_url,
                params=params_opensky,
                timeout=10
            )
            response_planes.raise_for_status()
            data = response_planes.json()

            aeroplanes: List[Aeroplane] = []
            if data.get("states"):
                for state in data["states"]:
                    try:
                        # Индексы из документации OpenSky Network:
                        # 0=icao24, 1=callsign, 2=country, 9=velocity, 13=geo_altitude
                        plane = Aeroplane(
                            icao24=str(state[0]) if state[0] else "000000",
                            callsign=str(state[1]).strip() if state[1] else "Unknown",
                            country=str(state[2]).strip() if state[2] else "Unknown",
                            velocity=float(state[9]) if state[9] is not None else 0.0,
                            altitude=float(state[13]) if state[13] is not None else 0.0
                        )
                        aeroplanes.append(plane)
                    except (ValueError, IndexError, TypeError):
                        # Пропускаем некорректные записи
                        continue

            return aeroplanes

        except requests.exceptions.RequestException as e:
            raise ConnectionError(f"Ошибка сети при запросе к API: {e}")
        except ValueError:
            raise  # Пробрасываем ValueError дальше без изменений
        except Exception as e:
            raise RuntimeError(f"Непредвиденная ошибка: {e}")
