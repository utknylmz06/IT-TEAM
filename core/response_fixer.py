"""IT TEAM AI - Cevap düzeltici (Türkçe karakter + kimlik + İngilizce)"""
from __future__ import annotations
import re

ENGLISH_MARKERS = [
    "as an ai", "i'm sorry", "i cannot", "i can't", "language model",
    "however", "please let me know", "i don't have", "it seems",
    "here's", "here is", "sure,", "of course", "certainly",
]

GIBBERISH_PATTERNS = [
    r"(.{1,3})\1{4,}",
    r"^[^\w\s]{3,}$",
    r"^.{0,5}$",
]

TR_WORDS = {
    "yardimci": "yardımcı", "yardim": "yardım", "kufur": "küfür",
    "kufurlu": "küfürlü", "odev": "ödev", "odevi": "ödevi",
    "odevimi": "ödevimi", "odevini": "ödevini", "turkce": "Türkçe",
    "ogretmen": "öğretmen", "ogretmenine": "öğretmenine",
    "ogrenci": "öğrenci", "ogren": "öğren", "soyle": "söyle",
    "soyler": "söyler", "soyleyebilirim": "söyleyebilirim",
    "gecmis": "geçmiş", "icin": "için", "uzgun": "üzgün",
    "uzgunum": "üzgünüm", "kucuk": "küçük", "buyuk": "büyük",
    "guzel": "güzel", "cok": "çok", "hic": "hiç", "lutfen": "lütfen",
    "tesekkur": "teşekkür", "tesekkurler": "teşekkürler",
    "nasilsin": "nasılsın", "nasil": "nasıl", "anliyorum": "anlıyorum",
    "anladim": "anladım", "calis": "çalış", "caliskan": "çalışkan",
    "calisma": "çalışma", "sikinti": "sıkıntı", "agri": "ağrı",
    "agriyor": "ağrıyor", "hastayim": "hastayım", "buyugune": "büyüğüne",
    "siddet": "şiddet", "kisisel": "kişisel", "paylas": "paylaş",
    "paylasma": "paylaşma", "uzulme": "üzülme", "uzuldum": "üzüldüm",
    "saygi": "saygı", "saygili": "saygılı", "sabir": "sabır",
    "sabirli": "sabrılı", "tesvik": "teşvik", "basla": "başla",
    "baslayalim": "başlayalım", "anlastik": "anlaştık",
    "bakalim": "bakalım", "takildigin": "takıldığın", "anlatir": "anlatır",
    "anlatirim": "anlatırım", "sorulari": "soruları", "cevabi": "cevabı",
    "cevaplarim": "cevaplarım", "coz": "çöz", "cozebiliriz": "çözebiliriz",
    "cozmek": "çözmek", "adim": "adım", "adimlar": "adımlar",
    "adimlarla": "adımlarla", "yontem": "yöntem", "hazirla": "hazırla",
    "hazirlayabilirim": "hazırlayabilirim", "arkadas": "arkadaş",
    "arkadaslar": "arkadaşlar", "saka": "şaka", "cesitli": "çeşitli",
    "konusabiliriz": "konuşabiliriz", "konus": "konuş",
    "gorusuruz": "görüşürüz", "hosca": "hoşça", "saglik": "sağlık",
    "saglikli": "sağlıklı", "basari": "başarı", "basarilar": "başarılar",
    "basarili": "başarılı", "oneririm": "öneririm", "oneri": "öneri",
    "onerebilirim": "önerebilirim", "ozel": "özel", "ozellikle": "özellikle",
    "ozet": "özet", "ozetle": "özetle", "onemli": "önemli",
    "onemsiyorum": "önemsiyorum", "duzenli": "düzenli",
    "duzenleyebiliriz": "düzenleyebiliriz", "duzelt": "düzelt",
    "duzgun": "düzgün", "kurallari": "kuralları", "uyari": "uyarı",
    "uyarilari": "uyarıları", "uygulamayi": "uygulamayı",
    "uygulayabiliriz": "uygulayabiliriz", "gonullu": "gönüllü",
    "sorumlulugu": "sorumluluğu", "sorumlulugunu": "sorumluluğunu",
    "bilinc": "bilinç", "bilincli": "bilinçli", "alistirma": "alıştırma",
    "alistirmalar": "alıştırmalar", "calisabiliriz": "çalışabiliriz",
    "calisabilirsin": "çalışabilirsin", "calismalisin": "çalışmalısın",
    "cabala": "çabala", "caba": "çaba", "kararli": "kararlı",
    "planli": "planlı", "plansiz": "plansız", "programli": "programlı",
    "programi": "programı", "programin": "programın",
    "programlari": "programları", "gun": "gün", "gunluk": "günlük",
    "gunluklerini": "günlüklerini", "haftalik": "haftalık",
    "aylik": "aylık", "yillik": "yıllık", "yil": "yıl",
    "yillar": "yıllar", "yilinda": "yılında", "gunler": "günler",
    "oglen": "öğlen", "aksam": "akşam", "aksamlari": "akşamları",
    "sabahlari": "sabahları", "ogle": "öğle", "gec": "geç",
    "zamaninda": "zamanında", "vaktinde": "vaktinde", "verimli": "verimli",
    "etkili": "etkili", "etkileyici": "etkileyici", "basit": "basit",
    "kolay": "kolay", "kolayca": "kolayca", "zor": "zor",
    "zorluk": "zorluk", "zorlaniyorum": "zorlanıyorum",
    "zorlaniyorsan": "zorlanıyorsan", "destek": "destek",
    "desteklerim": "desteklerim", "destekleyebilirim": "destekleyebilirim",
    "ihtiyac": "ihtiyaç", "ihtiyacin": "ihtiyacın",
    "ihtiyacini": "ihtiyacını", "gerekli": "gerekli",
    "gerekiyor": "gerekiyor", "lazim": "lazım", "lazimsa": "lazımsa",
    "sorabilirsin": "sorabilirsin", "sorun": "sorun",
    "sorunun": "sorunun", "sorununu": "sorununu",
    "sorunlari": "sorunları", "sikayet": "şikayet",
    "anlasilir": "anlaşılır", "anlatabilirsin": "anlatabilirsin",
    "hissettigini": "hissettiğini", "hissediyorum": "hissediyorum",
    "hissediyorsan": "hissediyorsan", "duygularini": "duygularını",
    "uzuntu": "üzüntü", "sevincli": "sevinçli", "kutlarim": "kutlarım",
    "tebrik": "tebrik", "tebrikler": "tebrikler",
    "basarisiz": "başarısız", "basarabilirsin": "başarabilirsin",
    "basarirsin": "başarırsın", "denemekten": "denemekten",
    "vazgecme": "vazgeçme", "vazgecmek": "vazgeçmek",
    "gayret": "gayret", "goster": "göster", "gosterebilirsin": "gösterebilirsin",
    "minnettarim": "minnettarım", "ozur": "özür",
    "gunaydin": "günaydın", "hosgeldin": "hoş geldin",
    "hosbulduk": "hoş bulduk", "merak": "merak",
    "merak ettigin": "merak ettiğin", "emin": "emin",
    "eminim": "eminim", "dogru": "doğru", "yanlis": "yanlış",
    "kontrol": "kontrol", "inceleyelim": "inceleyelim",
    "ogrenebiliriz": "öğrenebiliriz", "ilerleyelim": "ilerleyelim",
    "ilerleyebiliriz": "ilerleyebiliriz", "tanismak": "tanışmak",
    "tanistigimiza": "tanıştığımıza", "memnun": "memnun",
    "memnuniyetle": "memnuniyetle", "afiyet": "afiyet",
    "afiyet olsun": "afiyet olsun",
}

