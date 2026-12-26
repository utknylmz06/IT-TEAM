"""IT TEAM AI - Ebeveyn sifresi"""
from __future__ import annotations
import hashlib, hmac, json, secrets
from pathlib import Path

FILE = Path.home() / ".itteam" / "parent.json"

def _hash(pw, salt):
    return hashlib.pbkdf2_hmac("sha256", pw.encode(), bytes.fromhex(salt), 100_000).hex()

def _load():
    try:
        return json.loads(FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}

def has_password():
    return "password" in _load()

def set_passwords(pw, backup):
    if len(pw) < 4 or len(backup) < 4:
        return False, "Sifreler en az 4 karakter olmali."
    if pw == backup:
        return False, "Yedek sifre farkli olmali."
    salt = secrets.token_hex(16)
    FILE.parent.mkdir(parents=True, exist_ok=True)
    FILE.write_text(json.dumps({"salt": salt, "password": _hash(pw, salt),
                                "backup": _hash(backup, salt)}), encoding="utf-8")
    return True, "Kaydedildi."

def check(pw, key="password"):
    d = _load()
    return key in d and hmac.compare_digest(d[key], _hash(pw, d["salt"]))
