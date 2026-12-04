
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import re
from datetime import date

# ==========================================
# DATABASE CONNECTION AND TABLE CREATION
# ==========================================

DB_NAME = "police_fir.db"


def connect_db():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_tables():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS officers (
            officer_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            badge_no TEXT UNIQUE NOT NULL,
            rank TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS fir_records (
            fir_no TEXT PRIMARY KEY,
            filing_date TEXT NOT NULL,
            complainant_name TEXT NOT NULL,
            complainant_phone TEXT NOT NULL,
            accused_name TEXT NOT NULL,
            incident_location TEXT NOT NULL,
            offense_type TEXT NOT NULL,
            details TEXT NOT NULL,
            io_id INTEGER,
            case_status TEXT NOT NULL,
            police_beat TEXT,
            FOREIGN KEY (io_id) REFERENCES officers(officer_id)
        )
    """)

    conn.commit()
    conn.close()


# ==========================================
# MAIN APPLICATION
# ==========================================

class PoliceFIRManager:

    def __init__(self, root):
        self.root = root
        self.root.title("Police Station Daily Diary & FIR Log Manager")
        self.root.geometry("1250x780")
        self.root.minsize(1000, 650)

        self.selected_fir = None
        self.selected_officer = None

        create_tables()

        self.create_header()
        self.create_dashboard()
        self.create_tabs()

        self.refresh_all()

    # ======================================
    # HEADER
    # ======================================

    def create_header(self):
        header = tk.Frame(self.root, bg="#172554", height=75)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="POLICE STATION MANAGEMENT SYSTEM",
            font=("Arial", 19, "bold"),
            bg="#172554",
            fg="white"
        ).pack(pady=18)

    # ======================================
    # DASHBOARD
    # ======================================

    def create_dashboard(self):
        self.dashboard = tk.Frame(self.root, bg="#e8eef7")
        self.dashboard.pack(fill="x", padx=10, pady=8)

        self.total_label = self.create_card(
            self.dashboard, "TOTAL FIRs", "0", "#2563eb"
        )

        self.pending_label = self.create_card(
            self.dashboard, "PENDING CASES", "0", "#d97706"
        )

        self.closed_label = self.create_card(
            self.dashboard, "CLOSED CASES", "0", "#15803d"
        )

        self.officer_label = self.create_card(
            self.dashboard, "TOTAL OFFICERS", "0", "#7c3aed"
        )

    def create_card(self, parent, title, value, color):
        card = tk.Frame(parent, bg=color, padx=15, pady=10)
        card.pack(side="left", fill="both", expand=True, padx=5)

        tk.Label(
            card,
            text=title,
            font=("Arial", 10, "bold"),
            bg=color,
            fg="white"
        ).pack()

        label = tk.Label(
            card,
            text=value,
            font=("Arial", 20, "bold"),
            bg=color,
            fg="white"
        )
        label.pack()

        return label

    def update_dashboard(self):
        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM fir_records")
        total = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM fir_records WHERE case_status='Pending'"
        )
        pending = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM fir_records WHERE case_status='Closed'"
        )
        closed = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM officers")
        officers = cursor.fetchone()[0]

        conn.close()

        self.total_label.config(text=str(total))
        self.pending_label.config(text=str(pending))
        self.closed_label.config(text=str(closed))
        self.officer_label.config(text=str(officers))

    # ======================================
    # TABS
    # ======================================

    def create_tabs(self):
        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill="both", expand=True, padx=10, pady=5)

        self.fir_tab = tk.Frame(self.tabs, bg="white")
        self.officer_tab = tk.Frame(self.tabs, bg="white")

        self.tabs.add(self.fir_tab, text="FIR Management")
        self.tabs.add(self.officer_tab, text="Officer Management")

        self.create_fir_tab()
        self.create_officer_tab()

    # ======================================
    # FIR MANAGEMENT
    # ======================================

    def create_fir_tab(self):
        title = tk.Label(
            self.fir_tab,
            text="FIR REGISTRATION AND MANAGEMENT",
            font=("Arial", 15, "bold"),
            bg="white",
            fg="#172554"
        )
        title.pack(pady=8)

        form = tk.Frame(self.fir_tab, bg="white")
        form.pack(fill="x", padx=15)

        self.fir_no = self.add_entry(form, "FIR Number", 0, 0)
        self.filing_date = self.add_entry(form, "Filing Date (YYYY-MM-DD)", 0, 2)
        self.filing_date.insert(0, date.today().isoformat())

        self.complainant = self.add_entry(form, "Complainant Name", 1, 0)
        self.phone = self.add_entry(form, "Complainant Phone", 1, 2)

        self.accused = self.add_entry(form, "Accused Name", 2, 0)
        self.location = self.add_entry(form, "Incident Location", 2, 2)

        tk.Label(
            form, text="Offense Category:",
            bg="white", font=("Arial", 10)
        ).grid(row=3, column=0, sticky="w", pady=5)

        self.offense = ttk.Combobox(
            form,
            values=[
                "Theft", "Robbery", "Assault", "Cyber Crime",
                "Fraud", "Missing Person", "Domestic Violence",
                "Traffic Violation", "Other"
            ],
            state="readonly",
            width=30
        )
        self.offense.grid(row=3, column=1, padx=5, pady=5)

        tk.Label(
            form, text="Police Station Beat:",
            bg="white", font=("Arial", 10)
        ).grid(row=3, column=2, sticky="w", pady=5)

        self.beat = ttk.Combobox(
            form,
            values=[
                "Beat 1", "Beat 2", "Beat 3",
                "Beat 4", "Beat 5"
            ],
            state="readonly",
            width=30
        )
        self.beat.grid(row=3, column=3, padx=5, pady=5)

        tk.Label(
            form, text="Investigating Officer:",
            bg="white", font=("Arial", 10)
        ).grid(row=4, column=0, sticky="w", pady=5)

        self.io = ttk.Combobox(
            form,
            state="readonly",
            width=30
        )
        self.io.grid(row=4, column=1, padx=5, pady=5)

        tk.Label(
            form, text="Case Status:",
            bg="white", font=("Arial", 10)
        ).grid(row=4, column=2, sticky="w", pady=5)

        self.status = ttk.Combobox(
            form,
            values=[
                "Pending", "Under Investigation", "Closed"
            ],
            state="readonly",
            width=30
        )
        self.status.grid(row=4, column=3, padx=5, pady=5)
        self.status.set("Pending")

        tk.Label(
            form,
            text="Incident Description:",
            bg="white",
            font=("Arial", 10)
        ).grid(row=5, column=0, sticky="nw", pady=5)

        self.details = tk.Text(
            form,
            width=75,
            height=3,
            font=("Arial", 10)
        )
        self.details.grid(
            row=5, column=1, columnspan=3,
            padx=5, pady=5, sticky="w"
        )

        # BUTTONS

        button_frame = tk.Frame(self.fir_tab, bg="white")
        button_frame.pack(pady=8)

        tk.Button(
            button_frame, text="ADD FIR",
            bg="#15803d", fg="white",
            width=13, command=self.add_fir
        ).pack(side="left", padx=5)

        tk.Button(
            button_frame, text="UPDATE FIR",
            bg="#2563eb", fg="white",
            width=13, command=self.update_fir
        ).pack(side="left", padx=5)

        tk.Button(
            button_frame, text="DELETE FIR",
            bg="#dc2626", fg="white",
            width=13, command=self.delete_fir
        ).pack(side="left", padx=5)

        tk.Button(
            button_frame, text="CLEAR",
            bg="#64748b", fg="white",
            width=13, command=self.clear_fir
        ).pack(side="left", padx=5)

        # SEARCH

        search_frame = tk.Frame(self.fir_tab, bg="white")
        search_frame.pack(fill="x", padx=15, pady=5)

        tk.Label(
            search_frame,
            text="Search FIR:",
            bg="white",
            font=("Arial", 10, "bold")
        ).pack(side="left")

        self.search_entry = tk.Entry(search_frame, width=30)
        self.search_entry.pack(side="left", padx=5)

        tk.Button(
            search_frame,
            text="SEARCH",
            bg="#0f766e",
            fg="white",
            command=self.search_fir
        ).pack(side="left", padx=5)

        tk.Button(
            search_frame,
            text="VIEW ALL",
            command=self.refresh_fir_table
        ).pack(side="left", padx=5)

        # FIR TABLE

        table_frame = tk.Frame(self.fir_tab)
        table_frame.pack(fill="both", expand=True, padx=15, pady=5)

        columns = (
            "fir_no", "date", "complainant", "phone",
            "accused", "offense", "beat", "officer", "status"
        )

        self.fir_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=8
        )

        headings = {
            "fir_no": "FIR Number",
            "date": "Filing Date",
            "complainant": "Complainant",
            "phone": "Phone",
            "accused": "Accused",
            "offense": "Offense",
            "beat": "Police Beat",
            "officer": "Officer",
            "status": "Status"
        }

        for col, heading in headings.items():
            self.fir_table.heading(col, text=heading)
            self.fir_table.column(col, width=115, anchor="center")

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.fir_table.yview
        )

        self.fir_table.configure(yscrollcommand=scrollbar.set)

        self.fir_table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.fir_table.bind(
            "<<TreeviewSelect>>",
            self.select_fir
        )

    # ======================================
    # ENTRY CREATION
    # ======================================

    def add_entry(self, parent, label, row, col):
        tk.Label(
            parent,
            text=label + ":",
            bg="white",
            font=("Arial", 10)
        ).grid(row=row, column=col, sticky="w", pady=5)

        entry = tk.Entry(parent, width=33)
        entry.grid(row=row, column=col + 1, padx=5, pady=5)

        return entry

    # ======================================
    # FIR VALIDATION
    # ======================================

    def validate_fir(self):
        fields = [
            self.fir_no.get().strip(),
            self.filing_date.get().strip(),
            self.complainant.get().strip(),
            self.phone.get().strip(),
            self.accused.get().strip(),
            self.location.get().strip(),
            self.offense.get().strip(),
            self.beat.get().strip(),
            self.status.get().strip(),
            self.details.get("1.0", "end").strip()
        ]

        if not all(fields):
            messagebox.showwarning(
                "Validation Error",
                "Please fill all FIR fields."
            )
            return False

        if not re.fullmatch(r"\d{10}", self.phone.get().strip()):
            messagebox.showwarning(
                "Invalid Phone",
                "Enter a valid 10-digit Indian phone number."
            )
            return False

        try:
            date.fromisoformat(self.filing_date.get().strip())
        except ValueError:
            messagebox.showwarning(
                "Invalid Date",
                "Enter the date in YYYY-MM-DD format."
            )
            return False

        if not self.io.get():
            messagebox.showwarning(
                "Officer Required",
                "Please add and select an investigating officer."
            )
            return False

        return True

    def get_officer_id(self):
        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT officer_id FROM officers WHERE name=?",
            (self.io.get(),)
        )

        result = cursor.fetchone()
        conn.close()

        return result[0] if result else None

    # ======================================
    # ADD FIR
    # ======================================

    def add_fir(self):
        if not self.validate_fir():
            return

        conn = connect_db()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO fir_records VALUES (
                    ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
                )
            """, (
                self.fir_no.get().strip(),
                self.filing_date.get().strip(),
                self.complainant.get().strip(),
                self.phone.get().strip(),
                self.accused.get().strip(),
                self.location.get().strip(),
                self.offense.get(),
                self.details.get("1.0", "end").strip(),
                self.get_officer_id(),
                self.status.get(),
                self.beat.get()
            ))

            conn.commit()

            messagebox.showinfo(
                "Success",
                "FIR added successfully!"
            )

            self.clear_fir()
            self.refresh_all()

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Error",
                "FIR number already exists. Use another FIR number."
            )

        finally:
            conn.close()

    # ======================================
    # SELECT FIR
    # ======================================

    def select_fir(self, event):
        selected = self.fir_table.selection()

        if not selected:
            return

        values = self.fir_table.item(selected[0], "values")
        fir_number = values[0]

        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM fir_records WHERE fir_no=?",
            (fir_number,)
        )

        record = cursor.fetchone()
        conn.close()

        if not record:
            return

        self.selected_fir = fir_number

        self.clear_fir(clear_selection=False)

        self.filing_date.delete(0, tk.END)

        self.fir_no.insert(0, record[0])
        self.filing_date.insert(0, record[1])
        self.complainant.insert(0, record[2])
        self.phone.insert(0, record[3])
        self.accused.insert(0, record[4])
        self.location.insert(0, record[5])
        self.offense.set(record[6])
        self.details.insert("1.0", record[7])

        self.status.set(record[9])
        self.beat.set(record[10] or "")

        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT name FROM officers WHERE officer_id=?",
            (record[8],)
        )

        officer = cursor.fetchone()
        conn.close()

        if officer:
            self.io.set(officer[0])

    # ======================================
    # UPDATE FIR
    # ======================================

    def update_fir(self):
        if not self.selected_fir:
            messagebox.showwarning(
                "Select FIR",
                "Please select an FIR record from the table."
            )
            return

        if not self.validate_fir():
            return

        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE fir_records SET
                filing_date=?,
                complainant_name=?,
                complainant_phone=?,
                accused_name=?,
                incident_location=?,
                offense_type=?,
                details=?,
                io_id=?,
                case_status=?,
                police_beat=?
            WHERE fir_no=?
        """, (
            self.filing_date.get().strip(),
            self.complainant.get().strip(),
            self.phone.get().strip(),
            self.accused.get().strip(),
            self.location.get().strip(),
            self.offense.get(),
            self.details.get("1.0", "end").strip(),
            self.get_officer_id(),
            self.status.get(),
            self.beat.get(),
            self.selected_fir
        ))

        conn.commit()
        conn.close()

        messagebox.showinfo(
            "Success",
            "FIR record updated successfully!"
        )

        self.clear_fir()
        self.refresh_all()

    # ======================================
    # DELETE FIR
    # ======================================

    def delete_fir(self):
        if not self.selected_fir:
            messagebox.showwarning(
                "Select FIR",
                "Please select an FIR record first."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this FIR?"
        )

        if confirm:
            conn = connect_db()
            cursor = conn.cursor()

            cursor.execute(
                "DELETE FROM fir_records WHERE fir_no=?",
                (self.selected_fir,)
            )

            conn.commit()
            conn.close()

            messagebox.showinfo(
                "Deleted",
                "FIR deleted successfully!"
            )

            self.clear_fir()
            self.refresh_all()

    # ======================================
    # CLEAR FIR FORM
    # ======================================

    def clear_fir(self, clear_selection=True):
        entries = [
            self.fir_no, self.filing_date,
            self.complainant, self.phone,
            self.accused, self.location
        ]

        for entry in entries:
            entry.delete(0, tk.END)

        self.filing_date.insert(0, date.today().isoformat())

        self.offense.set("")
        self.beat.set("")
        self.io.set("")
        self.status.set("Pending")

        self.details.delete("1.0", tk.END)

        if clear_selection:
            self.selected_fir = None
            for item in self.fir_table.selection():
                self.fir_table.selection_remove(item)

    # ======================================
    # SEARCH FIR
    # ======================================

    def search_fir(self):
        keyword = self.search_entry.get().strip()

        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                f.fir_no,
                f.filing_date,
                f.complainant_name,
                f.complainant_phone,
                f.accused_name,
                f.offense_type,
                f.police_beat,
                o.name,
                f.case_status
            FROM fir_records f
            LEFT JOIN officers o ON f.io_id=o.officer_id
            WHERE f.fir_no LIKE ?
               OR f.complainant_name LIKE ?
               OR f.accused_name LIKE ?
               OR f.offense_type LIKE ?
        """, tuple(["%" + keyword + "%"] * 4))

        records = cursor.fetchall()
        conn.close()

        self.display_fir_records(records)

    # ======================================
    # REFRESH FIR TABLE
    # ======================================

    def refresh_fir_table(self):
        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                f.fir_no,
                f.filing_date,
                f.complainant_name,
                f.complainant_phone,
                f.accused_name,
                f.offense_type,
                f.police_beat,
                o.name,
                f.case_status
            FROM fir_records f
            LEFT JOIN officers o ON f.io_id=o.officer_id
            ORDER BY f.filing_date DESC
        """)

        records = cursor.fetchall()
        conn.close()

        self.display_fir_records(records)

    def display_fir_records(self, records):
        for item in self.fir_table.get_children():
            self.fir_table.delete(item)

        for record in records:
            self.fir_table.insert("", "end", values=record)

    # ======================================
    # OFFICER MANAGEMENT
    # ======================================

    def create_officer_tab(self):
        tk.Label(
            self.officer_tab,
            text="POLICE OFFICER MANAGEMENT",
            font=("Arial", 15, "bold"),
            bg="white",
            fg="#172554"
        ).pack(pady=15)

        form = tk.Frame(self.officer_tab, bg="white")
        form.pack(pady=10)

        self.officer_name = self.add_entry(
            form, "Officer Name", 0, 0
        )

        self.badge_no = self.add_entry(
            form, "Badge Number", 0, 2
        )

        tk.Label(
            form,
            text="Officer Rank:",
            bg="white",
            font=("Arial", 10)
        ).grid(row=1, column=0, sticky="w", pady=8)

        self.rank = ttk.Combobox(
            form,
            values=[
                "Constable",
                "Head Constable",
                "Assistant Sub-Inspector",
                "Sub-Inspector",
                "Inspector",
                "Deputy Superintendent"
            ],
            state="readonly",
            width=30
        )
        self.rank.grid(row=1, column=1, padx=5, pady=8)

        buttons = tk.Frame(self.officer_tab, bg="white")
        buttons.pack(pady=10)

        tk.Button(
            buttons,
            text="ADD OFFICER",
            bg="#15803d",
            fg="white",
            width=15,
            command=self.add_officer
        ).pack(side="left", padx=5)

        tk.Button(
            buttons,
            text="UPDATE OFFICER",
            bg="#2563eb",
            fg="white",
            width=15,
            command=self.update_officer
        ).pack(side="left", padx=5)

        tk.Button(
            buttons,
            text="DELETE OFFICER",
            bg="#dc2626",
            fg="white",
            width=15,
            command=self.delete_officer
        ).pack(side="left", padx=5)

        tk.Button(
            buttons,
            text="CLEAR",
            command=self.clear_officer,
            width=12
        ).pack(side="left", padx=5)

        table_frame = tk.Frame(self.officer_tab)
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)

        columns = ("id", "name", "badge", "rank")

        self.officer_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=12
        )

        self.officer_table.heading("id", text="Officer ID")
        self.officer_table.heading("name", text="Officer Name")
        self.officer_table.heading("badge", text="Badge Number")
        self.officer_table.heading("rank", text="Rank")

        self.officer_table.column("id", width=100, anchor="center")
        self.officer_table.column("name", width=250, anchor="center")
        self.officer_table.column("badge", width=200, anchor="center")
        self.officer_table.column("rank", width=250, anchor="center")

        self.officer_table.pack(fill="both", expand=True)

        self.officer_table.bind(
            "<<TreeviewSelect>>",
            self.select_officer
        )

    # ======================================
    # ADD OFFICER
    # ======================================

    def add_officer(self):
        name = self.officer_name.get().strip()
        badge = self.badge_no.get().strip()
        rank = self.rank.get().strip()

        if not name or not badge or not rank:
            messagebox.showwarning(
                "Validation",
                "Please fill all officer details."
            )
            return

        conn = connect_db()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO officers (name, badge_no, rank)
                VALUES (?, ?, ?)
            """, (name, badge, rank))

            conn.commit()

            messagebox.showinfo(
                "Success",
                "Officer added successfully!"
            )

            self.clear_officer()
            self.refresh_all()

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Error",
                "Badge number already exists."
            )

        finally:
            conn.close()

    # ======================================
    # SELECT OFFICER
    # ======================================

    def select_officer(self, event):
        selected = self.officer_table.selection()

        if not selected:
            return

        values = self.officer_table.item(
            selected[0], "values"
        )

        self.selected_officer = values[0]

        self.officer_name.delete(0, tk.END)
        self.badge_no.delete(0, tk.END)

        self.officer_name.insert(0, values[1])
        self.badge_no.insert(0, values[2])
        self.rank.set(values[3])

    # ======================================
    # UPDATE OFFICER
    # ======================================

    def update_officer(self):
        if not self.selected_officer:
            messagebox.showwarning(
                "Select Officer",
                "Select an officer from the table."
            )
            return

        name = self.officer_name.get().strip()
        badge = self.badge_no.get().strip()
        rank = self.rank.get().strip()

        if not name or not badge or not rank:
            messagebox.showwarning(
                "Validation",
                "Please fill all officer details."
            )
            return

        conn = connect_db()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                UPDATE officers
                SET name=?, badge_no=?, rank=?
                WHERE officer_id=?
            """, (
                name, badge, rank, self.selected_officer
            ))

            conn.commit()

            messagebox.showinfo(
                "Success",
                "Officer updated successfully!"
            )

            self.clear_officer()
            self.refresh_all()

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Error",
                "Badge number already exists."
            )

        finally:
            conn.close()

    # ======================================
    # DELETE OFFICER
    # ======================================

    def delete_officer(self):
        if not self.selected_officer:
            messagebox.showwarning(
                "Select Officer",
                "Select an officer from the table."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Delete this officer?"
        )

        if confirm:
            conn = connect_db()
            cursor = conn.cursor()

            cursor.execute(
                "SELECT COUNT(*) FROM fir_records WHERE io_id=?",
                (self.selected_officer,)
            )

            assigned = cursor.fetchone()[0]

            if assigned > 0:
                conn.close()
                messagebox.showwarning(
                    "Officer Assigned",
                    "This officer is assigned to FIR records. "
                    "Reassign those FIRs before deleting the officer."
                )
                return

            cursor.execute(
                "DELETE FROM officers WHERE officer_id=?",
                (self.selected_officer,)
            )

            conn.commit()
            conn.close()

            messagebox.showinfo(
                "Deleted",
                "Officer deleted successfully!"
            )

            self.clear_officer()
            self.refresh_all()

    # ======================================
    # CLEAR OFFICER FORM
    # ======================================

    def clear_officer(self):
        self.officer_name.delete(0, tk.END)
        self.badge_no.delete(0, tk.END)
        self.rank.set("")
        self.selected_officer = None

        for item in self.officer_table.selection():
            self.officer_table.selection_remove(item)

    # ======================================
    # REFRESH OFFICER TABLE
    # ======================================

    def refresh_officer_table(self):
        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT officer_id, name, badge_no, rank
            FROM officers
            ORDER BY officer_id
        """)

        records = cursor.fetchall()
        conn.close()

        for item in self.officer_table.get_children():
            self.officer_table.delete(item)

        for record in records:
            self.officer_table.insert("", "end", values=record)

        officer_names = [record[1] for record in records]
        self.io["values"] = officer_names

    # ======================================
    # REFRESH ALL DATA
    # ======================================

    def refresh_all(self):
        self.refresh_fir_table()
        self.refresh_officer_table()
        self.update_dashboard()


# ==========================================
# APPLICATION STARTING POINT
# ==========================================

if __name__ == "__main__":
    root = tk.Tk()
    app = PoliceFIRManager(root)
    root.mainloop()
