#!/usr/bin/env python3
"""IT TEAM AI — Giriş noktası"""
import argparse, json
from pathlib import Path
import ui.chat_tab
from ui.app import YoldasApp

def load_config(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["child", "elder"], default="child")
    ap.add_argument("--config", default="config.json")
    args = ap.parse_args()
    cfg = load_config(Path(__file__).parent / args.config)
    app = YoldasApp(cfg)
    if args.mode == "elder":
        app.chat_tab.mode.set("elder")
        app.chat_tab._apply_mode("elder")
    app.mainloop()

if __name__ == "__main__":
    main()
