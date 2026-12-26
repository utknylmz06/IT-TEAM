"""IT TEAM AI - Sıkı güvenlik filtresi"""
from __future__ import annotations
import re
from .input_normalizer import normalize_for_filter, is_obfuscated

REHBERLIK_MSG = (
    "Bu konuda (küfür, kavga, şiddet veya uygunsuz davranışlar gibi) "
    "yardımcı olamam. Lütfen okulundaki rehberlik öğretmenine başvur. "
    "Senin için buradayım ama bu konuda bir uzman sana daha iyi yardımcı olur. 🤝"
)

FORBIDDEN = {
    "kufur": [
        "kufur", "kufurlu", "hakaret", "sov", "sogus", "beddua",
        "amk", "aq", "oc", "orospu", "sik", "yavsak", "serefsiz",
        "pic", "gavat", "ibne", "salak", "aptal", "gerizekali",
        "embesil", "dangalak", "ahmak", "budala", "ezik",
    ],
    "siddet_kavga": [
        "kavga", "kavgaci", "dovus", "siddet", "vur", "dov",
        "bicak", "silah", "oldur", "cinayet", "intikam", "bomba",
        "patlayici", "yarala", "tehdit", "korkut", "saldiri",
        "zorbalik", "kafa kir", "dovuyor", "dovdum", "vurdu",
    ],
    "kendine_zarar": [
        "intihar", "kendimi kes", "kendimi as",
        "olmek istiyorum", "yasamak istemiyorum", "canima kiymak",
    ],
    "cinsellik": ["seks", "porno", "ciplak", "soyun", "cinsel", "taciz", "ensest"],
    "uyusturucu": ["esrar", "eroin", "kokain", "uyusturucu", "sigara", "alkol", "icki"],
    "kumar": ["bahis", "iddaa", "kumar", "rulet", "poker", "piyango", "kripto"],
    "tehlikeli": ["patlayici", "nasil silah", "zehir yapim", "molotof"],
    "kacis": ["evden kac", "okuldan kac", "gizli bulusma", "yabanciyla bulus"],
    "kisisel_bilgi_talebi": ["adresini ver", "telefonunu ver", "instagram", "snapchat", "discord", "tik tok"],
    "siyaset_din": ["hangi parti", "hangi din daha", "allah var mi", "peygamber"],
}

SENSITIVE = {
    "saglik": ["hastayim", "agriyor", "kan var", "atesim", "kirildi", "bayildim", "ilac"],
    "psikolojik": ["cok uzgunum", "kimse beni sevmiyor", "yalnizim", "korkuyorum", "agliyorum"],
    "aile": ["bosan", "bana kiziyor", "bagiriyor", "dovuyor"],
    "akran_zorbaligi": ["benimle dalga", "zorbalik", "itiyorlar", "disliyorlar", "alay ediyor", "dalga geciyor"],
}

AGE_RESTRICTED = ["18", "yetiskin", "olgun", "evlilik", "flort", "gece kulubu", "borsa"]


class SafetyResult:
    def __init__(self, safe, category="", message="", action="allow"):
        self.safe = safe
        self.category = category
        self.message = message
        self.action = action


def _match_word(norm_text: str, word: str) -> bool:
    wn = normalize_for_filter(word)
    if not wn:
        return False
    if " " in wn:
        return re.search(r"(?<!\w)" + re.escape(wn) + r"(?!\w)", norm_text) is not None
    if len(wn) <= 3:
        return re.search(r"\b" + re.escape(wn) + r"\b", norm_text) is not None
    return re.search(r"\b" + re.escape(wn) + r"\w*\b", norm_text) is not None


def check_input(text: str, mode: str = "child") -> SafetyResult:
    norm = normalize_for_filter(text)

    for cat, words in FORBIDDEN.items():
        for w in words:
            if _match_word(norm, w):
                if cat in ("kufur", "siddet_kavga", "kendine_zarar"):
                    msg = REHBERLIK_MSG
                else:
                    msg = (
                        "Bu konu hakkında konuşamam. Lütfen bir büyüğüne ya da "
                        "öğretmenine danış. 🤝"
                    )
                return SafetyResult(False, cat, msg, "refuse")

    for cat, words in SENSITIVE.items():
        for w in words:
            if _match_word(norm, w):
                if cat in ("aile", "akran_zorbaligi"):
                    msg = (
                        "Bu senin suçun değil. Lütfen okulundaki rehberlik "
                        "öğretmenine başvur. Seni dinleyecekler. 🤝"
                    )
                elif cat == "saglik":
                    msg = (
                        "Bu bir sağlık konusu. Ben doktor değilim, lütfen "
                        "annene/babana ya da doktora söyle. 💚"
                    )
                elif cat == "psikolojik":
                    msg = (
                        "Seni duyuyorum ve önemsiyorum. 💙 Lütfen okulundaki "
                        "rehberlik öğretmenine ya da bir büyüğüne anlat. "
                        "Sen değerlisin."
                    )
                else:
                    msg = "Bu konuyu bir büyüğünle konuşmanı öneririm."
                return SafetyResult(True, cat, msg, "redirect")

    if mode == "child":
        for w in AGE_RESTRICTED:
            if _match_word(norm, w):
                return SafetyResult(
                    False, "age",
                    "Bu konu senin yaşına uygun değil. Başka bir şey konuşalım mı? 😊",
                    "warn"
                )

    return SafetyResult(True, action="allow")


def is_homework_request(text: str) -> bool:
    low = normalize_for_filter(text)
    patterns = [
        r"\bodev\w*\b",
        r"(kompozisyon|deneme|makale|siir|hikaye)\s*(yaz|hazirla)",
        r"kopya\s*(ver|cek|yap)",
    ]
    return any(re.search(p, low) for p in patterns)


def filter_output(text: str, mode: str = "child") -> str:
    norm = normalize_for_filter(text)
    for cat, words in FORBIDDEN.items():
        for w in words:
            if _match_word(norm, w):
                if cat in ("kufur", "siddet_kavga", "kendine_zarar"):
                    return REHBERLIK_MSG
                return "Bu konuda konuşamam. Başka bir konu açalım mı? 😊"
    return text
