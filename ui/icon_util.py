from pathlib import Path
import tkinter as tk

def set_app_icon(win):
    try:
        base = Path(__file__).resolve().parent.parent
        p = base / "assets" / "icon.png"
        if not p.exists():
            return
        img = tk.PhotoImage(file=str(p))
        win._app_icon = img
        win.iconphoto(True, img)
    except Exception:
        pass
