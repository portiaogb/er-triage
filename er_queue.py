import heapq
from patient import Patient, SEVERITY_LABELS

class ERQueue:
    #ESI scale in real hospitals, aligns with python's min-heap
    def __init__(self):
        self._heap = []          # min-heap of (severity, arrival_order, patient_id)
        self._waiting = {}       # patient_id = Patient, for O(1) lookup
        self.treated = []        # history of treated patients, in treatment order
        self._next_id = 1
        self._next_arrival = 1

    def add_patient(self, name, severity, complaint=""):
        name = name.strip()
        if not name:
            raise ValueError("Name cannot be empty.")
        if severity not in SEVERITY_LABELS:
            raise ValueError("Severity must be a whole number from 1 to 5.")

        patient = Patient(self._next_id, name, severity,
                          complaint.strip(), self._next_arrival)
        heapq.heappush(self._heap,
                       (patient.severity, patient.arrival_order, patient.patient_id))
        self._waiting[patient.patient_id] = patient

        self._next_id += 1
        self._next_arrival += 1
        return patient

    def treat_next(self):
        #to remove and return the highest-priority patient, O(log n)
        #it returns None if noone is waiting
        if not self._heap:
            return None
        _, _, patient_id = heapq.heappop(self._heap)
        patient = self._waiting.pop(patient_id)
        self.treated.append(patient)
        return patient
    
    def peek(self):
        #to see who is next without removing them, O(1)
        if not self._heap:
            return None
        return self._waiting[self._heap[0][2]]

    def find(self, patient_id):
        #to look up a waiting patient by ID, O(1) average (dictionary).
        return self._waiting.get(patient_id)

    def waiting_list(self):
        # to see all waiting patients in treatment order. O(n log n) because it sorts
        #a copy; the heap itself is left untouched
        return [self._waiting[pid] for _, _, pid in sorted(self._heap)]

    def __len__(self):
        return len(self._heap)