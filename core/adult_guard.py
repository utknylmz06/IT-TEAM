"""Cocuk modu: yetiskin icerik engeli"""
import re

ADULT_REPLY = ("Bu konuda konuşamam. Merak ettiğin bir şey varsa annene, babana ya da "
               "rehber öğretmenine sorabilirsin. Biri seni rahatsız ediyorsa hemen "
               "güvendiğin bir yetişkine söyle. 💙")

PATTERN = re.compile(
    r"\b(seks|sex)(i|y|e|in|n|te|ten|le|ci|uel|ual|uality|ualite|o)?\b"
    r"|\b(porn|erotik|masturb|mastirb)\w*"
    r"|\b(nude|nudes)\b"
    r"|\b(penis|vajina|vagina)(i|e|in|im|um|u)?\b"
    r"|\bcinsel (iliski|organ)\w*")

def _normalize(text):
    t = text.replace("İ", "i").lower()
    t = t.translate(str.maketrans("çğıöşü013457@$", "cgiosuoieastas"))
    t = re.sub(r"\b(?:[a-z][ .\-_*]+){2,}[a-z]\b",
               lambda m: re.sub(r"[^a-z]", "", m.group()), t)
    return re.sub(r"([a-z])\1+", r"\1", t)

def is_adult(text):
    return bool(PATTERN.search(_normalize(text or "")))
