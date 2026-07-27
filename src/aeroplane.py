

class Aeroplane:
    """Класс для представления информации о самолете."""

    def __init__(
            self,
            icao24: str,
            callsign: str,
            country: str,
            velocity: float,
            altitude: float
    ) -> None:
        # Валидация данных
        if not isinstance(icao24, str) or not icao24.strip():
            raise ValueError("ICAO24 должен быть непустой строкой")

        self._icao24: str = icao24.strip()
        self._callsign: str = callsign.strip() if isinstance(callsign, str) else "Unknown"
        self._country: str = country.strip() if isinstance(country, str) else "Unknown"
        self._velocity: float = float(velocity) if velocity is not None else 0.0
        self._altitude: float = float(altitude) if altitude is not None else 0.0

    @property
    def icao24(self) -> str:
        return self._icao24

    @property
    def callsign(self) -> str:
        return self._callsign

    @property
    def country(self) -> str:
        return self._country

    @property
    def velocity(self) -> float:
        return self._velocity

    @property
    def altitude(self) -> float:
        return self._altitude

    # Методы сравнения по высоте полета (для сортировки)
    def __lt__(self, other: "Aeroplane") -> bool:
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self.altitude < other.altitude

    def __gt__(self, other: "Aeroplane") -> bool:
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self.altitude > other.altitude

    def __eq__(self, other: object) -> bool:
        """
            Сравнивает самолеты по ICAO24 (уникальному идентификатору борта).
            Два самолета считаются одним, если у них одинаковый ICAO24.
        """
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self.icao24 == other.icao24

    def __le__(self, other: "Aeroplane") -> bool:
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self.altitude <= other.altitude

    def __ge__(self, other: "Aeroplane") -> bool:
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self.altitude >= other.altitude

    def __ne__(self, other: object) -> bool:
        """
            Проверяет неравенство самолетов по ICAO24.
        """
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self.icao24 != other.icao24

    def is_faster_than(self, other: "Aeroplane") -> bool:
        """Проверяет, летит ли этот самолет быстрее другого."""
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self.velocity > other.velocity

    def is_higher_than(self, other: "Aeroplane") -> bool:
        """Проверяет, летит ли этот самолет выше другого."""
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self.altitude > other.altitude

    def __repr__(self) -> str:
        return (
            f"Aeroplane(icao24='{self.icao24}', "
            f"callsign='{self.callsign}', "
            f"country='{self.country}', "
            f"velocity={self.velocity}м/с, "
            f"altitude={self.altitude}м)"
        )
