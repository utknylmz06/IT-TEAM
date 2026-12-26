from __future__ import annotations
from ui.icon_util import set_app_icon
"""Ilk acilis: isim ve yas"""
import tkinter as tk
from tkinter import messagebox

class SetupWizard(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        set_app_icon(self)
        self.result = None
        self.title("Hos geldin")
        self.geometry("380x260")
        self.configure(bg="#0f172a")
        self.name = self._entry("Adin ne?")
        self.age = self._entry("Kac yasindasin?")
        tk.Button(self, text="Basla", command=self._save).pack(pady=10)
        self.wait_visibility()
        self.grab_set()
        self.name.focus()

    def _entry(self, label):
        tk.Label(self, text=label, bg="#0f172a", fg="white",
                 font=("Segoe UI", 12)).pack(pady=(12, 2))
        e = tk.Entry(self, font=("Segoe UI", 12))
        e.pack(padx=40, fill="x")
        return e

    def _save(self):
        name, age = self.name.get().strip(), self.age.get().strip()
        if not name or not age.isdecimal() or not 3 <= int(age) <= 99:
            messagebox.showerror("Hata", "Ismini ve yasini dogru yaz.", parent=self)
            return
        self.result = {"name": name, "age": int(age), "parent_email": None}
        self.destroy()
