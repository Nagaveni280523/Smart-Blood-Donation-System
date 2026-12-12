"""
admin_panel.py
--------------
Admin dashboard: stats, donor table, request table, emergency queue,
fake-request panel actions, and report generation.
"""

import tkinter as tk
from tkinter import ttk
from utils import (palette, DONORS, REQUESTS, RARE_GROUPS, REQUEST_FREQUENCY, stats)
import alerts


class AdminPanel(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, style="TFrame")
        self._build()

    def _build(self):
        p = palette()
        header = tk.Frame(self, bg=p["primary"], height=70)
        header.pack(fill="x")
        tk.Label(header, text="👨‍💼  Admin Dashboard",
                 bg=p["primary"], fg="white",
                 font=("Segoe UI", 20, "bold")).pack(side="left", padx=24, pady=16)

        # Stat row
        s = stats()
        rare_alerts = sum(1 for d in DONORS if d["blood_group"] in RARE_GROUPS)
        stat_row = tk.Frame(self, bg=p["bg"])
        stat_row.pack(fill="x", padx=20, pady=15)
        for label, val, color in [
            ("Total Donors", s["donors"], p["primary"]),
            ("Active Requests", len(REQUESTS), "#2563EB"),
            ("Emergency Cases", s["emergencies"], p["danger"]),
            ("Rare Blood Alerts", rare_alerts, p["warning"]),
        ]:
            self._stat_card(stat_row, label, val, color)

        # Action buttons
        actions = tk.Frame(self, bg=p["bg"])
        actions.pack(fill="x", padx=20, pady=(0, 10))
        ttk.Button(actions, text="🗑 Remove Fake Requests",
                   style="Danger.TButton",
                   command=self.remove_fakes).pack(side="left", padx=4)
        ttk.Button(actions, text="✅ Approve Donors",
                   style="Success.TButton",
                   command=self.approve).pack(side="left", padx=4)
        ttk.Button(actions, text="🚨 Send Emergency Alert",
                   style="Primary.TButton",
                   command=self.send_alert).pack(side="left", padx=4)
        ttk.Button(actions, text="📄 Generate Report",
                   style="Ghost.TButton",
                   command=self.report).pack(side="left", padx=4)

        # Notebook with tables
        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=20, pady=10)

        nb.add(self._donor_table(nb), text="🩸 Donors")
        nb.add(self._request_table(nb), text="📋 Requests")
        nb.add(self._emergency_table(nb), text="🚨 Emergency Queue")

    def _stat_card(self, parent, label, val, color):
        p = palette()
        card = tk.Frame(parent, bg=p["card"], highlightbackground=p["border"],
                        highlightthickness=1)
        card.pack(side="left", fill="both", expand=True, padx=6)
        tk.Label(card, text=str(val), bg=p["card"], fg=color,
                 font=("Segoe UI", 24, "bold")).pack(pady=(14, 0))
        tk.Label(card, text=label, bg=p["card"], fg=p["muted"],
                 font=("Segoe UI", 10)).pack(pady=(0, 14))

    def _donor_table(self, parent):
        f = ttk.Frame(parent)
        cols = ("id", "name", "group", "location", "slot", "reliability", "available")
        t = ttk.Treeview(f, columns=cols, show="headings", height=10)
        for c, w in zip(cols, (50, 160, 80, 180, 180, 110, 100)):
            t.heading(c, text=c.title()); t.column(c, width=w, anchor="w")
        for d in DONORS:
            t.insert("", "end", values=(d["id"], d["name"], d["blood_group"],
                                        d["location"], d["slot"],
                                        f"{d['reliability']} ★",
                                        "Yes" if d["available"] else "No"))
        t.pack(fill="both", expand=True, padx=10, pady=10)
        return f

    def _request_table(self, parent):
        f = ttk.Frame(parent)
        cols = ("id", "patient", "group", "units", "hospital", "priority", "fulfilled")
        t = ttk.Treeview(f, columns=cols, show="headings", height=10)
        for c, w in zip(cols, (50, 150, 80, 70, 160, 100, 100)):
            t.heading(c, text=c.title()); t.column(c, width=w, anchor="w")
        for r in REQUESTS:
            t.insert("", "end", values=(r["id"], r["patient"], r["blood_group"],
                                        r["units"], r["hospital"], r["priority"],
                                        f"{r['fulfilled']}/{r['units']}"))
        t.pack(fill="both", expand=True, padx=10, pady=10)
        return f

    def _emergency_table(self, parent):
        f = ttk.Frame(parent)
        cols = ("id", "patient", "group", "hospital", "location")
        t = ttk.Treeview(f, columns=cols, show="headings", height=10)
        for c, w in zip(cols, (50, 160, 80, 160, 160)):
            t.heading(c, text=c.title()); t.column(c, width=w, anchor="w")
        for r in REQUESTS:
            if r["priority"] == "Critical":
                t.insert("", "end", values=(r["id"], r["patient"], r["blood_group"],
                                            r["hospital"], r["location"]))

        # Suspicious activity panel beneath
        p = palette()
        warn_card = tk.Frame(f, bg=p["card"], highlightbackground=p["danger"],
                             highlightthickness=2)
        warn_card.pack(fill="x", padx=10, pady=10)
        tk.Label(warn_card, text="⚠ Fake / Suspicious Request Detection",
                 bg=p["card"], fg=p["danger"],
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=12, pady=(10, 4))
        for user, n in REQUEST_FREQUENCY.items():
            color = p["danger"] if n >= 5 else p["muted"]
            line = f"• {user} → {n} requests"
            if n >= 5: line += "    ⚠ Suspicious Request Activity Detected"
            tk.Label(warn_card, text=line, bg=p["card"], fg=color,
                     font=("Segoe UI", 10, "bold" if n >= 5 else "normal")
                     ).pack(anchor="w", padx=16, pady=2)
        tk.Label(warn_card, text="", bg=p["card"]).pack(pady=4)
        t.pack(fill="both", expand=True, padx=10, pady=(10, 0))
        return f

    # ---------- actions ----------
    def remove_fakes(self):
        flagged = [u for u, n in REQUEST_FREQUENCY.items() if n >= 5]
        if not flagged:
            alerts.info("Fake Requests", "No suspicious requests detected.")
            return
        if alerts.confirm("Remove Fake Requests",
                          f"Remove requests from: {', '.join(flagged)}?"):
            REQUESTS[:] = [r for r in REQUESTS if r.get("requester") not in flagged]
            for u in flagged: REQUEST_FREQUENCY[u] = 0
            alerts.info("Done", "Suspicious requests removed.")

    def approve(self):
        alerts.info("Donors Approved", f"All {len(DONORS)} donors approved successfully.")

    def send_alert(self):
        alerts.warn("Emergency Alert Sent",
                    "🚨 Emergency alert broadcast to all nearby available donors!")

    def report(self):
        s = stats()
        msg = (f"=== Blood Bank Report ===\n"
               f"Donors: {s['donors']}\n"
               f"Available Donors: {s['available']}\n"
               f"Active Requests: {len(REQUESTS)}\n"
               f"Emergencies: {s['emergencies']}\n"
               f"Rare Requests: {s['rare']}\n")
        alerts.info("Report Generated", msg)
