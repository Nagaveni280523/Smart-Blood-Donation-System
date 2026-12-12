"""
analytics_dashboard.py
----------------------
Matplotlib charts embedded in Tkinter — demand prediction,
blood-group distribution, donor availability, etc.
"""

import tkinter as tk
from tkinter import ttk
from collections import Counter
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from utils import palette, DONORS, REQUESTS, BLOOD_GROUPS, RARE_GROUPS


class AnalyticsDashboard(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, style="TFrame")
        self._build()

    def _build(self):
        p = palette()
        header = tk.Frame(self, bg=p["primary"], height=70)
        header.pack(fill="x")
        tk.Label(header, text="📊  Analytics Dashboard",
                 bg=p["primary"], fg="white",
                 font=("Segoe UI", 20, "bold")).pack(side="left", padx=24, pady=16)

        # Scrollable canvas area
        outer = tk.Frame(self, bg=p["bg"])
        outer.pack(fill="both", expand=True)
        canvas = tk.Canvas(outer, bg=p["bg"], highlightthickness=0)
        scroll = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        wrap = tk.Frame(canvas, bg=p["bg"])
        wrap.bind("<Configure>",
                  lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=wrap, anchor="nw")
        canvas.configure(yscrollcommand=scroll.set)
        canvas.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        # Build chart grid (2 cols)
        row1 = tk.Frame(wrap, bg=p["bg"]); row1.pack(fill="x", padx=20, pady=10)
        row2 = tk.Frame(wrap, bg=p["bg"]); row2.pack(fill="x", padx=20, pady=10)
        row3 = tk.Frame(wrap, bg=p["bg"]); row3.pack(fill="x", padx=20, pady=10)

        self._chart_card(row1, "Most Requested Blood Groups", self._most_requested, "left")
        self._chart_card(row1, "Blood Group Distribution (Donors)", self._donor_pie, "right")
        self._chart_card(row2, "Donation Trends (Last 6 Months)", self._trends, "left")
        self._chart_card(row2, "Emergency Requests by Priority", self._priority_bar, "right")
        self._chart_card(row3, "Rare vs Common Blood Stats", self._rare_bar, "left")
        self._chart_card(row3, "Donor Availability", self._availability_pie, "right")

    def _chart_card(self, parent, title, builder, side):
        p = palette()
        card = tk.Frame(parent, bg=p["card"],
                        highlightbackground=p["border"], highlightthickness=1)
        card.pack(side=side, fill="both", expand=True, padx=8)
        tk.Label(card, text=title, bg=p["card"], fg=p["text"],
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(10, 0))
        fig = Figure(figsize=(5.2, 3.2), dpi=90, facecolor=p["card"])
        ax = fig.add_subplot(111)
        builder(ax)
        ax.set_facecolor(p["card"])
        for spine in ax.spines.values(): spine.set_color(p["border"])
        ax.tick_params(colors=p["muted"])
        FigureCanvasTkAgg(fig, master=card).get_tk_widget().pack(
            fill="both", expand=True, padx=10, pady=10)

    # ---------- chart builders ----------
    def _most_requested(self, ax):
        cnt = Counter(r["blood_group"] for r in REQUESTS)
        groups = BLOOD_GROUPS
        vals = [cnt.get(g, 0) for g in groups]
        ax.bar(groups, vals, color="#E63946")
        ax.set_ylabel("Requests")

    def _donor_pie(self, ax):
        cnt = Counter(d["blood_group"] for d in DONORS)
        labels = list(cnt.keys())
        vals = list(cnt.values())
        colors = ["#E63946", "#FF6B6B", "#F59E0B", "#16A34A",
                  "#2563EB", "#7C3AED", "#DB2777", "#0EA5E9"]
        ax.pie(vals, labels=labels, autopct="%1.0f%%", colors=colors[:len(vals)],
               textprops={"fontsize": 8})

    def _trends(self, ax):
        months = ["Dec", "Jan", "Feb", "Mar", "Apr", "May"]
        donations = [22, 28, 24, 30, 35, 41]
        ax.plot(months, donations, marker="o", color="#E63946", linewidth=2.4)
        ax.fill_between(months, donations, alpha=0.15, color="#E63946")
        ax.set_ylabel("Donations")

    def _priority_bar(self, ax):
        cnt = Counter(r["priority"] for r in REQUESTS)
        labels = ["Normal", "Urgent", "Critical"]
        vals = [cnt.get(x, 0) for x in labels]
        ax.bar(labels, vals, color=["#16A34A", "#F59E0B", "#DC2626"])
        ax.set_ylabel("Requests")

    def _rare_bar(self, ax):
        rare = sum(1 for d in DONORS if d["blood_group"] in RARE_GROUPS)
        common = len(DONORS) - rare
        ax.bar(["Common", "Rare"], [common, rare],
               color=["#2563EB", "#E63946"])
        ax.set_ylabel("Donors")

    def _availability_pie(self, ax):
        a = sum(1 for d in DONORS if d["available"])
        u = len(DONORS) - a
        ax.pie([a, u], labels=["Available", "Unavailable"],
               colors=["#16A34A", "#9CA3AF"], autopct="%1.0f%%",
               textprops={"fontsize": 9})
