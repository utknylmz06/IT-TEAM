"""IT TEAM AI — Davranış düzeltme modülü (olumlu pekiştirme + haftalık rapor)"""
from __future__ import annotations
import json
from datetime import date, timedelta
from pathlib import Path

class BehaviorEngine:
    def __init__(self, data_dir="data"):
        self.data_dir = Path(data_dir); self.data_dir.mkdir(exist_ok=True)
        self.file = self.data_dir / "behavior.json"
        self.load()

    def load(self):
        if self.file.exists():
            self.data = json.loads(self.file.read_text(encoding="utf-8"))
        else:
            self.data = {"good_deeds": [], "warnings": [], "weekly_reports": []}
        if not self.file.exists(): self.save()

    def save(self):
        self.file.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")

    def add_good_deed(self, text, points=5):
        self.data["good_deeds"].append({"date": date.today().isoformat(),
                                         "text": text, "points": points}); self.save()

    def add_warning(self, text):
        self.data["warnings"].append({"date": date.today().isoformat(), "text": text}); self.save()

    def get_weekly_report(self):
        wa = (date.today() - timedelta(days=7)).isoformat()
        g = [d for d in self.data["good_deeds"] if d["date"] >= wa]
        w = [x for x in self.data["warnings"] if x["date"] >= wa]
        return {"good_count": len(g), "warning_count": len(w),
                "good_points": sum(d["points"] for d in g),
                "good_list": g, "warning_list": w,
                "message": self._msg(len(g), len(w))}

    def _msg(self, g, w):
        if g >= 5 and w == 0: return "🌟 Muhteşem bir hafta! Hiç uyarı almadın, bol bol iyilik yaptın."
        if g >= 3: return "👏 Güzel bir hafta geçirdin. Böyle devam et!"
        if w > 3: return "🤔 Bu hafta biraz zorlandın. Hadi birlikte daha iyisini yapalım."
        return "🙂 Haftan fena değildi. Küçük adımlarla daha iyi olabilir."
