"""
utils.py
--------
Shared helpers: color palette, ttk styling, dummy data store, and
small utility functions used across all screens.
"""

from datetime import datetime, timedelta
import random

# ---------- THEME / COLORS ----------
COLORS = {
    "primary":      "#E63946",   # blood red
    "primary_dark": "#B71C2B",
    "accent":       "#FF6B6B",
    "bg":           "#F7F8FA",   # soft gray
    "card":         "#FFFFFF",
    "text":         "#1F2937",
    "muted":        "#6B7280",
    "border":       "#E5E7EB",
    "success":      "#16A34A",
    "warning":      "#F59E0B",
    "danger":       "#DC2626",
    # dark mode
    "dark_bg":      "#0F172A",
    "dark_card":    "#1E293B",
    "dark_text":    "#F1F5F9",
    "dark_muted":   "#94A3B8",
}

DARK_MODE = {"enabled": False}


def palette():
    """Return active palette dict depending on dark mode."""
    if DARK_MODE["enabled"]:
        return {
            **COLORS,
            "bg": COLORS["dark_bg"],
            "card": COLORS["dark_card"],
            "text": COLORS["dark_text"],
            "muted": COLORS["dark_muted"],
            "border": "#334155",
        }
    return COLORS


def setup_styles(root):
    """Configure ttk styles for a modern look."""
    from tkinter import ttk
    p = palette()
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except Exception:
        pass

    style.configure("TFrame", background=p["bg"])
    style.configure("Card.TFrame", background=p["card"], relief="flat")
    style.configure("Sidebar.TFrame", background=p["primary_dark"])

    style.configure("TLabel", background=p["bg"], foreground=p["text"], font=("Segoe UI", 10))
    style.configure("Card.TLabel", background=p["card"], foreground=p["text"], font=("Segoe UI", 10))
    style.configure("Title.TLabel", background=p["bg"], foreground=p["text"],
                    font=("Segoe UI", 22, "bold"))
    style.configure("Subtitle.TLabel", background=p["bg"], foreground=p["muted"],
                    font=("Segoe UI", 11))
    style.configure("Header.TLabel", background=p["primary"], foreground="white",
                    font=("Segoe UI", 18, "bold"))
    style.configure("StatValue.TLabel", background=p["card"], foreground=p["primary"],
                    font=("Segoe UI", 26, "bold"))
    style.configure("StatLabel.TLabel", background=p["card"], foreground=p["muted"],
                    font=("Segoe UI", 10))

    # Buttons
    style.configure("Primary.TButton",
                    background=p["primary"], foreground="white",
                    font=("Segoe UI", 11, "bold"),
                    padding=(18, 10), borderwidth=0)
    style.map("Primary.TButton",
              background=[("active", p["primary_dark"])])

    style.configure("Ghost.TButton",
                    background=p["card"], foreground=p["primary"],
                    font=("Segoe UI", 10, "bold"),
                    padding=(14, 8), borderwidth=1)
    style.map("Ghost.TButton",
              background=[("active", p["bg"])])

    style.configure("Sidebar.TButton",
                    background=p["primary_dark"], foreground="white",
                    font=("Segoe UI", 11), borderwidth=0,
                    padding=(16, 12), anchor="w")
    style.map("Sidebar.TButton",
              background=[("active", p["primary"])])

    style.configure("Danger.TButton",
                    background=p["danger"], foreground="white",
                    font=("Segoe UI", 10, "bold"),
                    padding=(12, 8), borderwidth=0)
    style.map("Danger.TButton",
              background=[("active", "#991B1B")])

    style.configure("Success.TButton",
                    background=p["success"], foreground="white",
                    font=("Segoe UI", 10, "bold"),
                    padding=(12, 8), borderwidth=0)

    # Entry / combobox
    style.configure("TEntry", padding=8, fieldbackground=p["card"])
    style.configure("TCombobox", padding=6, fieldbackground=p["card"])

    # Progress
    style.configure("Red.Horizontal.TProgressbar",
                    background=p["primary"], troughcolor=p["border"])

    # Treeview
    style.configure("Treeview",
                    background=p["card"], fieldbackground=p["card"],
                    foreground=p["text"], rowheight=28,
                    font=("Segoe UI", 10), borderwidth=0)
    style.configure("Treeview.Heading",
                    background=p["primary"], foreground="white",
                    font=("Segoe UI", 10, "bold"), padding=6)
    style.map("Treeview", background=[("selected", p["accent"])])


# ---------- DUMMY DATA ----------
BLOOD_GROUPS = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
RARE_GROUPS = {"AB-", "O-", "B-", "A-"}
TIME_SLOTS = ["Morning (6AM-12PM)", "Afternoon (12PM-5PM)",
              "Evening (5PM-9PM)", "Night (9PM-12AM)", "Anytime"]
