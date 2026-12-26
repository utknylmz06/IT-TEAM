"""IT TEAM AI — MEB uyumluluk katmanı (yaş uygunluk, müfredat)"""
from __future__ import annotations
import re
from datetime import date

# Yaş uygunluk seviyeleri
AGE_BANDS = {
    "ilkokul": (6, 10),
    "ortaokul": (11, 14),
    "lise": (15, 18),
}

# MEB müfredat konuları (özet)
CURRICULUM = {
    "matematik": {
        "ilkokul": ["Toplama", "Çıkarma", "Çarpma", "Bölme", "Kesirler", "Geometri"],
        "ortaokul": ["Cebir", "Denklem", "Oran-Orantı", "Yüzde", "Alan", "Hacim"],
        "lise": ["Fonksiyon", "Türev", "İntegral", "Trigonometri", "Olasılık"],
    },
    "türkçe": {
        "ilkokul": ["Okuma", "Yazma", "Noktalama", "Hikaye"],
        "ortaokul": ["Paragraf", "Şiir", "Kompozisyon", "Dil Bilgisi"],
        "lise": ["Edebiyat", "Roman", "Şiir Tahlili", "Makale"],
    },
    "fen": {
        "ilkokul": ["Canlılar", "Mevsimler", "Su Döngüsü"],
        "ortaokul": ["Fotosentez", "Kuvvet", "Enerji", "Hücre"],
        "lise": ["Fizik", "Kimya", "Biyoloji"],
    },
}

# Hijyen ve güvenlik uyarıları
SAFETY_RULES = {
    "kişisel_bilgi": "Adres, telefon, okul adı, soyadı gibi bilgileri paylaşma.",
    "yabancı": "İnternette tanımadığın kişilerle konuşma.",
    "ekran": "Ekrana 20 dakikada bir 20 saniye bak, 20 adım yürü.",
    "uyku": "Akşam 21:00'den sonra ekranı bırak, iyi uyu.",
    "beslenme": "Sabah kahvaltı yap, su iç.",
}

# MEB değerler eğitimi
VALUES = [
    "Sevgi", "Saygı", "Sorumluluk", "Adalet", "Dürüstlük",
    "Yardımlaşma", "Sabır", "Hoşgörü", "Vatanseverlik",
]

def get_age_band(age: int) -> str:
    for band, (lo, hi) in AGE_BANDS.items():
        if lo <= age <= hi:
            return band
    return "ortaokul"

def age_appropriate_topics(age: int) -> list[str]:
    """Yaşa uygun ders konularını döndür."""
    band = get_age_band(age)
    return [topic for topics in CURRICULUM.values() for topic in topics.get(band, [])]

def is_on_curriculum(text: str, age: int) -> bool:
    """Sorulan konu MEB müfredatında mı?"""
    band = get_age_band(age)
    low = text.lower()
    for subject_topics in CURRICULUM.values():
        for topic in subject_topics.get(band, []):
            if topic.lower() in low:
                return True
    return False

def get_daily_tip() -> str:
    """Günün MEB değerler eğitimi tavsiyesi."""
    day = date.today().weekday()
    return f"Günün değeri: **{VALUES[day % len(VALUES)]}**. Bugün bunu bir arkadaşına göster. 💙"

def get_daily_safety() -> str:
    day = date.today().weekday()
    keys = list(SAFETY_RULES.keys())
    return SAFETY_RULES[keys[day % len(keys)]]

def format_meb_signature() -> str:
    """Yanıt sonuna eklenen MEB uyum imzası."""
    return "\n\n---\n🎓 _MEB müfredatına uygun • Çocuk dostu • Reklamsız_"
