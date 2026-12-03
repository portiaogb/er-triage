from er_queue import ERQueue
from patient import SEVERITY_LABELS

MENU = """
========== ER Triage System ==========
1. Add patient
2. Treat next patient
3. Peek at next patient
4. View waiting list
5. Find patient by ID
6. View treated history
7. Load demo patients
0. Exit
======================================"""

def ask_int(prompt):
    # it keeps asking until the user types a whole number
    while True:
        text = input(prompt).strip()
        try:
            return int(text)
        except ValueError:
            print("Please enter a whole number.")

def add_patient(queue):
    name = input("Patient name: ")
    print("Severity levels:")
    for level, label in SEVERITY_LABELS.items():
        print(f"{level} = {label}")
    severity = ask_int("Severity (1-5): ")
    complaint = input("Chief complaint: ")
    try:
        patient = queue.add_patient(name, severity, complaint)
        print(f"Added: {patient}")
    except ValueError as error:
        print(f"Error: {error}")


def treat_next(queue):
    patient = queue.treat_next()
    if patient is None:
        print("There are no patients waiting.")
    else:
        print(f"Now treating: {patient}")

def peek(queue):
    patient = queue.peek()
    if patient is None:
        print("There are no patients waiting.")
    else:
        print(f"Next up: {patient}")

def show_waiting(queue):
    patients = queue.waiting_list()
    if not patients:
        print("There are no patients waiting.")
        return
    print(f"{len(patients)} patient(s) waiting, in treatment order:")
    for position, patient in enumerate(patients, start=1):
        print(f"{position}.{patient}")

def find_patient(queue):
    patient_id = ask_int("Patient ID: ")
    patient = queue.find(patient_id)
    if patient is None:
        print("There's no waiting patient with that ID.")
    else:
        print(f"Found: {patient}")

def show_treated(queue):
    if not queue.treated:
        print(" There are no patients treated yet.")
        return
    for position, patient in enumerate(queue.treated, start=1):
        print(f"{position}.{patient}")

def load_demo(queue):
    demo = [
        ("Ada", 3, "Broken arm"),
        ("Markus", 1, "Cardiac arrest"),
        ("Filly", 3, "High fever"),
        ("Edus", 2, "Chest pain"),
        ("Gabe", 5, "Sore throat"),
        ("Julius", 4, "Sore back"),
    ]
    for name, severity, complaint in demo:
        queue.add_patient(name, severity, complaint)
    print(f"  Loaded {len(demo)} demo patients.")


def main():
    queue = ERQueue()
    actions = {
        1: add_patient,
        2: treat_next,
        3: peek,
        4: show_waiting,
        5: find_patient,
        6: show_treated,
        7: load_demo,
    }
    while True:
        print(MENU)
        choice = ask_int("Choose an option: ")
        if choice == 0:
            print("Goodbye.")
            break
        action = actions.get(choice)
        if action is None:
            print("Invalid option, Choose from 0-7.")
        else:
            action(queue)


if __name__ == "__main__":
    main()