GENDERS = ["Male", "Female", "Other"]
PRIORITIES = ["Normal", "Urgent", "Critical"]

DONORS = [
    {"id": 1, "name": "Arjun Mehta", "age": 28, "gender": "Male",
     "blood_group": "O+", "weight": 72, "hb": 14.2, "phone": "9876543210",
     "location": "Mumbai - 400001", "last_donation": "2025-08-12",
     "slot": "Morning (6AM-12PM)", "reliability": 4.7, "available": True},
    {"id": 2, "name": "Priya Sharma", "age": 25, "gender": "Female",
     "blood_group": "AB-", "weight": 58, "hb": 13.1, "phone": "9123456780",
     "location": "Delhi - 110001", "last_donation": "2025-06-01",
     "slot": "Evening (5PM-9PM)", "reliability": 4.9, "available": True},
    {"id": 3, "name": "Rahul Verma", "age": 32, "gender": "Male",
     "blood_group": "B+", "weight": 80, "hb": 15.0, "phone": "9988776655",
     "location": "Bangalore - 560001", "last_donation": "2026-02-20",
     "slot": "Anytime", "reliability": 4.2, "available": True},
    {"id": 4, "name": "Sneha Iyer", "age": 30, "gender": "Female",
     "blood_group": "O-", "weight": 60, "hb": 12.5, "phone": "9012345678",
     "location": "Chennai - 600001", "last_donation": "2025-11-10",
     "slot": "Afternoon (12PM-5PM)", "reliability": 4.8, "available": True},
    {"id": 5, "name": "Karan Singh", "age": 27, "gender": "Male",
     "blood_group": "A+", "weight": 68, "hb": 13.8, "phone": "9876123456",
     "location": "Mumbai - 400003", "last_donation": "2025-09-22",
     "slot": "Morning (6AM-12PM)", "reliability": 3.9, "available": False},
    {"id": 6, "name": "Ananya Roy", "age": 24, "gender": "Female",
     "blood_group": "B-", "weight": 55, "hb": 12.9, "phone": "9001122334",
     "location": "Kolkata - 700001", "last_donation": "2025-07-15",
     "slot": "Night (9PM-12AM)", "reliability": 4.5, "available": True},
]

REQUESTS = [
    {"id": 101, "patient": "Mr. Rao", "blood_group": "O-", "units": 3,
     "hospital": "Apollo Hospital", "location": "Mumbai",
     "priority": "Critical", "fulfilled": 1, "requester": "user_a"},
    {"id": 102, "patient": "Mrs. Kapoor", "blood_group": "A+", "units": 2,
     "hospital": "Fortis", "location": "Delhi",
     "priority": "Urgent", "fulfilled": 2, "requester": "user_b"},
    {"id": 103, "patient": "Baby Aarav", "blood_group": "AB-", "units": 1,
     "hospital": "AIIMS", "location": "Delhi",
     "priority": "Critical", "fulfilled": 0, "requester": "user_c"},
    {"id": 104, "patient": "Mr. Khan", "blood_group": "B+", "units": 2,
     "hospital": "Manipal", "location": "Bangalore",
     "priority": "Normal", "fulfilled": 1, "requester": "user_a"},
]

# Track suspicious activity simulation
REQUEST_FREQUENCY = {"user_a": 6, "user_b": 1, "user_c": 2, "user_d": 9}


# ---------- HELPERS ----------
def days_since(date_str):
    try:
        d = datetime.strptime(date_str, "%Y-%m-%d")
        return (datetime.now() - d).days
    except Exception:
        return 9999


def next_eligible_date(last_donation_str):
    try:
        d = datetime.strptime(last_donation_str, "%Y-%m-%d")
        return (d + timedelta(days=90)).strftime("%Y-%m-%d")
    except Exception:
        return "N/A"


def compute_reliability(donor):
    """Simple weighted reliability score 1-5."""
    score = 3.0
    if donor.get("hb", 0) >= 13: score += 0.5
    if donor.get("weight", 0) >= 55: score += 0.4
    if donor.get("available"): score += 0.6
    if days_since(donor.get("last_donation", "")) > 120: score += 0.5
    return round(min(score + random.uniform(-0.1, 0.2), 5.0), 1)


def stars(score):
    full = int(round(score))
    return "★" * full + "☆" * (5 - full)


def stats():
    return {
        "donors": len(DONORS),
        "emergencies": sum(1 for r in REQUESTS if r["priority"] == "Critical"),
        "rare": sum(1 for r in REQUESTS if r["blood_group"] in RARE_GROUPS),
        "available": sum(1 for d in DONORS if d["available"]),
    }
