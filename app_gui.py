import tkinter as tk
from tkinter import ttk

from er_queue import ERQueue
from patient import SEVERITY_LABELS

# My medical theme palette 
BLUE = "#1d4e89"        # primary (header, main buttons)
BLUE_DARK = "#163a66"   # button hover / pressed
NAVY = "#1d3557"        # headings and text
BG = "#f4f9fb"          # soft clinical off-white background
WHITE = "#ffffff"
RED = "#c62828"         # alerts / error messages / accent stripe
FONT = ("Segoe UI", 10)

# Triage colours (ESI-style): soft tints so text stays readable.
SEVERITY_COLORS = {
    1: "#f9d0cc",  # red      - Critical
    2: "#fde2c4",  # orange   - Emergent
    3: "#fdf2c0",  # yellow   - Urgent
    4: "#d4efdf",  # green    - Less Urgent
    5: "#d6e6f5",  # blue     - Non-Urgent
}

DEMO_PATIENTS = [
    ("Ada", 3, "Broken arm"),
    ("Markus", 1, "Cardiac arrest"),
    ("Filly", 3, "High fever"),
    ("Edus", 2, "Chest pain"),
    ("Gabe", 5, "Sore throat"),
    ("Julius", 4, "Sore back"),
]

class ERApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ER Triage System")
        self.root.geometry("840x680")
        self.root.configure(bg=BG)
        self.queue = ERQueue()   # the same core class the CLI uses

        self.setup_style()
        self.build_header()
        self.build_form()
        self.build_buttons()
        self.build_status_bar()   # packed before the tables so it is never squeezed out
        self.build_waiting_table()
        self.build_treated_table()
        self.refresh()

    # theme 
    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")   # 'clam' lets us recolour buttons and tables
        style.configure(".", background=BG, foreground=NAVY, font=FONT)
        style.configure("TLabelframe", background=BG, bordercolor=BLUE)
        style.configure("TLabelframe.Label", background=BG, foreground=BLUE,
                        font=(FONT[0], 11, "bold"))
        style.configure("TButton", background=BLUE, foreground=WHITE,
                        borderwidth=0, padding=(12, 6))
        style.map("TButton", background=[("active", BLUE_DARK), ("pressed", BLUE_DARK)])
        style.configure("Treeview", background=WHITE, fieldbackground=WHITE, rowheight=24)
        style.configure("Treeview.Heading", background=NAVY, foreground=WHITE,
                        font=(FONT[0], 10, "bold"), relief="flat")
        style.map("Treeview.Heading", background=[("active", BLUE)])
        style.configure("Next.TLabel", foreground=BLUE, font=(FONT[0], 11, "bold"))
        style.configure("Status.TLabel", background=WHITE, padding=6)

    def build_header(self):
        header = tk.Frame(self.root, bg=BLUE, height=56)
        header.pack(fill="x")
        tk.Frame(self.root, bg=RED, height=4).pack(fill="x")   # red emergency accent stripe
        tk.Label(header, text="\u271a  ER Triage System", bg=BLUE, fg=WHITE,
                 font=(FONT[0], 16, "bold")).pack(side="left", padx=15, pady=10)
        tk.Label(header, text="Priority by severity, then arrival", bg=BLUE,
                 fg="#d6e4f5", font=FONT).pack(side="right", padx=15)

    # layout 
    def build_form(self):
        form = ttk.LabelFrame(self.root, text="New patient", padding=10)
        form.pack(fill="x", padx=10, pady=(10, 5))

        ttk.Label(form, text="Name").grid(row=0, column=0, sticky="w")
        self.name_entry = ttk.Entry(form, width=20)
        self.name_entry.grid(row=1, column=0, padx=(0, 10))

        ttk.Label(form, text="Severity").grid(row=0, column=1, sticky="w")
        self.severity_choices = [f"{n} - {label}" for n, label in SEVERITY_LABELS.items()]
        self.severity_box = ttk.Combobox(form, values=self.severity_choices,
                                         state="readonly", width=16)
        self.severity_box.grid(row=1, column=1, padx=(0, 10))

        ttk.Label(form, text="Chief complaint").grid(row=0, column=2, sticky="w")
        self.complaint_entry = ttk.Entry(form, width=30)
        self.complaint_entry.grid(row=1, column=2, padx=(0, 10))

        ttk.Button(form, text="Add patient", command=self.add_patient).grid(row=1, column=3)

    def build_buttons(self):
        bar = ttk.Frame(self.root, padding=(10, 0))
        bar.pack(fill="x")
        ttk.Button(bar, text="Treat next patient", command=self.treat_next).pack(side="left")
        ttk.Button(bar, text="Load demo patients", command=self.load_demo).pack(side="left", padx=5)
        self.next_label = ttk.Label(bar, style="Next.TLabel")
        self.next_label.pack(side="left", padx=15)

    def build_waiting_table(self):
        frame = ttk.LabelFrame(self.root, text="Waiting list (treatment order)", padding=5)
        frame.pack(fill="both", expand=True, padx=10, pady=5)
        self.waiting_table = self.make_table(frame, height=7)
        for level, color in SEVERITY_COLORS.items():
            self.waiting_table.tag_configure(f"sev{level}", background=color)

    def build_treated_table(self):
        frame = ttk.LabelFrame(self.root, text="Treated history", padding=5)
        frame.pack(fill="both", expand=True, padx=10, pady=5)
        self.treated_table = self.make_table(frame, height=4)

    def build_status_bar(self):
        self.status = ttk.Label(self.root, style="Status.TLabel", anchor="w")
        self.status.pack(fill="x", side="bottom")

    def make_table(self, parent, height):
        columns = ("pos", "id", "name", "severity", "arrival", "complaint")
        headings = ("#", "ID", "Name", "Severity", "Arrival", "Complaint")
        widths = (40, 50, 140, 140, 70, 260)
        table = ttk.Treeview(parent, columns=columns, show="headings", height=height)
        for col, text, width in zip(columns, headings, widths):
            table.heading(col, text=text)
            table.column(col, width=width, anchor="w")
        table.pack(fill="both", expand=True)
        return table

    # actions 
    def add_patient(self):
        choice = self.severity_box.get()
        if not choice:
            self.set_status("Please choose a severity.", error=True)
            return
        severity = int(choice.split(" ")[0])   # "3 - Urgent" -> 3
        try:
            patient = self.queue.add_patient(self.name_entry.get(), severity,
                                             self.complaint_entry.get())
        except ValueError as error:          # same validation as the CLI
            self.set_status(str(error), error=True)
            return
        self.name_entry.delete(0, tk.END)
        self.complaint_entry.delete(0, tk.END)
        self.severity_box.set("")
        self.set_status(f"Added {patient.name} (severity {patient.severity}).")
        self.refresh()

    def treat_next(self):
        patient = self.queue.treat_next()
        if patient is None:
            self.set_status("No patients waiting.", error=True)
        else:
            self.set_status(f"Now treating {patient.name} "
                            f"(severity {patient.severity}, arrival {patient.arrival_order}).")
        self.refresh()

    def load_demo(self):
        for name, severity, complaint in DEMO_PATIENTS:
            self.queue.add_patient(name, severity, complaint)
        self.set_status(f"Loaded {len(DEMO_PATIENTS)} demo patients.")
        self.refresh()

    # display 
    def refresh(self):
        # this redraws both tables and the 'next up' label from the queue 
        self.fill_table(self.waiting_table, self.queue.waiting_list(), color=True)
        self.fill_table(self.treated_table, self.queue.treated, color=False)
        nxt = self.queue.peek()
        self.next_label.config(text=f"Next up: {nxt.name}" if nxt else "Queue is empty")

    def fill_table(self, table, patients, color):
        table.delete(*table.get_children())
        for pos, p in enumerate(patients, start=1):
            tags = (f"sev{p.severity}",) if color else ()
            table.insert("", tk.END, tags=tags, values=(
                pos, p.patient_id, p.name,
                f"{p.severity} - {SEVERITY_LABELS[p.severity]}",
                p.arrival_order, p.complaint))

    def set_status(self, message, error=False):
        self.status.config(text=message, foreground=RED if error else NAVY)


if __name__ == "__main__":
    root = tk.Tk()
    ERApp(root)
    root.mainloop()