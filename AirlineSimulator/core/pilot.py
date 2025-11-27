# core/pilot.py
from dataclasses import dataclass, field
from typing import List


@dataclass
class Pilot:
    pilot_id: str
    name: str
    experience_years: int
    assigned_flights: List[str] = field(default_factory=list)  # list of flight_no

    def __post_init__(self):
        if self.experience_years < 0:
            raise ValueError("Experience cannot be negative.")

    def assign(self, flight_no: str):
        if flight_no not in self.assigned_flights:
            self.assigned_flights.append(flight_no)

    def unassign(self, flight_no: str):
        if flight_no in self.assigned_flights:
            self.assigned_flights.remove(flight_no)

    def total_assignments(self) -> int:
        return len(self.assigned_flights)

    def __str__(self):
        return f"{self.pilot_id} - {self.name} ({self.experience_years} yrs)"
