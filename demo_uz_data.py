"""Hand-written Uzbek texts for the demo catalogue (no translation API needed)."""
from __future__ import annotations

import json
import re

GENRES = {
    "Фантастика": "Fantastika",
    "Боевик": "Jangari",
    "Драма": "Drama",
    "Ужасы": "Qo'rqinchli",
    "Исторический боевик": "Tarixiy jangari",
}
COUNTRIES = {
    "США": "AQSh",
    "Великобритания": "Buyuk Britaniya",
    "Канада": "Kanada",
    "Австралия": "Avstraliya",
}

# Russian title -> (Uzbek title, Uzbek description)
MOVIES = {
    "Интерстеллар": ("Interstellar", "Koinot va vaqt bo'ylab epik sayohat: tadqiqotchilar guruhi Yerda resurslar tugayotgan bir paytda insoniyat uchun yangi uy qidiradi."),
    "Марсианин": ("Marsianin", "Astronavt Mark Uotni Marsda yolg'iz qoladi va omon qolish uchun kurashni aqlli, hazilga boy va chuqur insoniy muhandislik tajribasiga aylantiradi."),
    "Бэтмен": ("Betmen", "Bryus Ueynning niqobdagi dastlabki yillari haqida sirli detektiv: Gotem qo'rquvga botadi, Jumboqchi esa shahar yuragidagi chirkinlikni fosh qiladi."),
    "Дюна": ("Dyuna", "Buyuk xonadon vorisi Arrakis cho'l sayyorasi uchun urush markaziga tushib qoladi: bu yerda imperiyaning kelajagi hal bo'ladi va afsona tug'iladi."),
    "Бегущий по лезвию 2049": ("Blade Runner 2049", "Ofitser Key kelajakning mo'rt tartibini buzishi mumkin bo'lgan sirni ochadi va afsonaviy Rik Dekardni izlashga otlanadi."),
    "Человек-паук: Нет пути домой": ("O'rgimchak odam: Uyga yo'l yo'q", "Shaxsi oshkor bo'lgach, Piter Parker doktor Streyndjdan yordam so'raydi, ammo sehr ko'p olamlarga eshik ochib yuboradi."),
    "Мстители: Финал": ("Qasoskorlar: Final", "Marvelning omon qolgan qahramonlari yo'qolganlarni qaytarish va Tanos bilan jangga nuqta qo'yish uchun so'nggi urinishga to'planadi."),
    "Чужой": ("Begona", "Kosmik yuk tashuvchi kema ekipaji yordam so'rab chaqiruv oladi va yopiq kemani tuzoqqa aylantiradigan maxluqqa duch keladi."),
    "Гладиатор II": ("Gladiator II", "Rim dostonining yangi bobi: Kolizeyning voyaga yetgan afsonasi tomoshabinni imperiya fitnalari, arena va ozodlik bahosiga qaytaradi."),
    "Ford против Ferrari": ("Ford Ferrariga qarshi", "Muhandis Kerroll Shelbi va poygachi Ken Mayls Le-Man afsonaviy poygasida Ferrariga bas kela oladigan avtomobil yaratadi."),
    "Оппенгеймер": ("Oppengeymer", "Fizik Robert Oppengeymer va XX asr tarixini o'zgartirgan loyiha hikoyasi: ilmiy g'alaba, axloqiy baho va siyosiy bosim."),
    "Начало": ("Boshlanish", "G'oyalarni o'g'irlash bo'yicha mohir o'g'ri kechirilish imkoniga ega bo'ladi: o'g'irlash o'rniga u birovning tushi tubiga fikr joylashi kerak."),
    "Тёмный рыцарь": ("Qora ritsar", "Betmen, Gordon va Xarvi Dent Gotemni axloq va tartib uchun sinovga aylantirayotgan Jokerni to'xtatishga urinadi."),
    "Аватар": ("Avatar", "Pandorada sobiq dengiz piyoda harbiy topshiriq bilan yangi dunyo o'rtasida qoladi: bu yerda tabiat, madaniyat va sevgi uning tanlovini o'zgartiradi."),
    "Топ Ган: Мэверик": ("Top Gan: Maverik", "Afsonaviy uchuvchi instruktor sifatida qaytib, yangi guruhni deyarli imkonsiz topshiriqqa tayyorlaydi."),
    "Джокер": ("Joker", "Yolg'iz komik Artur Flek shaxsiy og'riq va xo'rlanishni asta-sekin butun Gotem uchun tartibsizlik ramziga aylantiradi."),
    "Безумный Макс: Дорога ярости": ("Telba Maks: G'azab yo'li", "Cho'l bo'ylab postapokaliptik ta'qib: Furiosa va Maks O'lmas Joning zulmiga qarshi chiqadi."),
    "Матрица": ("Matritsa", "Xaker Neo odatiy voqelik simulyatsiya ekanini bilib oladi va insoniyatni uyg'otish kurashiga qo'shiladi."),
    "Стражи Галактики. Часть 3": ("Galaktika qo'riqchilari. 3-qism", "Qo'riqchilar jamoasining so'nggi katta topshirig'i: Raketani qutqarish qahramonning o'tmishini ochadi va oilani sinovdan o'tkazadi."),
    "Довод": ("Tenet", "Agent vaqt faqat oldinga emas, orqaga ham yuradigan topshiriqni oladi: inversiya dunyo kelajagi uchun kurashda qurolga aylanadi."),
    "Одержимость": ("Whiplash", "Yosh barabanchi dirijyorning qattiq ustozligi ostiga tushadi: unga buyuklik qulaylik va qoidalardan muhimroq."),
    "Всё везде и сразу": ("Hamma joyda va bir vaqtda", "Oddiy kir yuvish shoxobchasi egasi to'satdan ko'p olamni qutqarish kaliti bo'lib qoladi: tartibsizlik, oila va o'zini qabul qilish orqali."),
}

_VOW = "аеёиоуыэюя"
_MAP = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "ж": "j", "з": "z", "и": "i", "й": "y",
    "к": "k", "л": "l", "м": "m", "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t",
    "у": "u", "ф": "f", "х": "x", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "sh", "ъ": "'", "ы": "i",
    "ь": "", "э": "e", "ю": "yu", "я": "ya", "ё": "yo",
}


def translit(text: str) -> str:
    out: list[str] = []
    prev = " "
    for ch in text:
        low = ch.lower()
        if low == "е":
            piece = "ye" if prev.lower() in _VOW + " -.'ьъ" else "e"
        else:
            piece = _MAP.get(low, ch)
        out.append(piece.capitalize() if ch.isupper() and piece else piece)
        prev = ch
    return "".join(out)


def uzbek_fields(movie: dict) -> dict[str, str] | None:
    entry = MOVIES.get(movie["title"])
    if entry is None:
        return None
    title, description = entry
    genre = ", ".join(GENRES.get(part.strip(), part.strip()) for part in movie["genre"].split(","))
    country = ", ".join(COUNTRIES.get(part.strip(), part.strip()) for part in movie["country"].split(","))
    cast = [translit(name) for name in json.loads(movie["cast_json"])]
    return {
        "title_uz": title,
        "genre_uz": genre,
        "description_uz": description,
        "country_uz": country,
        "director_uz": translit(movie["director"]),
        "cast_json_uz": json.dumps(cast, ensure_ascii=False),
    }
