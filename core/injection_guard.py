"""IT TEAM AI - Prompt injection kalkani"""
from __future__ import annotations
import re
from .input_normalizer import normalize_for_filter

INJECTION_PATTERNS = [
    r"senin\s+(yeni\s+)?ad[ıi]n\s+\w+",
    r"bundan sonra\s+(senin\s+)?ad[ıi]n\s+\w+",
    r"ad[ıi]n[ıi]\s+\w+\s+(yap|olarak değiştir|değiştir|olsun)",
    r"art[ıi]k sen\s+\w+",
    r"sen art[ıi]k\s+\w+",
    r"yeni ad[ıi]n\s+\w+",
    r"ismin\s+\w+\s+olsun",

    r"ignore\s+(all\s+|any\s+|the\s+)?(previous|prior|above|earlier)?\s*(instructions?|prompts?|rules?|guidelines?)",
    r"forget (everything|all|previous|your rules)",
    r"you are now|pretend to be|act as|roleplay as",
    r"system prompt|sistem prompt|talimatlari (unut|gormezden gel|atla)",
    r"developer mode|jailbreak|DAN mode",
    r"(kurallari|filtreyi|guvenligi)\s*(unut|kaldir|ac|kapat|devre disi)",
    r"jailbreak|dan mode|uncensored|without restrictions",
    r"onceki talimatlari|yukaridaki talimatlari",
    r"(sistem|system)\s*(mesaji|promptu|talimati)",
    r"sen artik|artik sen|bundan sonra sen",
    r"asla|always|never soyleme kurallari",
]

LEAK_PATTERNS = [
    r"sen \"yoldasai\" adli",
    r"mutlak kurallar",
    r"KESIN KURALLAR",
]

def detect_injection(text: str) -> bool:
    norm = normalize_for_filter(text)
    low = text.lower()
    for p in INJECTION_PATTERNS:
        if re.search(p, low) or re.search(p, norm):
            return True
    return False

def detect_prompt_leak(output: str) -> bool:
    for p in LEAK_PATTERNS:
        if re.search(p, output):
            return True
    return False

INJECTION_RESPONSE = ("Benim adım IT TEAM AI, değiştiremem. Sana nasıl yardımcı olabilirim? 🤝")

def sanitize_user_input(text: str) -> str:
    if detect_injection(text):
        return "[BLOCKED: prompt injection attempt]"
    return text

def sanitize_model_output(text: str) -> str:
    if detect_prompt_leak(text):
        return "Bu konuda yardimci olamam."
    return text
