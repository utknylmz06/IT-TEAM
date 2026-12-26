#!/usr/bin/env python3
"""IT TEAM AI — Giriş noktası"""
import argparse, json, sys, tkinter as tk
from pathlib import Path

def resolve_config_path(cfg_arg: str) -> Path:
    p = Path(cfg_arg)
    if p.is_absolute() and p.exists():
        return p

    candidates = []
    if getattr(sys, "frozen", False):
        exe_dir = Path(sys.executable).resolve().parent
        candidates.append(exe_dir / p.name)
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            candidates.append(Path(meipass) / p)
            candidates.append(Path(meipass) / p.name)
    else:
        candidates.append(Path(__file__).resolve().parent / p)

    candidates.append(Path.cwd() / p)
    for c in candidates:
        if c.exists():
            return c
    return candidates[0]

def load_config(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))

def show_splash():
    try:
        splash = tk.Tk()
        splash.title("IT TEAM AI")
        splash.overrideredirect(True)
        w, h = 380, 160
        x = (splash.winfo_screenwidth() - w) // 2
        y = (splash.winfo_screenheight() - h) // 2
        splash.geometry(f"{w}x{h}+{x}+{y}")
        splash.configure(bg="#1e293b")

        tk.Label(
            splash, text="IT TEAM AI", font=("Arial", 20, "bold"),
            fg="#38bdf8", bg="#1e293b"
        ).pack(pady=(35, 8))
        tk.Label(
            splash, text="Başlatılıyor, lütfen bekleyin...",
            font=("Arial", 11), fg="#e2e8f0", bg="#1e293b"
        ).pack()
        splash.update_idletasks()
        splash.update()
        return splash
    except Exception:
        return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["child", "elder"], default="child")
    ap.add_argument("--config", default="config.json")
    args = ap.parse_args()

    splash = show_splash()

    try:
        import ui.chat_tab
        from ui.app import YoldasApp

        cfg = load_config(resolve_config_path(args.config))
        app = YoldasApp(cfg)
        if args.mode == "elder":
            app.chat_tab.mode.set("elder")
            app.chat_tab._apply_mode("elder")
    finally:
        if splash is not None:
            try:
                splash.destroy()
            except Exception:
                pass

    app.mainloop()

if __name__ == "__main__":
    main()
