"""IT TEAM AI — Ders programı modülü (haftalık plan, Pomodoro)"""
from __future__ import annotations
import json
from datetime import date, timedelta
from pathlib import Path

DAYS = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
SUBJECTS = ["Matematik", "Türkçe", "Fen Bilimleri", "Sosyal Bilgiler",
            "İngilizce", "Din Kültürü", "Resim", "Müzik", "Beden Eğitimi"]

class ScheduleManager:
    def __init__(self, data_dir="data"):
        self.data_dir = Path(data_dir); self.data_dir.mkdir(exist_ok=True)
        self.file = self.data_dir / "schedule.json"
        self.load()

    def load(self):
        if self.file.exists():
            self.data = json.loads(self.file.read_text(encoding="utf-8"))
        else:
            self.data = {"weekly": {d: [] for d in DAYS},
                         "pomodoro": {"work_minutes": 25, "break_minutes": 5,
                                      "long_break_minutes": 15, "sessions_done": 0},
                         "progress": []}
        if not self.file.exists(): self.save()

    def save(self):
        self.file.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")

    def add_slot(self, day, time, subject, duration):
        if day not in self.data["weekly"]: return False
        self.data["weekly"][day].append({"time": time, "subject": subject, "duration": duration})
        self.data["weekly"][day].sort(key=lambda x: x["time"]); self.save(); return True

    def remove_slot(self, day, index):
        if day in self.data["weekly"] and 0 <= index < len(self.data["weekly"][day]):
            self.data["weekly"][day].pop(index); self.save(); return True
        return False

    def get_today_slots(self):
        return self.data["weekly"].get(DAYS[date.today().weekday()], [])

    def log_study(self, subject, minutes):
        self.data["progress"].append({"date": date.today().isoformat(),
                                       "subject": subject, "minutes": minutes})
        self.data["progress"] = self.data["progress"][-200:]; self.save()

    def get_week_stats(self):
        wa = (date.today() - timedelta(days=7)).isoformat()
        r = [p for p in self.data["progress"] if p["date"] >= wa]
        by = {}
        for p in r: by[p["subject"]] = by.get(p["subject"], 0) + p["minutes"]
        return {"total_minutes": sum(p["minutes"] for p in r), "by_subject": by, "sessions": len(r)}

    def set_pomodoro(self, work, short_break, long_break):
        self.data["pomodoro"].update({"work_minutes": work, "break_minutes": short_break,
                                       "long_break_minutes": long_break})
        self.save()
