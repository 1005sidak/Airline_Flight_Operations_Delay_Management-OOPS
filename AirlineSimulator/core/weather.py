# core/weather.py

class Weather:
    """Base weather class."""

    def delay_minutes(self) -> int:
        return 0


class ClearWeather(Weather):
    def delay_minutes(self) -> int:
        return 0


class FoggyWeather(Weather):
    def delay_minutes(self) -> int:
        return 20


class RainyWeather(Weather):
    def delay_minutes(self) -> int:
        return 10
