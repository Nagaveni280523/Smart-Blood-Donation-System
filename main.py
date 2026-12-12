"""
main.py
-------
Smart Blood Donation & Emergency Management System
Entry point: builds the main window, sidebar navigation, header,
emergency banner, real-time clock, stats cards, and screen routing.

Run:
    python main.py

Requires:
    pip install matplotlib
"""

import tkinter as tk
from tkinter import ttk
from datetime import datetime

from utils import setup_styles, palette, stats, DARK_MODE
from alerts import emergency_banner, confirm, info
from donor_registration import DonorRegistrationPage
from blood_request import BloodRequestPage
from donor_search import DonorSearchPage
from analytics_dashboard import AnalyticsDashboard
from admin_panel import AdminPanel
from certificate import CertificatePage


APP_TITLE = "🩸 Smart Blood Donation & Emergency Management System"


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1280x780")
        self.minsize(1080, 680)
        self.configure(bg=palette()["bg"])
        setup_styles(self)

        self._build_layout()
        self.show_home()
        self._tick_clock()

    # ---------- layout ----------
    def _build_layout(self):
        p = palette()

        # Sidebar
        self.sidebar = tk.Frame(self, bg=p["primary_dark"], width=230)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        tk.Label(self.sidebar, text="🩸 BloodCare+",
                 bg=p["primary_dark"], fg="white",
                 font=("Segoe UI", 18, "bold")).pack(pady=(22, 6))
        tk.Label(self.sidebar, text="Emergency Mgmt System",
                 bg=p["primary_dark"], fg="#FECACA",
                 font=("Segoe UI", 9)).pack(pady=(0, 18))

        nav_items = [
            ("🏠  Home", self.show_home),
            ("👤  Register Donor", self.show_register),
            ("🚨  Request Blood", self.show_request),
            ("🔍  Search Donor", self.show_search),
            ("📊  Analytics", self.show_analytics),
            ("🏆 Certificates", self.show_certificate),
            ("👨‍💼  Admin Panel", self.show_admin),
            ("⚠  Fake Request Panel", self.show_fake),
        ]
        for text, cmd in nav_items:
            ttk.Button(self.sidebar, text=text, style="Sidebar.TButton",
                       command=cmd).pack(fill="x", pady=1, padx=0)

        tk.Frame(self.sidebar, bg=p["primary_dark"]).pack(fill="y", expand=True)

        ttk.Button(self.sidebar, text="🌙  Toggle Dark Mode",
                   style="Sidebar.TButton",
                   command=self.toggle_dark).pack(fill="x", pady=1)
        ttk.Button(self.sidebar, text="🚪  Exit",
                   style="Sidebar.TButton",
                   command=self.quit_app).pack(fill="x", pady=(1, 14))

        # Right side container
        self.main = tk.Frame(self, bg=p["bg"])
        self.main.pack(side="right", fill="both", expand=True)

        # Top header
        self.topbar = tk.Frame(self.main, bg=p["card"], height=56,
                               highlightbackground=p["border"], highlightthickness=1)
        self.topbar.pack(fill="x")
        self.topbar.pack_propagate(False)

        tk.Label(self.topbar, text="Smart Blood Donation Dashboard",
                 bg=p["card"], fg=p["text"],
                 font=("Segoe UI", 13, "bold")).pack(side="left", padx=20)
        self.clock_var = tk.StringVar(value="")
        tk.Label(self.topbar, textvariable=self.clock_var,
                 bg=p["card"], fg=p["primary"],
                 font=("Segoe UI", 11, "bold")).pack(side="right", padx=20)

        # Flashing emergency banner under top bar
        self.banner = emergency_banner(self.main)
        self.banner.pack(fill="x")

        # Body container where pages mount
        self.body = tk.Frame(self.main, bg=p["bg"])
        self.body.pack(fill="both", expand=True)

    # ---------- routing ----------
    def _clear_body(self):
        for c in self.body.winfo_children():
            c.destroy()

    def show_home(self):
        self._clear_body()
        HomeDashboard(self.body, self).pack(fill="both", expand=True)

    def show_register(self):
        self._clear_body()
        DonorRegistrationPage(self.body).pack(fill="both", expand=True)

    def show_request(self):
        self._clear_body()
        BloodRequestPage(self.body).pack(fill="both", expand=True)

    def show_search(self):
        self._clear_body()
        DonorSearchPage(self.body).pack(fill="both", expand=True)

    def show_analytics(self):
        self._clear_body()
        AnalyticsDashboard(self.body).pack(fill="both", expand=True)

    def show_admin(self):
        self._clear_body()
        AdminPanel(self.body).pack(fill="both", expand=True)

    def show_certificate(self):
        self._clear_body()
        CertificatePage(self.body).pack(
            fill="both",
            expand=True)

    def show_fake(self):
        # Fake Request panel is a focused view on Admin tab
        self.show_admin()
        info("Fake Request Panel",
             "Scroll to the 'Emergency Queue' tab to see the suspicious activity panel.")

    # ---------- extras ----------
    def _tick_clock(self):
        self.clock_var.set("🕒  " + datetime.now().strftime("%a, %d %b %Y  •  %I:%M:%S %p"))
        self.after(1000, self._tick_clock)

    def toggle_dark(self):
        DARK_MODE["enabled"] = not DARK_MODE["enabled"]
        setup_styles(self)
        self.configure(bg=palette()["bg"])
        # rebuild everything to apply new palette
        for w in self.winfo_children(): w.destroy()
        self._build_layout()
        self.show_home()

    def quit_app(self):
        if confirm("Exit", "Are you sure you want to exit BloodCare+?"):
            self.destroy()


