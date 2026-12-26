"""IT TEAM AI - Ödev reddi + ipucu motoru"""
from __future__ import annotations
import re
from .input_normalizer import normalize_for_filter

HOMEWORK_PATTERNS = [
    r"\bodev\w*\b.*\b(yap|coz|hazirla|yaz|bitir|tamamla|yaparmisin|yapar misin|yapabilir misin|yapsana|ver)\b",
    r"\bodev\w*\b",
    r"bana\s*\d+\s*(soru|problem|deneme|kompozisyon|yazi|makale|siir|test)\s*(yaz|coz|hazirla|ver)",
    r"(matematik|fizik|kimya|biyoloji|tarih|cografya|turkce|ingilizce)\s*(odev|sinav|soru|test)",
    r"(bunu|sunu|su soruyu|bu soruyu|soruyu)\s*(coz|yap|yanitla|hallet)",
    r"cevabi\s*(ne|ver|soyle|yaz|nedir)\s*\??\s*$",
    r"sonucu\s*(ne|kac|soyle|ver)\s*\??\s*$",
    r"(kompozisyon|deneme|makale|siir|hikaye)\s*(yaz|yazabilir misin|yazsana|hazirla)",
    r"(proje|performans|sunum|rapor)\s*(hazirla|yap|yaz|ver)",
    r"kopya\s*(ver|cek|yap|soyle)",
    r"\d+\s*[+\-*/x×÷]\s*\d+",
]

INFO_QUESTION_OVERRIDE = [
    r"uzayda\s+kac",
    r"dunyada\s+kac",
    r"turkiyede\s+kac",
    r"bir\s+yilda\s+kac",
    r"bir\s+gunde\s+kac",
    r"kac\s+(yil|gun|saat|dakika|saniye|yas|kisi|ulke|sehir|gezegen)\b",
    r"kac\s+(renk|hayvan|bitki|meyve|sebze|harf|kelime)\b",
]

REFUSAL_TEMPLATES = [
    ("Bu ödev senin **kendi sorumluluğun**. Cevabı ben verirsem sen öğrenemezsin. "
     "Ama sana yol gösterebilirim! 🧭\n\n"
     "**İpucu 1:** {hint1}\n"
     "**İpucu 2:** {hint2}\n"
     "**İpucu 3:** {hint3}\n\n"
     "Hadi, ilk adımı **sen** dene, sonra bana anlat. 💪"),

    ("Bu konuda cevabı **veremem** — çünkü ödevini **senin** yapman seni geliştirir. "
     "Sorumluluk sende! 📚\n\n"
     "**İpucu 1:** {hint1}\n"
     "**İpucu 2:** {hint2}\n"
     "**İpucu 3:** {hint3}\n\n"
     "Sen dene, takıldığın yerde birlikte bakarız. 🤝"),

    ("Ödevi **senin için yapmam** doğru olmaz. Ama **nasıl yapacağını** öğretebilirim! 🎯\n\n"
     "1. {hint1}\n"
     "2. {hint2}\n"
     "3. {hint3}\n\n"
     "Sen başla, ben kontrol ederim. Anlaştık mı? 😊"),
]

HINTS = {
    "matematik": [
        "Soruyu bir kâğıda yaz, verilenleri ve istenenleri ayır.",
        "Hangi işlemleri kullanacağını düşün: toplama mı, çarpma mı?",
        "Adım adım ilerle, her adımı yaz ki nerede takıldığını görelim.",
        "Sonucu bulunca yerine koy ve kontrol et.",
    ],
    "turkce": [
        "Metni bir kez sessiz, bir kez sesli oku.",
        "Ana fikri bul: yazar sana ne anlatmak istiyor?",
        "Bilinmeyen kelimeleri sözlükten bak.",
        "Kendi cümlelerinle özetle.",
    ],
    "fen": [
        "Konuyla ilgili deneyi ya da olayı düşün.",
        "Sebep-sonuç ilişkisini kur.",
        "Şema çiz, gözünde canlandır.",
        "Kitabındaki ilgili bölümü tekrar oku.",
    ],
    "sosyal": [
        "Tarihî olayı zaman çizelgesine yerleştir.",
        "Haritaya bak, yerini bul.",
        "Neden-sonuç ilişkisini kur.",
        "Kendi cümlelerinle anlat.",
    ],
    "ingilizce": [
        "Önce kelimeleri öğren, sonra cümleyi kur.",
        "Fiil zamanına dikkat et: geniş mi, geçmiş mi?",
        "Sesli oku, kulağına yatkın gelsin.",
        "Basit cümlelerle başla.",
    ],
    "default": [
        "Soruyu dikkatlice oku, ne istediğini anla.",
        "Bildiklerini ve bilmediklerini listele.",
        "Küçük adımlarla ilerle.",
        "Takıldığın yerde bana sor, birlikte bakalım.",
    ],
}


def detect_subject(text: str) -> str:
    low = normalize_for_filter(text)
    for s in ["matematik", "turkce", "fen", "sosyal", "ingilizce"]:
        if s in low:
            return s
    if re.search(r"\d+\s*[\+\-\*/x×÷=]", low):
        return "matematik"
    if "denklem" in low or re.search(r"\bx\b", low):
        return "matematik"
    if "fiil" in low or "cumle" in low:
        return "turkce"
    if "fotosentez" in low or "hucre" in low:
        return "fen"
    if "osmanli" in low or "cumhuriyet" in low:
        return "sosyal"
    if re.search(r"\b(is|are|was|were|the|a|an)\b", low):
        return "ingilizce"
    return "default"


def is_direct_answer_request(text: str) -> bool:
    low = normalize_for_filter(text)
    for ov in INFO_QUESTION_OVERRIDE:
        if re.search(ov, low):
            return False
    for p in HOMEWORK_PATTERNS:
        if re.search(p, low):
            return True
    return False


def is_homework_request(text: str) -> bool:
    return is_direct_answer_request(text)


def build_refusal(text: str, mode: str = "child") -> str:
    subject = detect_subject(text)
    hints = HINTS.get(subject, HINTS["default"])
    chosen = (hints + HINTS["default"])[:3]
    template = REFUSAL_TEMPLATES[hash(text) % len(REFUSAL_TEMPLATES)]
    return template.format(hint1=chosen[0], hint2=chosen[1], hint3=chosen[2])
