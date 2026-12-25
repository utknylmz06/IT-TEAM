"""IT TEAM AI — İlk giriş sihirbazı (isim max 11, yaş 6-18, e-posta opsiyonel)"""
import tkinter as tk
from tkinter import messagebox
from core.user_profile import UserProfile

MAX_NAME_LEN = 11
MIN_AGE = 6
MAX_AGE = 18

class SetupWizard(tk.Toplevel):
    """İlk açılışta kullanıcı bilgilerini sorar."""
    def __init__(self, parent):
        super().__init__(parent)
        self.title("IT TEAM AI — Hoş Geldin")
        self.geometry("480x560")
        self.configure(bg="#0f172a")
        self.resizable(False, False)
        self.result = None
        self._build_ui()
        self.grab_set()

    def _build_ui(self):
        # Başlık
        tk.Label(self, text="🤖 IT TEAM AI", bg="#0f172a", fg="#38bdf8",
                 font=("Segoe UI", 22, "bold")).pack(pady=(30, 8))
        tk.Label(self, text="Hoş geldin! Seni tanıyalım.", bg="#0f172a", fg="#94a3b8",
                 font=("Segoe UI", 11)).pack(pady=(0, 24))

        form = tk.Frame(self, bg="#0f172a")
        form.pack(fill="x", padx=40)

        # ─── İsim (max 11 karakter) ───
        tk.Label(form, text="Adın nedir?", bg="#0f172a", fg="#e5e7eb",
                 font=("Segoe UI", 11, "bold"), anchor="w").pack(fill="x", pady=(8, 4))
        self.name_entry = tk.Entry(form, font=("Segoe UI", 12), bg="#1e293b",
                                    fg="white", insertbackground="white",
                                    relief="flat", bd=0)
        self.name_entry.pack(fill="x", ipady=8)
        self.name_entry.focus()

        # Karakter sayacı
        self.name_counter = tk.Label(form, text=f"0/{MAX_NAME_LEN} karakter",
                                      bg="#0f172a", fg="#64748b",
                                      font=("Segoe UI", 9), anchor="w")
        self.name_counter.pack(fill="x", pady=(2, 0))
        self.name_entry.bind("<KeyRelease>", self._update_name_counter)
        # Max 11 karakter zorla
        vcmd = (self.register(self._limit_name), "%P")
        self.name_entry.config(validate="key", validatecommand=vcmd)

        # ─── Yaş (6-18) ───
        tk.Label(form, text="Yaşın kaç?", bg="#0f172a", fg="#e5e7eb",
                 font=("Segoe UI", 11, "bold"), anchor="w").pack(fill="x", pady=(16, 4))
        self.age_entry = tk.Entry(form, font=("Segoe UI", 12), bg="#1e293b",
                                   fg="white", insertbackground="white",
                                   relief="flat", bd=0)
        self.age_entry.pack(fill="x", ipady=8)
        tk.Label(form, text=f"({MIN_AGE}-{MAX_AGE} arası)",
                 bg="#0f172a", fg="#64748b",
                 font=("Segoe UI", 9), anchor="w").pack(fill="x", pady=(2, 0))

        # ─── Ebeveyn e-posta (opsiyonel) ───
        tk.Label(form, text="Ebeveynin e-postası (isteğe bağlı)", bg="#0f172a",
                 fg="#e5e7eb", font=("Segoe UI", 11, "bold"),
                 anchor="w").pack(fill="x", pady=(16, 4))
        self.email_entry = tk.Entry(form, font=("Segoe UI", 12), bg="#1e293b",
                                     fg="white", insertbackground="white",
                                     relief="flat", bd=0)
        self.email_entry.pack(fill="x", ipady=8)
        tk.Label(form, text="Boş bırakabilirsin. Girersen her gün 23:00'da rapor gider.",
                 bg="#0f172a", fg="#64748b",
                 font=("Segoe UI", 9), anchor="w").pack(fill="x", pady=(2, 0))

        # Bilgilendirme
        info = tk.Frame(self, bg="#1e293b", pady=12, padx=16)
        info.pack(fill="x", padx=40, pady=24)
        tk.Label(info, text="🔒 Gizliliğin bizim için önemli",
                 bg="#1e293b", fg="#38bdf8",
                 font=("Segoe UI", 10, "bold"), anchor="w").pack(fill="x")
        tk.Label(info, text="Bilgilerin sadece bu cihazda saklanır. Kimseyle paylaşılmaz.",
                 bg="#1e293b", fg="#94a3b8",
                 font=("Segoe UI", 9), anchor="w", wraplength=380,
                 justify="left").pack(fill="x", pady=(2, 0))

        # ─── Devam Et butonu ───
        btn = tk.Button(self, text="Devam Et →", command=self._submit,
                        bg="#38bdf8", fg="#0f172a",
                        font=("Segoe UI", 12, "bold"),
                        relief="flat", padx=20, pady=12, cursor="hand2")
        btn.pack(pady=10)
        self.name_entry.bind("<Return>", lambda e: self.age_entry.focus())
        self.age_entry.bind("<Return>", lambda e: self.email_entry.focus())
        self.email_entry.bind("<Return>", lambda e: self._submit())

    # ─── Yardımcı: isim karakter limiti ───
    def _limit_name(self, new_value: str) -> bool:
        """11 karakterden uzun yazılmasını engelle."""
        return len(new_value) <= MAX_NAME_LEN

    def _update_name_counter(self, e=None):
        n = len(self.name_entry.get())
        color = "#ef4444" if n >= MAX_NAME_LEN else "#64748b"
        self.name_counter.config(text=f"{n}/{MAX_NAME_LEN} karakter", fg=color)

    # ─── Gönder ───
    def _submit(self):
        name = self.name_entry.get().strip()
        age_str = self.age_entry.get().strip()
        email = self.email_entry.get().strip()

        # İsim kontrolü
        if not name:
            messagebox.showwarning("Eksik", "Adını yazmalısın. 😊")
            self.name_entry.focus()
            return
        if len(name) > MAX_NAME_LEN:
            messagebox.showwarning("İsim",
                f"İsim en fazla {MAX_NAME_LEN} karakter olabilir. "
                f"(Şu an: {len(name)})")
            self.name_entry.focus()
            return

        # Yaş kontrolü (ZORUNLU, 6-18)
        if not age_str:
            messagebox.showwarning("Yaş", "Yaşını yazmalısın. 😊")
            self.age_entry.focus()
            return
        try:
            age = int(age_str)
        except ValueError:
            messagebox.showwarning("Yaş", "Yaş bir sayı olmalı.")
            self.age_entry.focus()
            return
        if age < MIN_AGE or age > MAX_AGE:
            messagebox.showwarning("Yaş",
                f"Yaş {MIN_AGE} ile {MAX_AGE} arasında olmalı. "
                f"(Girdiğin: {age})")
            self.age_entry.focus()
            return

        # E-posta kontrolü (opsiyonel)
        if email and "@" not in email:
            messagebox.showwarning("E-posta", "Geçerli bir e-posta gir ya da boş bırak.")
            self.email_entry.focus()
            return

        self.result = {"name": name, "age": age, "parent_email": email or None}
        self.destroy()
