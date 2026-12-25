"""IT TEAM AI - Giris ekrani"""
import tkinter as tk
from tkinter import messagebox
from core.auth import send_code, verify_code, set_password, login, has_password

BG = "#0f172a"; PANEL = "#1e293b"; ACCENT = "#38bdf8"

class LoginDialog(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("IT TEAM AI - Giris")
        self.geometry("420x560")
        self.configure(bg=BG)
        self.resizable(False, False)
        self.result = None
        self.grab_set()
        self._build_role_screen()

    def _build_role_screen(self):
        for w in self.winfo_children():
            w.destroy()
        tk.Label(self, text="🤖 IT TEAM AI", bg=BG, fg=ACCENT,
                 font=("Segoe UI", 22, "bold")).pack(pady=(30, 8))
        tk.Label(self, text="Kimsin?", bg=BG, fg="#94a3b8",
                 font=("Segoe UI", 11)).pack(pady=(0, 30))
        tk.Button(self, text="🧒  Çocuğum", command=lambda: self._choose("child"),
                  bg=ACCENT, fg="#0f172a", font=("Segoe UI", 14, "bold"),
                  relief="flat", padx=40, pady=20, cursor="hand2").pack(pady=10)
        tk.Button(self, text="👨‍👩‍👧  Ebeveynim", command=lambda: self._choose("parent"),
                  bg="#8b5cf6", fg="white", font=("Segoe UI", 14, "bold"),
                  relief="flat", padx=40, pady=20, cursor="hand2").pack(pady=10)
        tk.Button(self, text="Iptal", command=self.destroy,
                  bg=BG, fg="#94a3b8", font=("Segoe UI", 9),
                  relief="flat").pack(pady=20)

    def _choose(self, role):
        if role == "child":
            self.result = ("child", None)
            self.destroy()
        else:
            self._build_parent_email()

    def _clear(self):
        for w in self.winfo_children():
            w.destroy()

    def _build_parent_email(self):
        self._clear()
        tk.Label(self, text="👨‍👩‍👧 Ebeveyn Girisi", bg=BG, fg="#8b5cf6",
                 font=("Segoe UI", 18, "bold")).pack(pady=(30, 20))
        tk.Label(self, text="E-posta:", bg=BG, fg="#e5e7eb",
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=40)
        self.email_entry = tk.Entry(self, font=("Segoe UI", 12), bg=PANEL,
                                     fg="white", insertbackground="white",
                                     relief="flat", bd=0)
        self.email_entry.pack(fill="x", padx=40, pady=(4, 16), ipady=8)
        self.email_entry.insert(0, "ornek@gmail.com")
        self.email_entry.bind("<FocusIn>", lambda e: self._clear_placeholder())
        self._placeholder_active = True
        tk.Button(self, text="Devam", command=self._submit_email,
                  bg=ACCENT, fg="#0f172a", font=("Segoe UI", 12, "bold"),
                  relief="flat", padx=20, pady=12, cursor="hand2").pack(pady=20)
        tk.Button(self, text="Geri", command=self._build_role_screen,
                  bg=BG, fg="#94a3b8", font=("Segoe UI", 9),
                  relief="flat").pack()

    def _submit_email(self):
        email = self.email_entry.get().strip()
        if email == "ornek@gmail.com":
            email = ""
        if "@" not in email or "." not in email.split("@")[-1]:
            messagebox.showwarning("Hata", "Gecerli bir e-posta gir.")
            return
        self.email = email
        if has_password(email):
            self._build_password_login()
        else:
            ok, msg = send_code(email)
            if not ok:
                messagebox.showerror("Hata", msg)
                return
            messagebox.showinfo("Kod Gonderildi",
                "Kod " + email + " adresine gonderildi.\n\nConsole modundaysa terminale bak.")
            self._build_code_input()

    def _build_code_input(self):
        self._clear()
        tk.Label(self, text="Dogrulama Kodu", bg=BG, fg=ACCENT,
                 font=("Segoe UI", 18, "bold")).pack(pady=(30, 20))
        tk.Label(self, text="E-posta: " + self.email, bg=BG, fg="#94a3b8",
                 font=("Segoe UI", 9)).pack(pady=(0, 16))
        self.code_entry = tk.Entry(self, font=("Segoe UI", 16), bg=PANEL,
                                    fg="white", insertbackground="white",
                                    relief="flat", bd=0, justify="center")
        self.code_entry.pack(fill="x", padx=40, pady=(4, 16), ipady=12)
        self.code_entry.focus()
        tk.Button(self, text="Kodu Dogrula", command=self._submit_code,
                  bg=ACCENT, fg="#0f172a", font=("Segoe UI", 12, "bold"),
                  relief="flat", padx=20, pady=12, cursor="hand2").pack(pady=10)
        tk.Button(self, text="Geri", command=self._build_parent_email,
                  bg=BG, fg="#94a3b8", font=("Segoe UI", 9),
                  relief="flat").pack()

    def _submit_code(self):
        code = self.code_entry.get().strip()
        ok, msg = verify_code(self.email, code)
        if not ok:
            messagebox.showerror("Hata", msg)
            return
        self._build_password_set()

    def _build_password_set(self):
        self._clear()
        tk.Label(self, text="Yeni Sifre Belirle", bg=BG, fg=ACCENT,
                 font=("Segoe UI", 18, "bold")).pack(pady=(30, 20))
        tk.Label(self, text="Sifre (en az 4 karakter):", bg=BG, fg="#e5e7eb",
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=40)
        self.pw_entry = tk.Entry(self, font=("Segoe UI", 12), bg=PANEL,
                                  fg="white", insertbackground="white",
                                  relief="flat", bd=0, show="•")
        self.pw_entry.pack(fill="x", padx=40, pady=(4, 12), ipady=8)
        tk.Label(self, text="Sifreyi Tekrar Gir:", bg=BG, fg="#e5e7eb",
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=40)
        self.pw2_entry = tk.Entry(self, font=("Segoe UI", 12), bg=PANEL,
                                   fg="white", insertbackground="white",
                                   relief="flat", bd=0, show="•")
        self.pw2_entry.pack(fill="x", padx=40, pady=(4, 16), ipady=8)
        tk.Button(self, text="Sifreyi Kaydet", command=self._save_password,
                  bg=ACCENT, fg="#0f172a", font=("Segoe UI", 12, "bold"),
                  relief="flat", padx=20, pady=12, cursor="hand2").pack(pady=20)

    def _save_password(self):
        pw = self.pw_entry.get()
        pw2 = self.pw2_entry.get()
        if pw != pw2:
            messagebox.showerror("Hata", "Sifreler eslesmiyor.")
            return
        ok, msg = set_password(self.email, pw)
        if not ok:
            messagebox.showerror("Hata", msg)
            return
        self.result = ("parent", self.email)
        self.destroy()

    def _build_password_login(self):
        self._clear()
        tk.Label(self, text="Sifre Girisi", bg=BG, fg=ACCENT,
                 font=("Segoe UI", 18, "bold")).pack(pady=(30, 20))
        tk.Label(self, text="E-posta: " + self.email, bg=BG, fg="#94a3b8",
                 font=("Segoe UI", 9)).pack(pady=(0, 16))
        self.pw_entry = tk.Entry(self, font=("Segoe UI", 12), bg=PANEL,
                                  fg="white", insertbackground="white",
                                  relief="flat", bd=0, show="•")
        self.pw_entry.pack(fill="x", padx=40, pady=(4, 16), ipady=8)
        self.pw_entry.focus()
        tk.Button(self, text="Giris Yap", command=self._do_login,
                  bg=ACCENT, fg="#0f172a", font=("Segoe UI", 12, "bold"),
                  relief="flat", padx=20, pady=12, cursor="hand2").pack(pady=10)
        tk.Button(self, text="Sifremi Unuttum", command=self._forgot_password,
                  bg=BG, fg="#94a3b8", font=("Segoe UI", 9),
                  relief="flat").pack(pady=4)
        tk.Button(self, text="Geri", command=self._build_parent_email,
                  bg=BG, fg="#94a3b8", font=("Segoe UI", 9),
                  relief="flat").pack()

    def _do_login(self):
        pw = self.pw_entry.get()
        ok, msg = login(self.email, pw)
        if not ok:
            messagebox.showerror("Hata", msg)
            return
        self.result = ("parent", self.email)
        self.destroy()

    def _forgot_password(self):
        ok, msg = send_code(self.email)
        if not ok:
            messagebox.showerror("Hata", msg)
            return
        messagebox.showinfo("Kod Gonderildi", "Kod gonderildi. Terminale bak.")
        self._build_code_input()