# ----------------------------------------------------------------------
# Home dashboard widget — kept here to keep main.py self-contained.
# ----------------------------------------------------------------------
class HomeDashboard(ttk.Frame):
    def __init__(self, master, app):
        super().__init__(master, style="TFrame")
        self.app = app
        self._build()

    def _build(self):
        p = palette()

        # Welcome
        welcome = tk.Frame(self, bg=p["bg"])
        welcome.pack(fill="x", padx=30, pady=(24, 8))
        tk.Label(welcome, text="Welcome back, Admin 👋",
                 bg=p["bg"], fg=p["text"],
                 font=("Segoe UI", 22, "bold")).pack(anchor="w")
        tk.Label(welcome,
                 text="Manage donors, handle emergencies, and save lives — all in one place.",
                 bg=p["bg"], fg=p["muted"],
                 font=("Segoe UI", 11)).pack(anchor="w")

        # Stats cards
        s = stats()
        cards = tk.Frame(self, bg=p["bg"])
        cards.pack(fill="x", padx=30, pady=18)
        for label, val, color, icon in [
            ("Total Donors", s["donors"], p["primary"], "🩸"),
            ("Emergency Requests", s["emergencies"], p["danger"], "🚨"),
            ("Rare Blood Requests", s["rare"], p["warning"], "⚠"),
            ("Available Donors", s["available"], p["success"], "✅"),
        ]:
            self._stat_card(cards, icon, label, val, color)

        # Quick actions
        tk.Label(self, text="Quick Actions", bg=p["bg"], fg=p["text"],
                 font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=30, pady=(12, 8))

        actions = tk.Frame(self, bg=p["bg"])
        actions.pack(fill="x", padx=30, pady=4)

        buttons = [
            ("👤  Register Donor", self.app.show_register, "Primary.TButton"),
            ("🚨  Request Blood", self.app.show_request, "Danger.TButton"),
            ("🔍  Search Donor", self.app.show_search, "Ghost.TButton"),
            ("📊  Analytics Dashboard", self.app.show_analytics, "Ghost.TButton"),
            ("👨‍💼  Admin Panel", self.app.show_admin, "Ghost.TButton"),
            ("🚪  Exit", self.app.quit_app, "Ghost.TButton"),
        ]
        for i, (txt, cmd, style) in enumerate(buttons):
            b = ttk.Button(actions, text=txt, style=style, command=cmd)
            b.grid(row=i // 3, column=i % 3, padx=8, pady=8, sticky="we")
            actions.columnconfigure(i % 3, weight=1)

        # Tip card
        tip = tk.Frame(self, bg=p["card"], highlightbackground=p["border"],
                       highlightthickness=1)
        tip.pack(fill="x", padx=30, pady=20)
        tk.Label(tip, text="💡  Did you know?",
                 bg=p["card"], fg=p["primary"],
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=16, pady=(12, 0))
        tk.Label(tip,
                 text="A single blood donation can save up to 3 lives. "
                      "Encourage healthy donors to register and donate every 90 days.",
                 bg=p["card"], fg=p["text"], wraplength=900, justify="left",
                 font=("Segoe UI", 10)).pack(anchor="w", padx=16, pady=(2, 14))

    def _stat_card(self, parent, icon, label, val, color):
        p = palette()
        card = tk.Frame(parent, bg=p["card"],
                        highlightbackground=p["border"], highlightthickness=1)
        card.pack(side="left", fill="both", expand=True, padx=6, ipady=4)
        tk.Label(card, text=icon, bg=p["card"], fg=color,
                 font=("Segoe UI", 22)).pack(anchor="w", padx=16, pady=(12, 0))
        tk.Label(card, text=str(val), bg=p["card"], fg=color,
                 font=("Segoe UI", 26, "bold")).pack(anchor="w", padx=16)
        tk.Label(card, text=label, bg=p["card"], fg=p["muted"],
                 font=("Segoe UI", 10)).pack(anchor="w", padx=16, pady=(0, 14))


if __name__ == "__main__":
    App().mainloop()
