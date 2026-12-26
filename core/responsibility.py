"""IT TEAM AI — Sorumluluk modülü (görev, puan, seviye, seri)"""
from __future__ import annotations
import json
from datetime import date, datetime, timedelta
from pathlib import Path

class ResponsibilityTracker:
    def __init__(self, data_dir="data"):
        self.data_dir = Path(data_dir); self.data_dir.mkdir(exist_ok=True)
        self.file = self.data_dir / "responsibilities.json"
        self.load()

    def load(self):
        if self.file.exists():
            self.data = json.loads(self.file.read_text(encoding="utf-8"))
        else:
            self.data = {"tasks": [], "total_points": 0, "streak": 0,
                         "last_complete_date": None, "level": 1}
        self.save() if not self.file.exists() else None

    def save(self):
        self.file.write_text(json.dumps(self.data, ensure_ascii=False, indent=2),
                             encoding="utf-8")

    def add_task(self, title, points=10):
        t = {"id": f"t_{datetime.now().timestamp()}", "title": title,
             "done": False, "date": date.today().isoformat(), "points": points}
        self.data["tasks"].append(t); self.save(); return t

    def complete_task(self, task_id):
        for t in self.data["tasks"]:
            if t["id"] == task_id and not t["done"]:
                t["done"] = True
                t["done_date"] = date.today().isoformat()
                self.data["total_points"] += t["points"]
                self._update_streak(); self._update_level(); self.save()
                return t
        return None

    def _update_streak(self):
        today = date.today().isoformat()
        if self.data["last_complete_date"] != today:
            y = (date.today() - timedelta(days=1)).isoformat()
            self.data["streak"] = self.data["streak"] + 1 if self.data["last_complete_date"] == y else 1
            self.data["last_complete_date"] = today

    def _update_level(self):
        self.data["level"] = 1 + self.data["total_points"] // 100

    def get_today_tasks(self):
        return [t for t in self.data["tasks"] if t["date"] == date.today().isoformat()]

    def get_pending(self):
        return [t for t in self.data["tasks"] if not t["done"]]

    def get_stats(self):
        today = self.get_today_tasks()
        return {"total_points": self.data["total_points"], "level": self.data["level"],
                "streak": self.data["streak"], "today_total": len(today),
                "today_done": sum(1 for t in today if t["done"]),
                "pending": len(self.get_pending())}
