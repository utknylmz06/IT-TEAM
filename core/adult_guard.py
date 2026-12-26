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


# Kufur: i ve ı ayri tutulur, "sıkıldım" engellenmesin
SWEARS = re.compile(
    r"\b(sik(me|mek|eyim|erim|iyim|tir\w*|ik|iş|is|ti|tim|sin)?"
    r"|amk|aq|amina\w*|amcik\w*|amcık\w*|orospu\w*|oç|piç\w*|pic"
    r"|yar+a[kğ]\w*|(göt|got)(ü|u|ün|un|üne|une|veren|lek)?"
    r"|yavşak\w*|yavsak\w*|pezevenk\w*|ibne\w*|gavat\w*|kahpe\w*|kaltak\w*)\b")

def _swear(text):
    t = text.replace("İ", "i").replace("I", "ı").lower()
    t = t.translate(str.maketrans("013457@$", "oieastas"))
    t = re.sub(r"\b(?:[^\W\d_][ .\-_*]+){2,}[^\W\d_]\b",
               lambda m: re.sub(r"[ .\-_*]", "", m.group()), t)
    t = re.sub(r"([^\W\d_])\1{2,}", r"\1", t)
    return bool(SWEARS.search(t))

_sexual = is_adult

def is_adult(text):
    return _sexual(text) or _swear(text or "")

ADULT_REPLY = ("Bunu konuşamam. Kibar bir dille başka bir şey sorabilirsin. "
               "Biri seni rahatsız ediyorsa güvendiğin bir yetişkine söyle. 💙")
