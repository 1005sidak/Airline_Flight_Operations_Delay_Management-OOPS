# core/flight.py
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Optional, Dict


def _parse_time(time_str: str) -> datetime:
    try:
        return datetime.strptime(time_str, "%H:%M")
    except Exception:
        raise ValueError(f"Invalid time format '{time_str}'. Use HH:MM (24-hr).")


@dataclass
class Flight:
    flight_no: str
    origin: str
    destination: str
    departure_time: str  # "HH:MM"
    passengers: int
    duration_min: int = 90   # NEW: per-flight duration in minutes (default 90)

    pilot_id: Optional[str] = None
    gate_no: Optional[str] = None
    runway_no: Optional[str] = None

    base_delay: int = 0       # schedule/turnaround delay (minutes)
    extra_delay: int = 0      # total strategy delays (minutes)

    baggage_weight_kg: int = 0
    status: str = "Scheduled"

    last_delay_breakdown: Dict[str, int] = field(default_factory=dict)

    def __post_init__(self):
        if self.passengers < 0:
            raise ValueError("Passengers cannot be negative.")
        _ = _parse_time(self.departure_time)

    @property
    def total_delay(self) -> int:
        return self.base_delay + self.extra_delay

    def final_departure_time(self) -> str:
        """Departure time after adding total delay."""
        base = _parse_time(self.departure_time)
        final_dt = base + timedelta(minutes=self.total_delay)
        return final_dt.strftime("%H:%M")

    def arrival_time(self) -> str:
        """
        Arrival time = final_departure_time + duration_min.
        This is the time the pilot is considered free (plus optional buffer in manager).
        """
        final_dep = _parse_time(self.final_departure_time())
        arr_dt = final_dep + timedelta(minutes=self.duration_min)
        return arr_dt.strftime("%H:%M")

    def is_departed(self, current_time: Optional[str] = None) -> bool:
        if current_time is None:
            return True
        try:
            now = _parse_time(current_time)
            final = _parse_time(self.final_departure_time())
            return now >= final
        except Exception:
            return True

    def overlaps_with(self, other: "Flight", buffer_minutes: int = 0) -> bool:
        """
        Check overlap between this flight's busy window and other's busy window.
        Busy window: departure_time (after delays considered as final_dep) -> arrival_time
        buffer_minutes is added to the end of each busy window (turnaround).
        """
        def to_min(t: str) -> int:
            h, m = map(int, t.split(":"))
            return h * 60 + m

        a_start = to_min(self.final_departure_time())
        a_end = to_min(self.arrival_time()) + buffer_minutes

        b_start = to_min(other.final_departure_time())
        b_end = to_min(other.arrival_time()) + buffer_minutes

        # overlap if windows intersect
        return not (a_end <= b_start or b_end <= a_start)

    def __str__(self) -> str:
        return (
            f"{self.flight_no} | {self.origin}->{self.destination} | "
            f"Dep: {self.departure_time} | Dur: {self.duration_min}m | Delay: {self.total_delay}m"
        )
