from __future__ import annotations
from ui.icon_util import set_app_icon
"""Giris ekrani"""
import tkinter as tk
from tkinter import messagebox
from core import auth
from ui.animate import fade_in

BG, PANEL, ACCENT = "#0f172a", "#1e293b", "#38bdf8"

class LoginDialog(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        set_app_icon(self)
        self.result = None
        self.title("IT TEAM AI - Giris")
        self.geometry("420x480")
        self.configure(bg=BG)
        self._roles()
        fade_in(self)
        self.wait_visibility()
        self.grab_set()

    def _clear(self, title):
        for w in self.winfo_children():
            w.destroy()
        tk.Label(self, text=title, bg=BG, fg=ACCENT,
                 font=("Segoe UI", 16, "bold")).pack(pady=20)

    def _button(self, text, command):
        tk.Button(self, text=text, command=command, bg=PANEL, fg="black" if self.tk.call("tk", "windowingsystem") == "aqua" else "white",
                  font=("Segoe UI", 12), pady=6).pack(fill="x", padx=40, pady=5)

    def _entry(self, label):
        tk.Label(self, text=label, bg=BG, fg="white").pack()
        e = tk.Entry(self, show="*", font=("Segoe UI", 12))
        e.pack(fill="x", padx=40, pady=(2, 10))
        return e

    def _done(self, role):
        self.result = (role, None)
        self.destroy()

    def _roles(self):
        self._clear("Kim giris yapiyor?")
        self._button("Cocugum", lambda: self._done("child"))
        self._button("Ebeveynim", self._parent)
        self._button("Iptal", self.destroy)

    def _parent(self):
        if not auth.has_password():
            return self._new_password()
        self._clear("Ebeveyn Girisi")
        pw = self._entry("Sifre")
        pw.focus()

        def go():
            if auth.check(pw.get()):
                self._done("parent")
            else:
                messagebox.showerror("Hata", "Sifre yanlis.", parent=self)

        self._button("Giris", go)
        self._button("Sifremi unuttum", self._forgot)
        self._button("Geri", self._roles)

    def _forgot(self):
        self._clear("Yedek Sifre")
        backup = self._entry("Yedek sifren")

        def go():
            if auth.check(backup.get(), "backup"):
                self._new_password()
            else:
                messagebox.showerror("Hata", "Yedek sifre yanlis.", parent=self)

        self._button("Devam", go)
        self._button("Geri", self._parent)

    def _new_password(self):
        self._clear("Sifre Belirle")
        pw = self._entry("Sifre")
        pw2 = self._entry("Sifre (tekrar)")
        backup = self._entry("Yedek sifre (unutursan lazim)")

        def save():
            if pw.get() != pw2.get():
                ok, msg = False, "Sifreler ayni degil."
            else:
                ok, msg = auth.set_passwords(pw.get(), backup.get())
            if ok:
                self._done("parent")
            else:
                messagebox.showerror("Hata", msg, parent=self)

        self._button("Kaydet", save)
        self._button("Geri", self._roles)
