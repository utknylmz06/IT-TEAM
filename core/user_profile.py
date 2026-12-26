"""IT TEAM AI — Kullanıcı profili (isim, yaş, ebeveyn e-postası)"""
from __future__ import annotations
import json
from pathlib import Path

class UserProfile:
    def __init__(self, data_dir="data"):
        self.dir = Path(data_dir); self.dir.mkdir(exist_ok=True)
        self.file = self.dir / "profile.json"
        self.data = self._load()

    def _load(self) -> dict:
        if self.file.exists():
            try:
                return json.loads(self.file.read_text(encoding="utf-8"))
            except Exception:
                pass
        return {"name": None, "age": None, "parent_email": None,
                "notify_time": "23:00", "created_at": None}

    def exists(self) -> bool:
        """Profil daha önce oluşturulmuş mu?"""
        return bool(self.data.get("name"))

    def save(self, name: str, age: int | None = None,
             parent_email: str | None = None, notify_time: str = "23:00"):
        from datetime import datetime
        # İsim en fazla 11 karakter
        name_clean = name.strip()[:11]
        # Yaş 6-18 aralığında
        if age is not None and not (6 <= int(age) <= 18):
            raise ValueError(f"Yaş 6-18 arasında olmalı: {age}")
        self.data = {
            "name": name_clean,
            "age": age,
            "parent_email": parent_email.strip() if parent_email else None,
            "notify_time": notify_time,
            "created_at": datetime.now().isoformat(timespec="seconds"),
        }
        self.file.write_text(json.dumps(self.data, ensure_ascii=False, indent=2),
                             encoding="utf-8")
        # Dosya izni: sadece kullanıcı okuyabilsin
        import os
        os.chmod(self.file, 0o600)
        return self.data

    def get(self, key, default=None):
        return self.data.get(key, default)

    def update(self, **kwargs):
        self.data.update(kwargs)
        self.file.write_text(json.dumps(self.data, ensure_ascii=False, indent=2),
                             encoding="utf-8")
        return self.data
