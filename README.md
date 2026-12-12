# 🩸 Smart Blood Donation & Emergency Management System

A modern, healthcare-themed **Python Tkinter** mini-project with a polished
dashboard UI, sidebar navigation, real-time clock, animated emergency banner,
and Matplotlib analytics — all running locally with dummy data (no backend).

## ✨ Features

- 🏠 Home dashboard with live stats cards & real-time clock
- 👤 Donor registration with eligibility + reliability score logic
- 🚨 Blood request with critical-priority banner & rare-group alerts
- 🔍 Smart donor search (group / location / time-slot / reliability filters)
- 📊 Analytics dashboard (bar / pie / line charts via Matplotlib)
- 👨‍💼 Admin panel with donor / request / emergency tables
- ⚠ Fake-request detection panel
- 🌙 Dark-mode toggle
- ⏰ Donation cooldown reminders (90-day rule)
- 📈 Multi-donor fulfillment progress bars

## 🚀 Run

```bash
pip install matplotlib
python main.py
```

Tkinter ships with Python on Windows/macOS. On Linux:
```bash
sudo apt install python3-tk
```

## 📁 Project Structure

```
main.py                  # entry point + home dashboard + sidebar
donor_registration.py    # Screen 2
blood_request.py         # Screen 3
donor_search.py          # Screen 4
analytics_dashboard.py   # Screen 6 (Matplotlib)
admin_panel.py           # Screen 7 (+ Fake Request panel)
alerts.py                # MessageBox helpers + flashing banner
utils.py                 # Theme, ttk styling, dummy data, helpers
```

All data is in-memory (`utils.DONORS`, `utils.REQUESTS`) — no DB required.
Perfect for engineering mini-project demos.
