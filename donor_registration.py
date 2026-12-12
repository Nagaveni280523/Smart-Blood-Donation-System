"""
donor_registration.py
---------------------
Donor registration screen with eligibility + reliability logic.
"""

import tkinter as tk
from tkinter import ttk
from datetime import datetime
from utils import (palette, BLOOD_GROUPS, GENDERS, TIME_SLOTS, DONORS,
                   days_since, next_eligible_date, compute_reliability)
import alerts
from database import connect_db


class DonorRegistrationPage(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, style="TFrame")
        self.entries = {}
        self._build()

    def _build(self):
        p = palette()

        # Header
        header = tk.Frame(self, bg=p["primary"], height=70)
        header.pack(fill="x")
        tk.Label(header, text="👤  Donor Registration",
                 bg=p["primary"], fg="white",
                 font=("Segoe UI", 20, "bold")).pack(side="left", padx=24, pady=16)

        # Card container
        wrapper = tk.Frame(self, bg=p["bg"])
        wrapper.pack(fill="both", expand=True, padx=30, pady=20)

        card = tk.Frame(wrapper, bg=p["card"], highlightbackground=p["border"],
                        highlightthickness=1)
        card.pack(fill="both", expand=True)

        tk.Label(card, text="Register a New Donor",
                 bg=p["card"], fg=p["text"],
                 font=("Segoe UI", 16, "bold")).grid(row=0, column=0, columnspan=4,
                                                    pady=(20, 4), padx=20, sticky="w")
        tk.Label(card, text="Fill the details below. Eligibility is checked automatically.",
                 bg=p["card"], fg=p["muted"],
                 font=("Segoe UI", 10)).grid(row=1, column=0, columnspan=4,
                                             padx=20, pady=(0, 16), sticky="w")

        fields = [
            ("Full Name", "name", "entry"),
            ("Age", "age", "entry"),
            ("Gender", "gender", "combo", GENDERS),
            ("Blood Group", "blood_group", "combo", BLOOD_GROUPS),
            ("Weight (kg)", "weight", "entry"),
            ("Hemoglobin Level (g/dL)", "hb", "entry"),
            ("Phone Number", "phone", "entry"),
            ("Location / Pincode", "location", "entry"),
            ("Last Donation Date (YYYY-MM-DD)", "last_donation", "entry"),
            ("Availability Time Slot", "slot", "combo", TIME_SLOTS),
        ]

        for i, field in enumerate(fields):
            label, key, kind, *opts = field
            r = 2 + i // 2
            c = (i % 2) * 2
            tk.Label(card, text=label, bg=p["card"], fg=p["text"],
                     font=("Segoe UI", 10, "bold")).grid(
                row=r, column=c, sticky="w", padx=20, pady=(8, 2))
            if kind == "entry":
                w = ttk.Entry(card, width=32)
            else:
                w = ttk.Combobox(card, values=opts[0], width=30, state="readonly")
            w.grid(row=r, column=c + 1, padx=10, pady=6, sticky="w")
            self.entries[key] = w

        # Result label
        self.result_var = tk.StringVar(value="")
        self.result = tk.Label(card, textvariable=self.result_var,
                               bg=p["card"], fg=p["primary"],
                               font=("Segoe UI", 11, "bold"), justify="left",
                               anchor="w", wraplength=700)
        self.result.grid(row=20, column=0, columnspan=4, sticky="we",
                         padx=20, pady=(20, 6))

        # Buttons
        btns = tk.Frame(card, bg=p["card"])
        btns.grid(row=21, column=0, columnspan=4, sticky="we", padx=20, pady=20)
        ttk.Button(btns, text="✔ Check Eligibility",
                   style="Ghost.TButton", command=self.check_eligibility).pack(side="left", padx=4)
        ttk.Button(btns, text="➕ Register Donor",
                   style="Primary.TButton", command=self.register).pack(side="left", padx=4)
        ttk.Button(btns, text="🧹 Clear Form",
                   style="Ghost.TButton", command=self.clear).pack(side="left", padx=4)

    # ---------- logic ----------
    def _data(self):
        return {k: w.get().strip() for k, w in self.entries.items()}

    def check_eligibility(self):
        d = self._data()
        try:
            hb = float(d.get("hb") or 0)
            age = int(d.get("age") or 0)
            weight = float(d.get("weight") or 0)
        except ValueError:
            alerts.error("Invalid Input", "Age, Weight and Hemoglobin must be numbers.")
            return

        last = d.get("last_donation", "")
        since = days_since(last) if last else 9999
        next_date = next_eligible_date(last) if last else "—"

        problems = []
        if age < 18 or age > 65: problems.append("Age must be 18–65")
        if weight < 50: problems.append("Weight must be ≥ 50 kg")
        if hb < 12:
            problems.append(f"Hemoglobin {hb} is low (min 12)")
            alerts.warn("Low Hemoglobin",
                        f"Hemoglobin {hb} g/dL is below the safe limit (12).")
        if last and since < 90:
            problems.append(f"Last donation was {since} days ago (must be ≥ 90)")

        score = compute_reliability({"hb": hb, "weight": weight,
                                     "available": True, "last_donation": last})

        if problems:
            self.result.configure(fg=palette()["danger"])
            self.result_var.set("❌ Not Eligible:\n• " + "\n• ".join(problems) +
                                f"\n\nNext eligible date: {next_date}"
                                f"\nReliability Score: {score} / 5.0")
        else:
            self.result.configure(fg=palette()["success"])
            self.result_var.set(f"✅ Eligible to donate!\n"
                                f"Next eligible date: {next_date}\n"
                                f"Reliability Score: {score} / 5.0")

    def register(self):
            d = self._data()

            if not d.get("name") or not d.get("blood_group"):
                alerts.error("Missing", "Name and Blood Group are required.")
                return

            try:
                new = {
                    "id": max([x["id"] for x in DONORS]) + 1,
                    "name": d["name"],
                    "age": int(d.get("age") or 0),
                    "gender": d.get("gender") or "Other",
                    "blood_group": d["blood_group"],
                    "weight": float(d.get("weight") or 0),
                    "hb": float(d.get("hb") or 0),
                    "phone": d.get("phone", ""),
                    "location": d.get("location", ""),
                    "last_donation": d.get("last_donation"),
                    "slot": d.get("slot") or "Anytime",
                    "available": True,
                }

                new["reliability"] = compute_reliability(new)

                conn = connect_db()
                cursor = conn.cursor()

                cursor.execute("""
                INSERT INTO donors
                (name, age, blood_group, weight,
                hemoglobin, phone, location,
                last_donation, availability,
                reliability_score)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                """,
                (
                    new["name"],
                    new["age"],
                    new["blood_group"],
                    new["weight"],
                    new["hb"],
                    new["phone"],
                    new["location"],
                    new["last_donation"],
                    new["slot"],
                    int(new["reliability"])
                ))

                conn.commit()
                conn.close()

                alerts.info(
                    "Registered",
                    f"Donor {new['name']} registered successfully!\n"
                    f"Reliability: {new['reliability']} ★"
                )

                self.clear()

            except ValueError:
                alerts.error(
                    "Invalid Input",
                    "Please check numeric fields."
                )

    def clear(self):
        for w in self.entries.values():
            if isinstance(w, ttk.Combobox): w.set("")
            else: w.delete(0, "end")
        self.result_var.set("")
