"""Islem sorularinda cevabi soylemeden ipucu ver"""
from __future__ import annotations
import re

OPS = {"x": "*", "×": "*", "*": "*", "çarpı": "*", "+": "+", "artı": "+",
       "-": "-", "eksi": "-", "/": "/", "÷": "/", "bölü": "/"}
EXPR = re.compile(r"(\d+)\s*(x|×|\*|çarpı|\+|artı|-|eksi|/|÷|bölü)\s*(\d+)", re.I)

def make_hint(text):
    """(ipucu, dogru_sonuc) ya da None"""
    m = EXPR.search(text)
    if not m:
        return None
    a, b = int(m[1]), int(m[3])
    op = OPS[m[2].lower()]
    if op == "*":
        if a <= 10 and b <= 20:
            tip = f"Çarpma, aynı sayıyı tekrar tekrar toplamaktır. {a} tane grup çiz, her gruba {b} nokta koy. Sonra hepsini say."
        else:
            tip = f"{b} sayısını onluk ve birliklerine ayır. {a} ile her parçayı ayrı çarp, sonra sonuçları topla."
        result = a * b
    elif op == "+":
        tip = f"{a} sayısından başla ve {b} tane ileri say. Sayılar büyükse önce birlikleri, sonra onlukları topla."
        result = a + b
    elif op == "-":
        tip = f"{a} sayısından başla ve {b} tane geri say. Büyük sayılarda alt alta yazıp birliklerden başla."
        result = a - b
    else:
        if b == 0:
            return "Bir sayı sıfıra bölünemez. Soruyu bir daha kontrol et. 😊", None
        tip = f"{a} nesneyi {b} kişiye teker teker, eşit dağıttığını düşün. Her kişiye kaç tane düşer?"
        result = a // b if a % b == 0 else None
    return "Hadi birlikte yapalım! 💡\n" + tip + "\nSence sonuç kaç? Yaz, kontrol edeyim.", result
