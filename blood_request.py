"""
blood_request.py
----------------
Blood request screen with priority handling, rare-group alerts,
matched-donor cards, and multi-donor progress bar.
"""

import tkinter as tk
from tkinter import ttk
from utils import (palette, BLOOD_GROUPS, PRIORITIES, RARE_GROUPS,
                   DONORS, REQUESTS, stars)
import alerts
from database import add_blood_request

class BloodRequestPage(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, style="TFrame")
        self.entries = {}
        self._build()

    def _build(self):
        p = palette()
        header = tk.Frame(self, bg=p["primary"], height=70)
        header.pack(fill="x")
        tk.Label(header, text="🚨  Request Blood",
                 bg=p["primary"], fg="white",
                 font=("Segoe UI", 20, "bold")).pack(side="left", padx=24, pady=16)

        self.banner_holder = tk.Frame(self, bg=p["bg"])
        self.banner_holder.pack(fill="x", padx=30, pady=(10, 0))

        body = tk.Frame(self, bg=p["bg"])
        body.pack(fill="both", expand=True, padx=30, pady=15)

        # Left: form card
        form = tk.Frame(body, bg=p["card"], highlightbackground=p["border"],
                        highlightthickness=1)
        form.pack(side="left", fill="both", expand=True, padx=(0, 10))

        tk.Label(form, text="Patient / Hospital Details",
                 bg=p["card"], fg=p["text"],
                 font=("Segoe UI", 14, "bold")).grid(row=0, column=0, columnspan=2,
                                                    pady=(16, 4), padx=18, sticky="w")

        fields = [
            ("Patient Name", "patient", "entry"),
            ("Required Blood Group", "blood_group", "combo", BLOOD_GROUPS),
            ("Units Required", "units", "entry"),
            ("Hospital Name", "hospital", "entry"),
            ("Location", "location", "entry"),
            ("Priority Level", "priority", "combo", PRIORITIES),
        ]
        for i, f in enumerate(fields):
            label, key, kind, *opts = f
            tk.Label(form, text=label, bg=p["card"], fg=p["text"],
                     font=("Segoe UI", 10, "bold")).grid(
                row=i + 1, column=0, sticky="w", padx=18, pady=(10, 2))
            if kind == "entry":
                w = ttk.Entry(form, width=32)
            else:
                w = ttk.Combobox(form, values=opts[0], width=30, state="readonly")
            w.grid(row=i + 1, column=1, padx=10, pady=6, sticky="w")
            self.entries[key] = w

        btns = tk.Frame(form, bg=p["card"])
        btns.grid(row=99, column=0, columnspan=2, pady=18, padx=18, sticky="w")
        ttk.Button(btns, text="📨 Submit Request",
                   style="Primary.TButton", command=self.submit).pack(side="left", padx=4)
        ttk.Button(btns, text="⚡ Emergency Match",
                   style="Danger.TButton", command=self.emergency_match).pack(side="left", padx=4)
        ttk.Button(btns, text="🧹 Clear",
                   style="Ghost.TButton", command=self.clear).pack(side="left", padx=4)

        # Right: matched donor cards
        right = tk.Frame(body, bg=p["bg"])
        right.pack(side="right", fill="both", expand=True, padx=(10, 0))

        tk.Label(right, text="Matched Donors",
                 bg=p["bg"], fg=p["text"],
                 font=("Segoe UI", 14, "bold")).pack(anchor="w")

        self.progress_lbl = tk.Label(right, text="Fulfillment progress: —",
                                     bg=p["bg"], fg=p["muted"], font=("Segoe UI", 10))
        self.progress_lbl.pack(anchor="w", pady=(8, 4))
        self.progress = ttk.Progressbar(right, style="Red.Horizontal.TProgressbar",
                                        length=300, maximum=100)
        self.progress.pack(fill="x", pady=(0, 10))

        # scrollable donor list
        canvas = tk.Canvas(right, bg=p["bg"], highlightthickness=0)
        scroll = ttk.Scrollbar(right, orient="vertical", command=canvas.yview)
        self.cards_frame = tk.Frame(canvas, bg=p["bg"])
        self.cards_frame.bind("<Configure>",
                              lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.cards_frame, anchor="nw")
        canvas.configure(yscrollcommand=scroll.set)
        canvas.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

    # ---------- logic ----------
    def _data(self):
        return {k: w.get().strip() for k, w in self.entries.items()}

    def submit(self):
        d = self._data()
        if not d.get("patient") or not d.get("blood_group") or not d.get("units"):
            alerts.error("Missing", "Patient, Blood Group and Units are required.")
            return
        try:
            units = int(d["units"])
        except ValueError:
            alerts.error("Invalid", "Units must be a number.")
            return

        bg = d["blood_group"]
        prio = d.get("priority") or "Normal"

        print("Blood request function called")

        add_blood_request(
            d["patient"],
            d["blood_group"],
            units,
            d["hospital"],
            "",
            prio
        )
        
        print("Blood request saved")

        # Critical banner
        for c in self.banner_holder.winfo_children():
            c.destroy()
        if prio == "Critical":
            from alerts import emergency_banner
            emergency_banner(self.banner_holder,
                             f"🚨 CRITICAL request for {bg} — {units} units at {d.get('hospital','—')}"
                             ).pack(fill="x")

        # Rare group alert
        if bg in RARE_GROUPS:
            alerts.warn("Rare Blood Group",
                        f"{bg} is a rare blood group. Sending priority alerts to nearby donors.")

        REQUESTS.append({
            "id": max([r["id"] for r in REQUESTS]) + 1,
            "patient": d["patient"], "blood_group": bg, "units": units,
            "hospital": d.get("hospital", ""), "location": d.get("location", ""),
            "priority": prio, "fulfilled": 0, "requester": "user_new",
        })

        self._show_matches(bg, units)
        alerts.info("Request Submitted",
                    f"Blood request for {d['patient']} submitted.\nMatched donors shown on the right.")

    def emergency_match(self):
        d = self._data()
        bg = d.get("blood_group") or "O+"
        units = 0
        try:
            units = int(d.get("units") or 1)
        except ValueError:
            units = 1
        self._show_matches(bg, units)

    def _show_matches(self, bg, units):
        for c in self.cards_frame.winfo_children():
            c.destroy()
        p = palette()
        matches = [d for d in DONORS
                   if d["blood_group"] == bg and d["available"]]
        matches.sort(key=lambda x: x.get("reliability", 0), reverse=True)

        if not matches:
            tk.Label(self.cards_frame, text="No donors found for this group.",
                     bg=p["bg"], fg=p["muted"],
                     font=("Segoe UI", 11, "italic")).pack(anchor="w", pady=10)
            self.progress["value"] = 0
            self.progress_lbl.configure(text="No matches found")
            return

        fulfilled = min(len(matches), units) if units else len(matches)
        pct = int((fulfilled / max(units, 1)) * 100) if units else 100
        self.progress["value"] = min(pct, 100)
        self.progress_lbl.configure(
            text=f"Fulfillment: {fulfilled}/{units or '?'} donors matched ({pct}%)")

        for m in matches:
            card = tk.Frame(self.cards_frame, bg=p["card"],
                            highlightbackground=p["border"], highlightthickness=1)
            card.pack(fill="x", pady=6, padx=2)
            tk.Label(card, text=f"🩸 {m['name']}  ({m['blood_group']})",
                     bg=p["card"], fg=p["primary"],
                     font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=12, pady=(8, 0))
            tk.Label(card, text=f"📍 {m['location']}    📞 {m['phone']}",
                     bg=p["card"], fg=p["text"],
                     font=("Segoe UI", 10)).pack(anchor="w", padx=12)
            tk.Label(card,
                     text=f"⭐ {stars(m['reliability'])} ({m['reliability']})   ⏰ {m['slot']}",
                     bg=p["card"], fg=p["muted"],
                     font=("Segoe UI", 10)).pack(anchor="w", padx=12, pady=(0, 8))

    def clear(self):
        for w in self.entries.values():
            if isinstance(w, ttk.Combobox): w.set("")
            else: w.delete(0, "end")
        for c in self.cards_frame.winfo_children(): c.destroy()
        for c in self.banner_holder.winfo_children(): c.destroy()
        self.progress["value"] = 0
        self.progress_lbl.configure(text="Fulfillment progress: —")
