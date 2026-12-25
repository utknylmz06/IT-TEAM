"""IT TEAM AI - Ebeveyn kimlik dogrulama"""
import json, hashlib, secrets, smtplib
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from pathlib import Path

DATA_DIR = Path("data")
USERS_FILE = DATA_DIR / "users.json"
CODES_FILE = DATA_DIR / "auth_codes.json"

def _load(path, default):
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return default
    return default

def _save(path, data):
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

def _hash(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

def _send_email_code(email, code):
    cfg = _load(Path("config.json"), {})
    smtp = cfg.get("email", {})
    backend = smtp.get("backend", "console")
    if backend == "console":
        print("\n=== DOGRULAMA KODU ===")
        print("E-posta: " + email)
        print("Kod: " + code)
        print("======================\n")
        return True, "Kod konsola yazdirildi."
    try:
        host = smtp.get("host")
        port = smtp.get("port", 587)
        user = smtp.get("user")
        password = smtp.get("password")
        if not all([host, user, password]):
            return False, "SMTP ayarlari eksik."
        msg = MIMEText("IT TEAM AI dogrulama kodunuz: " + code + "\n\nBu kod 10 dakika gecerlidir.", "plain", "utf-8")
        msg["Subject"] = "IT TEAM AI - Dogrulama Kodu"
        msg["From"] = user
        msg["To"] = email
        with smtplib.SMTP(host, port, timeout=30) as server:
            server.starttls()
            server.login(user, password)
            server.send_message(msg)
        return True, "Kod gonderildi."
    except Exception as e:
        return False, "E-posta gonderilemedi: " + str(e)

def send_code(email):
    code = str(secrets.randbelow(1000000)).zfill(6)
    codes = _load(CODES_FILE, {})
    codes[email] = {"code": code, "expires": (datetime.now() + timedelta(minutes=10)).isoformat()}
    _save(CODES_FILE, codes)
    return _send_email_code(email, code)

def verify_code(email, code):
    codes = _load(CODES_FILE, {})
    entry = codes.get(email)
    if not entry:
        return False, "Kod bulunamadi."
    if entry["code"] != code:
        return False, "Kod yanlis."
    if datetime.now() > datetime.fromisoformat(entry["expires"]):
        return False, "Kodun suresi dolmus."
    del codes[email]
    _save(CODES_FILE, codes)
    return True, "Kod dogrulandi."

def has_password(email):
    users = _load(USERS_FILE, {})
    return email in users and bool(users[email].get("password_hash"))

def set_password(email, password):
    if len(password) < 4:
        return False, "Sifre en az 4 karakter olmali."
    users = _load(USERS_FILE, {})
    users[email] = {"password_hash": _hash(password), "created_at": datetime.now().isoformat(timespec="seconds")}
    _save(USERS_FILE, users)
    return True, "Sifre belirlendi."

def login(email, password):
    users = _load(USERS_FILE, {})
    if email not in users:
        return False, "Kayitli e-posta yok."
    if users[email]["password_hash"] != _hash(password):
        return False, "Sifre yanlis."
    return True, "Giris basarili."
