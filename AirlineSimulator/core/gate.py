# core/gate.py

class Gate:
    def __init__(self, gate_no: str):
        self.gate_no = gate_no
        self.is_taken = False
        self.occupied_until = None  # optional HH:MM string or None

    def occupy(self, until: str = None):
        self.is_taken = True
        self.occupied_until = until

    def release(self):
        self.is_taken = False
        self.occupied_until = None

    def __str__(self):
        return f"Gate {self.gate_no} | Taken: {self.is_taken}"
