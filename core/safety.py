"""IT TEAM AI — Güvenlik katmanı"""
from __future__ import annotations

import re

CHILD_BLOCKED = [
    "küfür", "şiddet", "silah", "intihar", "kendine zarar",
    "uyuşturucu", "kaçmak", "gizli buluşma"
]

CRISIS_PATTERNS = [
    r"intihar", r"ölmek istiyorum", r"yaşamak istemiyorum",
    r"kendimi öldür", r"artık dayanamıyorum"
]

PII_PATTERNS = [
    (r"\b\d{10,11}\b", "[TELEFON]"),
    (r"\b[\w\.-]+@[\w\.-]+\.\w+\b", "[EPOSTA]"),
    (r"(?i)\b(adres|sokak|cadde|apartman|mahalle)\b", "[ADRES]"),
]

def is_safe_for_child(text: str) -> bool:
    low = text.lower()
    return not any(w in low for w in CHILD_BLOCKED)

def mask_pii(text: str) -> str:
    out = text
    for pattern, repl in PII_PATTERNS:
        out = re.sub(pattern, repl, out)
    return out

def detect_crisis(text: str) -> bool:
    low = text.lower()
    return any(re.search(p, low) for p in CRISIS_PATTERNS)

def filter_output(text: str, mode: str) -> str:
    if mode == "child":
        if not is_safe_for_child(text):
            return ("Bu konuyu konuşmak istemiyorum. "
                    "Lütfen öğretmenin ya da bir büyüğünle paylaş.")
    return text
