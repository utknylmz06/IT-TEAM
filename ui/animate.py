"""Sade animasyonlar"""
import tkinter as tk

def fade_in(win, alpha=0.0):
    try:
        win.attributes("-alpha", min(alpha, 1.0))
        if alpha < 1.0:
            win.after(25, fade_in, win, alpha + 0.08)
    except tk.TclError:
        pass

class AccentBar(tk.Canvas):
    """Basligin altinda kayan isik"""
    def __init__(self, parent):
        super().__init__(parent, height=3, bg="#1e293b", highlightthickness=0)
        self.light = self.create_rectangle(0, 0, 0, 3, fill="#38bdf8", width=0)
        self.x = -160
        self.job = None
        self.bind("<Destroy>", lambda e: self.job and self.after_cancel(self.job))
        self._move()

    def _move(self):
        self.x += 6
        if self.x > self.winfo_width():
            self.x = -160
        self.coords(self.light, self.x, 0, self.x + 160, 3)
        self.job = self.after(40, self._move)
