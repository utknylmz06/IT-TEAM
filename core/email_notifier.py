"""IT TEAM AI — Ebeveyn e-posta bildirimi (günlük rapor)"""
from __future__ import annotations
import json, os, smtplib, threading, time
from datetime import datetime, date
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from pathlib import Path

from .user_profile import UserProfile
from .responsibility import ResponsibilityTracker
from .schedule import ScheduleManager
from .behavior import BehaviorEngine
from .happiness import HappinessEngine

class EmailNotifier:
    """
    Günlük raporu ebeveyne e-posta ile gönderir.
    SMTP ayarları config.json'dan okunur.
    Test için console backend de kullanılabilir.
    """
    def __init__(self, cfg: dict, data_dir="data"):
        self.cfg = cfg
        self.data_dir = Path(data_dir)
        self.profile = UserProfile(data_dir)
        self.smtp_cfg = cfg.get("email", {})
        self._scheduler_thread = None
        self._stop_flag = threading.Event()

    # ─────────── Rapor metni ───────────
    def build_report_html(self) -> str:
        """Günlük raporu HTML olarak üret."""
        p = self.profile.data
        name = p.get("name", "Çocuk")
        today = date.today().strftime("%d.%m.%Y")

        # Verileri topla
        rt = ResponsibilityTracker(self.data_dir)
        stats = rt.get_stats()
        done_tasks = [t for t in rt.get_today_tasks() if t["done"]]
        pending_tasks = [t for t in rt.get_today_tasks() if not t["done"]]

        sm = ScheduleManager(self.data_dir)
        week = sm.get_week_stats()

        be = BehaviorEngine(self.data_dir)
        rep = be.get_weekly_report()

        he = HappinessEngine(self.data_dir)
        moods = [m for m in he.data.get("mood_log", [])
                 if m["date"] == date.today().isoformat()]
        mood = moods[-1]["mood"] if moods else "kayıtlı değil"

        # HTML
        html = f"""
        <html><body style="font-family: Arial, sans-serif; background:#f8fafc; padding:20px;">
        <div style="max-width:600px; margin:auto; background:#fff; border-radius:12px; padding:24px; box-shadow:0 2px 8px rgba(0,0,0,0.08);">
        <h2 style="color:#0f172a; margin-top:0;">🤖 IT TEAM AI — Günlük Rapor</h2>
        <p style="color:#64748b;">Tarih: {today}</p>

        <h3 style="color:#0f172a; border-bottom:2px solid #38bdf8; padding-bottom:4px;">
            👦 {name} — Günlük Özet
        </h3>

        <h4 style="color:#0f172a;">📋 Görevler</h4>
        <table style="width:100%; border-collapse:collapse;">
            <tr><td style="padding:6px 0;"><b>Bugün toplam:</b></td><td>{stats['today_total']}</td></tr>
            <tr><td style="padding:6px 0;"><b>Tamamlanan:</b></td><td>✅ {stats['today_done']}</td></tr>
            <tr><td style="padding:6px 0;"><b>Bekleyen:</b></td><td>⏳ {stats['pending']}</td></tr>
            <tr><td style="padding:6px 0;"><b>Toplam puan:</b></td><td>⭐ {stats['total_points']}</td></tr>
            <tr><td style="padding:6px 0;"><b>Seviye:</b></td><td>🏆 {stats['level']}</td></tr>
            <tr><td style="padding:6px 0;"><b>Seri (streak):</b></td><td>🔥 {stats['streak']} gün</td></tr>
        </table>
        """
        if done_tasks:
            html += "<p><b>Tamamlanan görevler:</b></p><ul>"
            for t in done_tasks:
                html += f"<li>✅ {t['title']} (+{t['points']} puan)</li>"
            html += "</ul>"
        if pending_tasks:
            html += "<p><b>Bekleyen görevler:</b></p><ul>"
            for t in pending_tasks:
                html += f"<li>⏳ {t['title']}</li>"
            html += "</ul>"

        html += f"""
        <h4 style="color:#0f172a;">📚 Ders (son 7 gün)</h4>
        <table style="width:100%; border-collapse:collapse;">
            <tr><td style="padding:6px 0;"><b>Toplam çalışma:</b></td><td>{week['total_minutes']} dakika</td></tr>
            <tr><td style="padding:6px 0;"><b>Oturum sayısı:</b></td><td>{week['sessions']}</td></tr>
        </table>
        """
        if week["by_subject"]:
            html += "<p><b>Ders bazlı süre:</b></p><ul>"
            for subj, mins in week["by_subject"].items():
                html += f"<li>{subj}: {mins} dk</li>"
            html += "</ul>"

        html += f"""
        <h4 style="color:#0f172a;">💙 Davranış</h4>
        <table style="width:100%; border-collapse:collapse;">
            <tr><td style="padding:6px 0;"><b>İyi davranış:</b></td><td>💚 {rep['good_count']}</td></tr>
            <tr><td style="padding:6px 0;"><b>Uyarı:</b></td><td>⚠️ {rep['warning_count']}</td></tr>
        </table>
        <p style="color:#0f172a; font-style:italic;">"{rep['message']}"</p>

        <h4 style="color:#0f172a;">😊 Moral</h4>
        <p>Bugünkü moral: <b>{mood}</b></p>

        <hr style="border:none; border-top:1px solid #e2e8f0; margin:20px 0;">
        <p style="color:#94a3b8; font-size:12px;">
            Bu rapor IT TEAM AI tarafından otomatik olarak oluşturulmuştur.<br>
            MEB uyumlu • Çocuk dostu • Reklamsız
        </p>
        </div>
        </body></html>
        """
        return html

    def build_report_text(self) -> str:
        """Düz metin rapor (fallback)."""
        p = self.profile.data
        name = p.get("name", "Çocuk")
        today = date.today().strftime("%d.%m.%Y")

        rt = ResponsibilityTracker(self.data_dir)
        stats = rt.get_stats()
        sm = ScheduleManager(self.data_dir)
        week = sm.get_week_stats()
        be = BehaviorEngine(self.data_dir)
        rep = be.get_weekly_report()

        return f"""
IT TEAM AI — Günlük Rapor
Tarih: {today}
Çocuk: {name}

📋 GÖREVLER
- Bugün toplam: {stats['today_total']}
- Tamamlanan: {stats['today_done']}
- Bekleyen: {stats['pending']}
- Toplam puan: {stats['total_points']}
- Seviye: {stats['level']}
- Seri: {stats['streak']} gün

📚 DERS (son 7 gün)
- Toplam: {week['total_minutes']} dakika
- Oturum: {week['sessions']}

💙 DAVRANIŞ
- İyi davranış: {rep['good_count']}
- Uyarı: {rep['warning_count']}
- Mesaj: {rep['message']}

--- 
Bu rapor otomatik oluşturuldu. MEB uyumlu • Çocuk dostu
"""

    # ─────────── SMTP gönderim ───────────
    def send_email(self) -> tuple[bool, str]:
        """E-postayı gönder. Dönüş: (başarılı, mesaj)"""
        parent_email = self.profile.get("parent_email")
        if not parent_email:
            return False, "Ebeveyn e-postası tanımlı değil."

        smtp = self.smtp_cfg
        backend = smtp.get("backend", "console")

        # Console backend (test için)
        if backend == "console":
            print("\n" + "="*60)
            print("📧 E-POSTA (CONSOLE BACKEND - gerçek gönderim yok)")
            print("="*60)
            print(f"Kime: {parent_email}")
            print(f"Konu: IT TEAM AI Günlük Rapor — {self.profile.get('name', 'Çocuk')}")
            print("-"*60)
            print(self.build_report_text())
            print("="*60 + "\n")
            # Dosyaya da kaydet
            log = self.data_dir / "sent_emails.log"
            with open(log, "a", encoding="utf-8") as f:
                f.write(f"\n[{datetime.now().isoformat()}]\n")
                f.write(f"To: {parent_email}\n")
                f.write(self.build_report_text())
            return True, "E-posta konsola yazdırıldı (test modu)."

        # Gerçek SMTP
        host = smtp.get("host")
        port = smtp.get("port", 587)
        user = smtp.get("user")
        password = smtp.get("password")
        use_tls = smtp.get("use_tls", True)

        if not all([host, user, password]):
            return False, "SMTP ayarları eksik (host/user/password)."

        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = f"IT TEAM AI Günlük Rapor — {self.profile.get('name', 'Çocuk')}"
            msg["From"] = user
            msg["To"] = parent_email

            msg.attach(MIMEText(self.build_report_text(), "plain", "utf-8"))
            msg.attach(MIMEText(self.build_report_html(), "html", "utf-8"))

            with smtplib.SMTP(host, port, timeout=30) as server:
                if use_tls:
                    server.starttls()
                server.login(user, password)
                server.send_message(msg)
            return True, f"E-posta gönderildi: {parent_email}"
        except Exception as e:
            return False, f"E-posta gönderilemedi: {type(e).__name__}: {e}"

    # ─────────── Zamanlayıcı ───────────
    def _seconds_until(self, target_time: str) -> float:
        """Hedef saate kaç saniye kaldı? (bugün ya da yarın)"""
        try:
            h, m = map(int, target_time.split(":"))
        except Exception:
            h, m = 23, 0
        now = datetime.now()
        target = now.replace(hour=h, minute=m, second=0, microsecond=0)
        if target <= now:
            from datetime import timedelta
            target += timedelta(days=1)
        return (target - now).total_seconds()

    def start_scheduler(self):
        """Arka planda günlük zamanlayıcı başlat."""
        if self._scheduler_thread and self._scheduler_thread.is_alive():
            return
        self._stop_flag.clear()
        self._scheduler_thread = threading.Thread(
            target=self._scheduler_loop, daemon=True)
        self._scheduler_thread.start()

    def stop_scheduler(self):
        self._stop_flag.set()

    def _scheduler_loop(self):
        """Her gün belirlenen saatte e-posta gönder."""
        while not self._stop_flag.is_set():
            notify_time = self.profile.get("notify_time", "23:00")
            wait_seconds = self._seconds_until(notify_time)
            # Parçalı uyku (stop_flag kontrolü için)
            slept = 0
            while slept < wait_seconds and not self._stop_flag.is_set():
                time.sleep(min(60, wait_seconds - slept))
                slept += 60
            if self._stop_flag.is_set():
                break
            # Gönder
            ok, msg = self.send_email()
            print(f"[Scheduler] {datetime.now().isoformat(timespec='seconds')} → {msg}")
            # 1 saat bekle, tekrar göndermeyi engelle
            time.sleep(3600)

    # ─────────── Test ───────────
    def test_send(self) -> tuple[bool, str]:
        """Hemen test e-postası gönder."""
        return self.send_email()
