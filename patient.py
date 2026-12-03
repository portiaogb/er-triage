from dataclasses import dataclass

# Emergency Services triage levels: 1 is the MOST urgent, 5 is the least.
SEVERITY_LABELS = {
    1: "Critical",
    2: "Emergent",
    3: "Urgent",
    4: "Less Urgent",
    5: "Non-Urgent",
}

@dataclass
class Patient:
    patient_id: int
    name: str
    severity: int
    complaint: str
    arrival_order: int

    def __str__(self):
        label = SEVERITY_LABELS[self.severity]
        return (f"#{self.patient_id:<3} {self.name:<15} "
                f"Severity {self.severity} ({label:<11}) "
                f"Arrival {self.arrival_order:<3} {self.complaint}")