"""
alerts.py
---------
Small helpers for popup alerts and the animated emergency banner.
"""

import tkinter as tk
from tkinter import messagebox
from utils import palette


def info(title, msg):
    messagebox.showinfo(title, msg)


def warn(title, msg):
    messagebox.showwarning(title, msg)


def error(title, msg):
    messagebox.showerror(title, msg)


def confirm(title, msg):
    return messagebox.askyesno(title, msg)


class FlashingLabel(tk.Label):
    """Label whose background flashes between two colors — used for emergencies."""

    def __init__(self, master, text, **kwargs):
        p = palette()
        super().__init__(master, text=text, bg=p["primary"], fg="white",
                         font=("Segoe UI", 12, "bold"), padx=14, pady=8, **kwargs)
        self._on = True
        self._running = True
        self._flash()

    def _flash(self):
        if not self._running:
            return
        p = palette()
        self.configure(bg=p["primary"] if self._on else p["primary_dark"])
        self._on = not self._on
        self.after(600, self._flash)

    def stop(self):
        self._running = False


def emergency_banner(parent, text="🚨 EMERGENCY: Critical blood request active — Immediate donor needed!"):
    """Create a flashing emergency banner widget."""
    return FlashingLabel(parent, text=text)
