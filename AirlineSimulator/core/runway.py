# core/runway.py

class Runway:
    def __init__(self, runway_no: str):
        self.runway_no = runway_no
        self.is_busy = False
        self.occupied_until = None

    def occupy(self, until: str = None):
        self.is_busy = True
        self.occupied_until = until

    def release(self):
        self.is_busy = False
        self.occupied_until = None

    def __str__(self):
        return f"Runway {self.runway_no} | Busy: {self.is_busy}"
