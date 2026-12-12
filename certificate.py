import tkinter as tk
from tkinter import ttk
from database import add_certificate

class CertificatePage(tk.Frame):
    def __init__(self, master):
        super().__init__(master)

        tk.Label(
            self,
            text="Donor Certificates",
            font=("Arial", 18, "bold")
        ).pack(pady=20)

        tk.Label(
            self,
            text="Donor ID"
        ).pack()

        self.donor_id = tk.Entry(self)
        self.donor_id.pack(pady=10)

        ttk.Button(
            self,
            text="Generate Certificate",
            command=self.generate_certificate
        ).pack(pady=20)

    def generate_certificate(self):
        print("BUTTON CLICKED")

        donor = int(self.donor_id.get())
        print("DONOR ID =", donor)

        add_certificate(
            donor,
            "2025-06-15",
            "Issued"
        )
        print("CERTIFICATE INSERTED")

        tk.messagebox.showinfo(
            "Success",
            "Certificate Generated Successfully!"
        )