"""
donor_search.py
---------------
Smart donor search with multi-filter UI and donor cards.
"""

import tkinter as tk
from tkinter import ttk
from utils import (palette, BLOOD_GROUPS, TIME_SLOTS, DONORS, stars, days_since)


class DonorSearchPage(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, style="TFrame")
        self._build()
        self.search()

    def _build(self):
        p = palette()
        header = tk.Frame(self, bg=p["primary"], height=70)
        header.pack(fill="x")
        tk.Label(header, text="🔍  Smart Donor Search",
                 bg=p["primary"], fg="white",
                 font=("Segoe UI", 20, "bold")).pack(side="left", padx=24, pady=16)

        # Filters
        filt = tk.Frame(self, bg=p["card"], highlightbackground=p["border"],
                        highlightthickness=1)
        filt.pack(fill="x", padx=20, pady=15)

        def add(col, label, widget):
            tk.Label(filt, text=label, bg=p["card"], fg=p["text"],
                     font=("Segoe UI", 10, "bold")).grid(row=0, column=col, padx=10,
                                                         pady=(10, 0), sticky="w")
            widget.grid(row=1, column=col, padx=10, pady=(0, 12), sticky="w")

        self.f_bg = ttk.Combobox(filt, values=["Any"] + BLOOD_GROUPS, width=12, state="readonly")
        self.f_bg.set("Any")
        self.f_loc = ttk.Entry(filt, width=18)
        self.f_slot = ttk.Combobox(filt, values=["Any"] + TIME_SLOTS, width=20, state="readonly")
        self.f_slot.set("Any")
        self.f_rel = ttk.Combobox(filt, values=["0", "3", "4", "4.5"], width=8, state="readonly")
        self.f_rel.set("0")

        add(0, "Blood Group", self.f_bg)
        add(1, "Location contains", self.f_loc)
        add(2, "Time Slot", self.f_slot)
        add(3, "Min Reliability", self.f_rel)

        ttk.Button(filt, text="🔎 Search", style="Primary.TButton",
                   command=self.search).grid(row=1, column=4, padx=14)

        # Results
        wrap = tk.Frame(self, bg=p["bg"])
        wrap.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        self.canvas = tk.Canvas(wrap, bg=p["bg"], highlightthickness=0)
        scroll = ttk.Scrollbar(wrap, orient="vertical", command=self.canvas.yview)
        self.list_frame = tk.Frame(self.canvas, bg=p["bg"])
        self.list_frame.bind("<Configure>",
                             lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.list_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scroll.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

    def search(self):
        for c in self.list_frame.winfo_children():
            c.destroy()

        p = palette()
        bg = self.f_bg.get()
        loc = self.f_loc.get().strip().lower()
        slot = self.f_slot.get()
        try:
            min_rel = float(self.f_rel.get())
        except ValueError:
            min_rel = 0

        results = []
        for d in DONORS:
            if bg != "Any" and d["blood_group"] != bg: continue
            if loc and loc not in d["location"].lower(): continue
            if slot != "Any" and d["slot"] != slot and d["slot"] != "Anytime": continue
            if d.get("reliability", 0) < min_rel: continue
            results.append(d)

        # Sort: most reliable first; geo match (location text contained) bumped
        results.sort(key=lambda x: (loc in x["location"].lower() if loc else False,
                                    x.get("reliability", 0)), reverse=True)

        if not results:
            tk.Label(self.list_frame, text="No donors match your filters.",
                     bg=p["bg"], fg=p["muted"],
                     font=("Segoe UI", 12, "italic")).pack(pady=20)
            return

        for d in results:
            self._card(d, loc)

    def _card(self, d, loc):
        p = palette()
        nearest = loc and loc in d["location"].lower()
        card = tk.Frame(self.list_frame, bg=p["card"],
                        highlightbackground=p["primary"] if nearest else p["border"],
                        highlightthickness=2 if nearest else 1)
        card.pack(fill="x", pady=6, padx=4)

        top = tk.Frame(card, bg=p["card"])
        top.pack(fill="x", padx=14, pady=(10, 0))
        tk.Label(top, text=f"🩸 {d['name']}",
                 bg=p["card"], fg=p["primary"],
                 font=("Segoe UI", 13, "bold")).pack(side="left")
        tk.Label(top, text=f"  ({d['blood_group']})",
                 bg=p["card"], fg=p["text"],
                 font=("Segoe UI", 12, "bold")).pack(side="left")
        if nearest:
            tk.Label(top, text="  📍 NEAREST MATCH",
                     bg=p["card"], fg=p["success"],
                     font=("Segoe UI", 9, "bold")).pack(side="left", padx=8)

        tk.Label(card, text=f"📍 {d['location']}     📞 {d['phone']}",
                 bg=p["card"], fg=p["text"],
                 font=("Segoe UI", 10)).pack(anchor="w", padx=14)
        days = days_since(d.get("last_donation", ""))
        eligible = days >= 90
        elig_text = "✅ Eligible" if eligible else f"⏳ Cooldown ({90 - days} days left)"
        elig_color = p["success"] if eligible else p["warning"]
        info = tk.Frame(card, bg=p["card"])
        info.pack(fill="x", padx=14, pady=(2, 10))
        tk.Label(info, text=f"⭐ {stars(d['reliability'])} ({d['reliability']})",
                 bg=p["card"], fg="#F59E0B",
                 font=("Segoe UI", 10, "bold")).pack(side="left")
        tk.Label(info, text=f"     ⏰ {d['slot']}",
                 bg=p["card"], fg=p["muted"],
                 font=("Segoe UI", 10)).pack(side="left")
        tk.Label(info, text=f"     {elig_text}",
                 bg=p["card"], fg=elig_color,
                 font=("Segoe UI", 10, "bold")).pack(side="left")
