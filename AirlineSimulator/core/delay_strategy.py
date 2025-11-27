# core/delay_strategy.py

from abc import ABC, abstractmethod
from typing import Dict
from core.flight import Flight
from core.weather import Weather
from core.emergency import EmergencyEvent


class DelayStrategy(ABC):
    @abstractmethod
    def calculate_delay(self, flight: Flight) -> int:
        pass

    def __str__(self):
        return self.__class__.__name__


class WeatherDelayStrategy(DelayStrategy):
    def __init__(self, weather: Weather):
        self.weather = weather

    def calculate_delay(self, flight: Flight) -> int:
        return int(self.weather.delay_minutes())


class EmergencyDelayStrategy(DelayStrategy):
    def __init__(self, event: EmergencyEvent):
        self.event = event

    def calculate_delay(self, flight: Flight) -> int:
        return int(self.event.delay_minutes())


class LoadDelayStrategy(DelayStrategy):
    def calculate_delay(self, flight: Flight) -> int:
        # passenger-based delay
        if flight.passengers > 180:
            return 15
        if flight.passengers > 150:
            return 10
        if flight.passengers > 100:
            return 5
        return 0


class BaggageDelayStrategy(DelayStrategy):
    def calculate_delay(self, flight: Flight) -> int:
        # 1 minute per 40 kg baggage (example)
        if flight.baggage_weight_kg:
            return int(flight.baggage_weight_kg / 40)
        return 0


class CompositeDelayStrategy(DelayStrategy):
    def __init__(self, strategies):
        self.strategies = strategies or []

    def calculate_delay(self, flight: Flight) -> int:
        return sum(int(s.calculate_delay(flight)) for s in self.strategies)
