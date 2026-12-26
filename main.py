#!/usr/bin/env python3
"""IT TEAM AI — Giriş noktası"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path

# Paketli surumde kayitlar hep ayni klasorde kalsin
if getattr(sys, "frozen", False):
    import os
    home = Path.home() / ".itteam"
    home.mkdir(exist_ok=True)
    os.chdir(home)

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

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["child", "elder"], default="child")
    ap.add_argument("--config", default="config.json")
    args = ap.parse_args()

    import ui.chat_tab
    from ui.app import YoldasApp

    cfg = load_config(resolve_config_path(args.config))
    app = YoldasApp(cfg)
    if args.mode == "elder":
        app.chat_tab.mode.set("elder")
        app.chat_tab._apply_mode("elder")
    app.mainloop()

if __name__ == "__main__":
    main()