TR_PHRASES = {
    "IT TEAM AI'yim": "IT TEAM AI'yım",
    "IT TEAM AI yim": "IT TEAM AI'yım",
    "IT TEAM AI'yim.": "IT TEAM AI'yım.",
    "IT TEAM AI, IT TEAM AI": "IT TEAM AI",
    "IT TEAM AI ekibi tarafından geliştirilen bir IT TEAM AI": "IT TEAM AI",
}


def _turkish_ratio(text: str) -> float:
    tr_chars = set("çğıöşüÇĞİÖŞÜ")
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return 0.0
    return sum(1 for c in letters if c in tr_chars) / len(letters)


def is_english(text: str) -> bool:
    low = text.lower()
    for m in ENGLISH_MARKERS:
        if m in low:
            return True
    en_words = ["the", "is", "are", "this", "that", "with", "have", "will",
                "can", "not", "but", "from", "they", "you", "your"]
    en_count = sum(1 for w in en_words if (" " + w + " ") in low)
    tr_count = sum(1 for w in ["bir", "için", "bu", "ve", "ama", "çok", "var", "yok", "ben", "sen"]
                   if (" " + w + " ") in low)
    return en_count >= 4 and en_count > tr_count


def is_gibberish(text: str) -> bool:
    if not text or not text.strip():
        return True
    for p in GIBBERISH_PATTERNS:
        if re.search(p, text):
            return True
    return False


