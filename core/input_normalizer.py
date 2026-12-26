"""IT TEAM AI - Girdi normalizasyonu (anti-bypass)"""
from __future__ import annotations
import re
import unicodedata

TR_MAP = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")


def normalize(text: str) -> str:
    if not text:
        return ""
    text = "".join(
        c for c in text
        if unicodedata.category(c)[0] != "C" or c in "\n\t "
    )
    text = text.lower().translate(TR_MAP)
    text = re.sub(r"([a-z])\1+", r"\1", text)
    text = re.sub(
        r"(?<![a-z0-9])(?:[a-z0-9][\.\-\_\*\s\|\\\/]+){2,}[a-z0-9](?![a-z0-9])",
        lambda m: re.sub(r"[\.\-\_\*\s\|\\\/]+", "", m.group()),
        text,
    )
    text = re.sub(r"([a-z])\1+", r"\1", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def normalize_for_filter(text: str) -> str:
    return normalize(text)


def is_obfuscated(text: str) -> bool:
    return bool(
        re.search(r"\w[\.\-\_\*\s]\w[\.\-\_\*\s]\w", text)
        or re.search(r"(.)\1{1,}", text)
        or any(unicodedata.category(c)[0] == "C" for c in text)
    )
