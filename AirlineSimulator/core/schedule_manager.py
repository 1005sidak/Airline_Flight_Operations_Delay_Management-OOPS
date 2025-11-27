# core/schedule_manager.py

from typing import Dict, List, Optional
from datetime import datetime
from core.flight import Flight
from core.pilot import Pilot
from core.runway import Runway
from core.gate import Gate
from core.delay_strategy import DelayStrategy
from core.file_handler import FileHandler


# Convert "HH:MM" → minutes
def _to_min(t: str) -> int:
    h, m = map(int, t.split(":"))
    return h * 60 + m


class ScheduleManager:
    def __init__(self):
        self.flights: Dict[str, Flight] = {}
        self.pilots: Dict[str, Pilot] = {}
        self.runways: List[Runway] = []
        self.gates: List[Gate] = []

        # Turnaround buffer for pilots after arrival
        self.pilot_turnaround_buffer = 30  # minutes

    # ---------------------------------------------------------
    # LOAD DATA
    # ---------------------------------------------------------
    def load_from_files(self):
        flight_rows = FileHandler.load_csv("flights.csv")
        pilot_rows = FileHandler.load_csv("pilots.csv")

        # Load flights
        for r in flight_rows:
            duration = int(r.get("duration_min", 90))
            f = Flight(
                flight_no=r["flight_no"],
                origin=r["origin"],
                destination=r["destination"],
                departure_time=r["departure_time"],
                passengers=int(r["passengers"]),
                duration_min=duration,
            )

            if "baggage_weight_kg" in r and r["baggage_weight_kg"]:
                try:
                    f.baggage_weight_kg = int(r["baggage_weight_kg"])
                except:
                    pass

            self.flights[f.flight_no] = f

        # Load pilots
        for r in pilot_rows:
            p = Pilot(
                pilot_id=r["pilot_id"],
                name=r["name"],
                experience_years=int(r.get("experience", 0)),
            )
            self.pilots[p.pilot_id] = p

        # Infrastructure
        self.runways = [Runway("RW-1"), Runway("RW-2")]
        self.gates = [Gate("G1"), Gate("G2"), Gate("G3")]

    # ---------------------------------------------------------
    # PILOT ASSIGNMENT (UPDATED WITH AVAILABILITY CHECK)
    # ---------------------------------------------------------
    def assign_pilot(self, flight_no: str, pilot_id: str):
        flight = self.flights.get(flight_no)
        pilot = self.pilots.get(pilot_id)

        if not flight:
            raise ValueError(f"Flight {flight_no} not found")
        if not pilot:
            raise ValueError(f"Pilot {pilot_id} not found")

        # Busy window for NEW flight
        new_start = _to_min(flight.final_departure_time())
        new_end = _to_min(flight.arrival_time()) + self.pilot_turnaround_buffer

        # Check all other flights assigned to this pilot
        for other in self.flights.values():
            if other.pilot_id != pilot_id:
                continue

            other_start = _to_min(other.final_departure_time())
            other_end = _to_min(other.arrival_time()) + self.pilot_turnaround_buffer

            # If intervals overlap → conflict
            if not (new_end <= other_start or new_start >= other_end):
                raise ValueError(
                    f"❌ Pilot {pilot_id} is BUSY\n"
                    f"- Existing: {other.flight_no} "
                    f"({other.final_departure_time()} → {other.arrival_time()})\n"
                    f"- Conflicts with: {flight.flight_no} "
                    f"({flight.final_departure_time()} → {flight.arrival_time()})"
                )

        # Otherwise safe → assign pilot
        flight.pilot_id = pilot_id
        pilot.assign(flight_no)
        FileHandler.log_operation(f"Assigned Pilot {pilot_id} to Flight {flight_no}")

    # ---------------------------------------------------------
    # GATE ASSIGNMENT
    # ---------------------------------------------------------
    def assign_gate(self, flight_no: str) -> Optional[str]:
        flight = self.flights.get(flight_no)
        if not flight:
            raise ValueError(f"Flight {flight_no} not found")

        for gate in self.gates:
            if not gate.is_taken:
                gate.occupy()
                flight.gate_no = gate.gate_no
                FileHandler.log_operation(
                    f"Assigned Gate {gate.gate_no} to Flight {flight_no}"
                )
                return gate.gate_no

        return None

    # ---------------------------------------------------------
    # RUNWAY ASSIGNMENT
    # ---------------------------------------------------------
    def assign_runway(self, flight_no: str) -> Optional[str]:
        flight = self.flights.get(flight_no)
        if not flight:
            raise ValueError(f"Flight {flight_no} not found")

        for rw in self.runways:
            if not rw.is_busy:
                rw.occupy()
                flight.runway_no = rw.runway_no
                FileHandler.log_operation(
                    f"Assigned Runway {rw.runway_no} to Flight {flight_no}"
                )
                return rw.runway_no

        return None

    # ---------------------------------------------------------
    # APPLY STRATEGY DELAYS
    # ---------------------------------------------------------
    def apply_delay_strategy(self, flight_no: str, strategy: DelayStrategy) -> int:
        flight = self.flights.get(flight_no)

        if not flight:
            raise ValueError(f"Flight {flight_no} not found")

        delay = strategy.calculate_delay(flight)
        flight.extra_delay += delay

        # store breakdown for UI chart
        if hasattr(strategy, "name"):
            flight.last_delay_breakdown[strategy.name] = delay

        FileHandler.log_operation(
            f"Applied {strategy} to {flight_no}, delay {delay} min"
        )
        return delay

    # ---------------------------------------------------------
    # FLIGHT SUMMARY (UI uses this)
    # ---------------------------------------------------------
    def get_flight_summary(self, flight_no: str):
        f = self.flights[flight_no]
        return {
            "Flight": f.flight_no,
            "Route": f"{f.origin} → {f.destination}",
            "Departure": f.departure_time,
            "Final Departure": f.final_departure_time(),
            "Arrival": f.arrival_time(),
            "Passengers": f.passengers,
            "Pilot": f.pilot_id or "Not Assigned",
            "Gate": f.gate_no or "Not Assigned",
            "Runway": f.runway_no or "Not Assigned",
            "Total Delay (min)": f.total_delay,
            "Delay Breakdown": f.last_delay_breakdown,
        }

    # ---------------------------------------------------------
    # EXPORT SCHEDULE (CSV)
    # ---------------------------------------------------------
    def export_schedule(self, path: str):
        rows = []
        for f in self.flights.values():
            rows.append({
                "flight_no": f.flight_no,
                "origin": f.origin,
                "destination": f.destination,
                "departure": f.departure_time,
                "final_departure": f.final_departure_time(),
                "arrival": f.arrival_time(),
                "pilot": f.pilot_id or "-",
                "gate": f.gate_no or "-",
                "runway": f.runway_no or "-",
                "total_delay": f.total_delay,
            })
        FileHandler.write_csv(path, rows)

    # ---------------------------------------------------------
    # UTILITY — RETURN DATA FOR DATAFRAME
    # ---------------------------------------------------------
    def get_schedule_dataframe_rows(self):
        rows = []
        for f in self.flights.values():
            rows.append({
                "Flight": f.flight_no,
                "Origin": f.origin,
                "Destination": f.destination,
                "Departure": f.departure_time,
                "Final Departure": f.final_departure_time(),
                "Arrival": f.arrival_time(),
                "Passengers": f.passengers,
                "Pilot": f.pilot_id or "-",
                "Gate": f.gate_no or "-",
                "Runway": f.runway_no or "-",
                "Delay (min)": f.total_delay,
            })
        return rows
