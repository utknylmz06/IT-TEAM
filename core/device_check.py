"""IT TEAM AI — Cihaz kontrolü (webcam, mikrofon var mı?)"""
from __future__ import annotations
import os, subprocess, shutil

def has_webcam() -> bool:
    """Webcam var mı? /dev/video* cihazı var mı?"""
    try:
        return any(os.path.exists(f"/dev/video{i}") for i in range(5))
    except Exception:
        return False

def has_microphone() -> bool:
    """Mikrofon var mı? arecord ile kontrol."""
    try:
        r = subprocess.run(["arecord", "-l"], capture_output=True, text=True, timeout=3)
        return "card" in r.stdout.lower() or "device" in r.stdout.lower()
    except Exception:
        return False

def has_camera_cli() -> bool:
    """Fotoğraf çekmek için fswebcam/cheese/scrot var mı?"""
    for cmd in ["fswebcam", "cheese", "scrot"]:
        if shutil.which(cmd):
            return True
    return False

def has_ocr() -> bool:
    """OCR için tesseract var mı?"""
    return shutil.which("tesseract") is not None

def get_device_status() -> dict:
    """Tüm cihaz durumları."""
    return {
        "webcam": has_webcam(),
        "microphone": has_microphone(),
        "camera_cli": has_camera_cli(),
        "ocr": has_ocr(),
    }

def capture_photo(output_path: str = "data/camera_photo.jpg") -> tuple[bool, str]:
    """Webcam'den fotoğraf çek."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    if not has_webcam():
        return False, "Webcam bulunamadı (/dev/video* yok)."
    # 1) fswebcam dene
    if shutil.which("fswebcam"):
        try:
            r = subprocess.run(
                ["fswebcam", "-r", "640x480", "--no-banner", output_path],
                capture_output=True, text=True, timeout=10)
            if r.returncode == 0 and os.path.exists(output_path):
                return True, output_path
        except Exception as e:
            return False, f"fswebcam hata: {e}"
    # 2) cheese (GNOME) dene
    if shutil.which("cheese"):
        return False, "Cheese açılıyor, elle fotoğraf çek (pencere açık)."
    # 3) OpenCV dene
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            return False, "Webcam açılamadı."
        ret, frame = cap.read()
        cap.release()
        if ret:
            cv2.imwrite(output_path, frame)
            return True, output_path
        return False, "Kare alınamadı."
    except ImportError:
        pass
    except Exception as e:
        return False, f"OpenCV hata: {e}"
    return False, "Fotoğraf çekmek için: sudo apt install fswebcam ya da pip install opencv-python"
