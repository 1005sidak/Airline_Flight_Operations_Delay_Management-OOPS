# core/emergency.py

class EmergencyEvent:
    def delay_minutes(self) -> int:
        return 0


class MedicalEmergency(EmergencyEvent):
    def delay_minutes(self) -> int:
        return 15


class TechnicalEmergency(EmergencyEvent):
    def delay_minutes(self) -> int:
        return 25
