from __future__ import annotations
from ui.icon_util import set_app_icon
"""IT TEAM AI - Ana pencere (giris + sadece Sohbet + cikis)"""
import tkinter as tk
from tkinter import messagebox
from core.engine import YoldasEngine
from core.user_profile import UserProfile
from core.email_notifier import EmailNotifier
from ui.login_dialog import LoginDialog
from ui.chat_tab import ChatTab
from ui.animate import fade_in, AccentBar


class YoldasApp(tk.Tk):
    def __init__(self, cfg):
        super().__init__()
        set_app_icon(self)
        self.cfg = cfg
        self.title(cfg["app"]["title"])
        self.geometry(str(cfg["app"]["width"]) + "x" + str(cfg["app"]["height"]))
        self.configure(bg="#0f172a")
        self.withdraw()

        self.engine = YoldasEngine(cfg)
        self.profile = UserProfile()
        self.notifier = EmailNotifier(cfg)

        self.role = None
        self.parent_email = None
        self.chat_tab = None

        self._first_run_setup()

        try:
            self.notifier.start_scheduler()
        except Exception:
            pass

        if not self._do_login_and_build():
            return
        self.deiconify()
        fade_in(self)
        self.lift()
        self.focus_force()

    def _first_run_setup(self):
        import traceback
        if self.profile.exists():
            return
        try:
            from ui.setup_wizard import SetupWizard
            wizard = SetupWizard(self)
            self.wait_window(wizard)
            if wizard.result:
                self.profile.save(
                    name=wizard.result["name"],
                    age=wizard.result["age"],
                    parent_email=wizard.result["parent_email"],
                    notify_time="23:00"
                )
            else:
                self.profile.save(name="Misafir", age=12,
                                  parent_email=None, notify_time="23:00")
        except Exception:
            traceback.print_exc()
            try:
                self.profile.save(name="Misafir", age=12,
                                  parent_email=None, notify_time="23:00")
            except Exception:
                pass

    def _do_login_and_build(self):
        login = LoginDialog(self)
        self.wait_window(login)
        result = login.result
        if not result:
            self.destroy()
            return False
        self.role, self.parent_email = result

        if self.role == "parent" and self.parent_email:
            try:
                self.profile.update(parent_email=self.parent_email)
            except Exception:
                pass

        self._build_ui()
        return True

    def _build_ui(self):
        h = tk.Frame(self, bg="#1e293b", pady=8)
        h.pack(fill="x")
        AccentBar(self).pack(fill="x")

        if self.role == "parent":
            title = "IT TEAM AI - Ebeveyn"
        else:
            name = self.profile.get("name") or "Cocuk"
            title = "IT TEAM AI - " + name

        tk.Label(h, text=title, bg="#1e293b", fg="#38bdf8",
                 font=("Segoe UI", 16, "bold")).pack(side="left", padx=15)

        tk.Button(h, text="Cikis", command=self._logout,
                  bg="#dc2626", fg="black" if self.tk.call("tk", "windowingsystem") == "aqua" else "white",
                  font=("Segoe UI", 10, "bold"),
                  relief="flat", padx=15, pady=4,
                  cursor="hand2").pack(side="right", padx=15)

        self.cfg["_role"] = self.role
        self.chat_tab = ChatTab(self, self.engine, self.cfg)
        self.chat_tab.pack(fill="both", expand=True)

    def _logout(self):
        if not messagebox.askyesno("Cikis", "Hesaptan cikmak istiyor musun?"):
            return
        for w in self.winfo_children():
            w.destroy()
        self.chat_tab = None
        self.role = None
        self.parent_email = None
        self._do_login_and_build()

    def destroy(self):
        try:
            self.notifier.stop_scheduler()
        except Exception:
            pass
        super().destroy()