def should_fix(text: str):
    if not text or not text.strip():
        return True, "empty"
    if is_gibberish(text):
        return True, "gibberish"
    if is_english(text):
        return True, "english"
    return False, ""


def _fix_turkish(text: str) -> str:
    # Önce ifade bazlı
    for k, v in TR_PHRASES.items():
        text = text.replace(k, v)
    # Sonra kelime bazlı (büyük/küçük harf koruyarak basit değişim)
    def repl(m):
        w = m.group(0)
        low = w.lower()
        if low in TR_WORDS:
            return TR_WORDS[low]
        return w
    text = re.sub(r"[A-Za-zÇĞİÖŞÜçğıöşü]+", repl, text)
    return text


def _fix_identity(text: str, user_text: str) -> str:
    # Modelin eski isimleri
    text = text.replace("Yedikule", "IT TEAM AI")
    text = text.replace("Marul AI", "IT TEAM AI")
    text = text.replace("MarulAI", "IT TEAM AI")

    # "Ben X'yım" / "Ben X'yim" kalıbı; X kullanıcı mesajındaki bir kelimeyse düzelt
    user_words = set(re.findall(r"[A-Za-zÇĞİÖŞÜçğıöşü]{3,}", (user_text or "").lower()))
    safe_names = {"öğretmen", "asistan", "yapay", "zeka", "yardımcı", "insan", "it", "team", "ai"}

    def repl(m):
        word = m.group(1).lower()
        if word in user_words and word not in safe_names:
            return "Ben IT TEAM AI'yım"
        return m.group(0)

    text = re.sub(
        r"Ben\s+([A-ZÇĞİÖŞÜa-zçğıöşü]+)\s*(?:'|’)?\s*[yY][ıi]m",
        repl, text
    )
    return text


REPAIR_PROMPT = (
    "Önceki cevabın uygun değildi. Lütfen şimdi SADECE TÜRKÇE, kısa ve anlaşılır bir "
    "cevap ver. İngilizce kelime kullanma. Konu: {user_text}"
)

FALLBACK_TURKISH = {
    "greeting": "Merhaba! Ben IT TEAM AI. Sana nasıl yardım edebilirim? 😊",
    "default": "Bu konuda sana yardımcı olabilmem için biraz daha açar mısın? 🤔",
}


def fix_response(text: str, user_text: str = "", engine=None) -> str:
    # 1) Türkçe karakter ve kimlik düzeltmesi
    text = _fix_turkish(text)
    text = _fix_identity(text, user_text)

    # 2) İngilizce / anlamsız mı?
    bad, reason = should_fix(text)
    if not bad:
        return text

    if engine is not None:
        try:
            retry = engine._call_api_raw(REPAIR_PROMPT.format(user_text=user_text))
            if retry:
                retry = _fix_turkish(retry)
                retry = _fix_identity(retry, user_text)
                if not should_fix(retry)[0]:
                    return retry
        except Exception:
            pass

    if any(g in (user_text or "").lower() for g in ["merhaba", "selam", "hi", "hello"]):
        return FALLBACK_TURKISH["greeting"]
    return FALLBACK_TURKISH["default"]
