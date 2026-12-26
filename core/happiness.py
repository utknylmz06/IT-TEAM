"""IT TEAM AI — Mutluluk modülü (şaka, bilmece, rozet, moral)"""
from __future__ import annotations
import json, random
from datetime import date
from pathlib import Path

JOKES = [
    "Öğretmen: 'Ali, 2+2 kaç?' Ali: '4.' Öğretmen: 'Peki 4+4?' Ali: 'Yine 4, çünkü değiştirmedim.'",
    "Bilgisayar neden üşüdü? Çünkü Windows'u açıktı!",
    "Matematik kitabı neden üzgündü? Çünkü çok problemi vardı.",
    "Bir elma ile muz konuşuyormuş. Elma: 'Sen neden kıvrıksın?' Muz: 'Ben böyle doğdum.'",
    "Öğretmen: 'Filleri neden seversin?' Öğrenci: 'Çünkü unutmazlar, ben de ödevimi unutmayayım.'",
]
RIDDLES = [
    ("Ne kadar çok alırsan o kadar büyür?", "Çukur"),
    ("Sabah 4, öğlen 2, akşam 3 ayaklı olan?", "İnsan"),
    ("Suda doğar, suda büyür, suda ölür?", "Balık"),
    ("Ne kadar paylaşırsan o kadar çoğalır?", "Bilgi"),
    ("Ben giderim, o kalır?", "Ayak izi"),
]
PRAISE = [
    "Harika iş çıkardın! 🌟", "Seninle gurur duyuyorum! 🎉",
    "Bu ne biçim başarı, bravo! 👏", "Devam et, çok iyi gidiyorsun! 🚀",
    "Sen bir dâhisin! 🧠", "Bugünkü çaban takdire değer! 💪",
]

class HappinessEngine:
    def __init__(self, data_dir="data"):
        self.data_dir = Path(data_dir); self.data_dir.mkdir(exist_ok=True)
        self.file = self.data_dir / "happiness.json"
        self.load()

    def load(self):
        if self.file.exists():
            self.data = json.loads(self.file.read_text(encoding="utf-8"))
        else:
            self.data = {"badges": [], "mood_log": [], "last_joke_date": None, "joke_index": 0}
        if not self.file.exists(): self.save()

    def save(self):
        self.file.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")

    def get_daily_joke(self):
        today = date.today().isoformat()
        if self.data["last_joke_date"] != today:
            self.data["joke_index"] = (self.data["joke_index"] + 1) % len(JOKES)
            self.data["last_joke_date"] = today; self.save()
        return JOKES[self.data["joke_index"]]

    def get_random_riddle(self):
        return random.choice(RIDDLES)

    def get_praise(self):
        return random.choice(PRAISE)

    def log_mood(self, mood):
        self.data["mood_log"].append({"date": date.today().isoformat(), "mood": mood})
        self.data["mood_log"] = self.data["mood_log"][-30:]; self.save()

    def award_badge(self, name):
        if name not in self.data["badges"]:
            self.data["badges"].append(name); self.save(); return True
        return False

    def get_badges(self):
        return self.data["badges"]
