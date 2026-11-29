"""Умный поиск «Пуска»: конвертер единиц, таймер, эмодзи/каомодзи, файлы, окна, «погладить Норта».
Чистая логика без GTK — проверяется тестами. Всё лёгкое и с таймаутами: поиск не должен подвисать."""
import json, os, re, shutil, subprocess

# ── конвертер единиц: «5 км в мили», «10 kg to lb», «20 c в f» ──
_UNITS = {  # размерность → {псевдоним: коэффициент к базовой единице}
    "длина": {"мм": .001, "mm": .001, "см": .01, "cm": .01, "м": 1, "m": 1, "км": 1000, "km": 1000,
              "дюйм": .0254, "дюйма": .0254, "дюймов": .0254, "in": .0254, "inch": .0254, "inches": .0254,
              "фут": .3048, "фута": .3048, "футов": .3048, "ft": .3048, "feet": .3048,
              "миля": 1609.344, "мили": 1609.344, "миль": 1609.344, "mi": 1609.344, "mile": 1609.344, "miles": 1609.344,
              "ярд": .9144, "ярдов": .9144, "yd": .9144},
    "масса": {"мг": 1e-6, "mg": 1e-6, "г": .001, "g": .001, "кг": 1, "kg": 1, "т": 1000,
              "фунт": .45359237, "фунта": .45359237, "фунтов": .45359237, "lb": .45359237, "lbs": .45359237,
              "унция": .028349523, "унций": .028349523, "oz": .028349523},
    "объём": {"мл": .001, "ml": .001, "л": 1, "l": 1, "литр": 1, "литров": 1,
              "галлон": 3.785411784, "галлонов": 3.785411784, "gal": 3.785411784},
    "данные": {"б": 1, "байт": 1, "b": 1, "кб": 1024, "kb": 1024, "мб": 1024 ** 2, "mb": 1024 ** 2,
               "гб": 1024 ** 3, "gb": 1024 ** 3, "тб": 1024 ** 4, "tb": 1024 ** 4},
    "время": {"с": 1, "сек": 1, "s": 1, "мин": 60, "min": 60, "ч": 3600, "час": 3600, "часов": 3600, "h": 3600,
              "д": 86400, "дн": 86400, "дней": 86400, "day": 86400, "days": 86400, "нед": 604800, "week": 604800},
}
_TEMP = {"c": "c", "°c": "c", "ц": "c", "цельсий": "c", "f": "f", "°f": "f", "фаренгейт": "f", "k": "k", "к": "k", "кельвин": "k"}
_CONV_RE = re.compile(r"^\s*(-?\d+(?:[.,]\d+)?)\s*(\S+?)\s+(?:в|to|in|->|→|=)\s+(\S+)\s*$", re.I)


def _fmt(v):
    v = round(v, 6)
    return ("%.6f" % v).rstrip("0").rstrip(".") if v != int(v) else str(int(v))


def convert_units(text):
    """→ (число_строкой, единица, подпись) или None."""
    m = _CONV_RE.match(text or "")
    if not m:
        return None
    num = float(m.group(1).replace(",", "."))
    a, b = m.group(2).lower().rstrip("."), m.group(3).lower().rstrip(".")
    if a in _TEMP and b in _TEMP:
        ta, tb = _TEMP[a], _TEMP[b]
        k = num if ta == "k" else (num + 273.15 if ta == "c" else (num - 32) * 5 / 9 + 273.15)
        out = k if tb == "k" else (k - 273.15 if tb == "c" else (k - 273.15) * 9 / 5 + 32)
        return _fmt(out), {"c": "°C", "f": "°F", "k": "K"}[tb], f"{_fmt(num)} {a}"
    for table in _UNITS.values():
        if a in table and b in table:
            return _fmt(num * table[a] / table[b]), m.group(3), f"{_fmt(num)} {m.group(2)}"
    return None


# ── таймер: «таймер 10м», «timer 1ч30м», «через 15 минут» ──
_TIMER_RE = re.compile(r"^\s*(?:таймер|timer|через)\s+(.+?)\s*$", re.I)
_DUR_RE = re.compile(r"(\d+(?:[.,]\d+)?)\s*(ч[^\W\d_]*|h[^\W\d_]*|м[^\W\d_]*|m[^\W\d_]*|с[^\W\d_]*|s[^\W\d_]*)", re.I)


def parse_timer(text):
    """→ секунды (1…86400) или None."""
    m = _TIMER_RE.match(text or "")
    if not m:
        return None
    total, found = 0.0, False
    for n, u in _DUR_RE.findall(m.group(1)):
        n, u = float(n.replace(",", ".")), u.lower()
        total += n * (3600 if u[0] in "чh" else 60 if u[0] in "мm" else 1)
        found = True
    if not found and m.group(1).strip().isdigit():       # «таймер 5» — минуты
        total, found = float(m.group(1)) * 60, True
    return int(total) if found and 1 <= total <= 86400 else None


def human_duration(sec):
    h, r = divmod(int(sec), 3600)
    mi, s = divmod(r, 60)
    return " ".join(x for x in (f"{h} ч" if h else "", f"{mi} мин" if mi else "", f"{s} с" if s else "") if x)


def timer_cmd(sec):
    snd = os.path.expanduser("~/.local/bin/northling-sound")
    return ["sh", "-c", f"sleep {int(sec)}; {snd} timer; notify-send -u critical -a Northling 'Таймер' 'Время вышло ♡'"]


# ── эмодзи и каомодзи (:uwu, :cat) ──
EMOJI = {
    "uwu": "UwU", "owo": "OwO", "nya": "Nya~ ♡", "meow": "=^･ω･^=", "cute": "(◕‿◕)✿", "hug": "(づ｡◕‿‿◕｡)づ",
    "shy": "(⁄ ⁄>⁄ ▽ ⁄<⁄ ⁄)", "happy": "(＾▽＾)", "sparkle": "✧･ﾟ: *✧･ﾟ:*", "shrug": "¯\\_(ツ)_/¯",
    "tableflip": "(╯°□°)╯︵ ┻━┻", "lenny": "( ͡° ͜ʖ ͡°)", "wave": "👋", "heart": "💜", "paw": "🐾", "cat": "🐱",
    "wolf": "🐺", "fox": "🦊", "bunny": "🐰", "sparkles": "✨", "star": "⭐", "blush": "😳", "pleading": "🥺",
    "sob": "😭", "joy": "😂", "think": "🤔", "sleep": "😴", "fire": "🔥", "rainbow": "🌈", "moon": "🌙",
    "coffee": "☕", "pizza": "🍕", "ok": "👌", "thumbs": "👍", "trans": "🏳️‍⚧️", "pride": "🏳️‍🌈", "ribbon": "🎀",
    "tail": "🐾", "gift": "🎁", "party": "🎉", "ghost": "👻", "skull": "💀", "eyes": "👀",
}


def emoji_search(q):
    """q — текст после «:» → [(название, символ)] до 8 штук."""
    q = (q or "").strip().lower()
    hits = [(k, v) for k, v in EMOJI.items() if k.startswith(q)] + [(k, v) for k, v in EMOJI.items() if q in k and not k.startswith(q)]
    return hits[:8]


# ── «погладить Норта» ──
PET_WORDS = {"погладить", "погладь", "pet", "pet north", "мур", "мяу", "nya", "ня", "uwu", "уву", "owo"}
PET_LINES = ["мур ♡", "nya~", "ой, щекотно!", "ещё, ещё!", "(˶ᵔ ᵕ ᵔ˶)", "хвост виляет", "Норт доволен ✧", "uwu", "мррр…"]


# Реплики Норта. Oasis — только настоящие отсылки: названия песен/альбомов и реальные события (без цитат текстов).
NORT_LINES = [
    "what's the story, northling glory? :3",
    "Definitely Maybe: я точно, может быть, всё починю ♡",
    "Don't Look Back in Anger — это просто ещё один ребут",
    "Roll With It~ ✧",
    "Live Forever, northling ✧ (пока не отключат свет)",
    "Be Here Now: закрой лишние вкладки, мур",
    "Supersonic, как твой SSD ✧",
    "Slide Away, лишние окна",
    "Some Might Say, что Arch сложный. Но не мы ♡",
    "Cigarettes & Alcohol? Нет, чай и печеньки ♡",
    "Knebworth '96: две ночи и сотни тысяч людей. А у тебя пока 3 окна ♡",
    "Битва Britpop 1995: Roll With It против Country House. Я всё равно за Oasis ♡",
    "Oasis Live '25 — реюнион всё-таки случился. Мур.",
    "Wonderwall на гитаре сыгран 0 раз за сессию. Пока.",
    "Gallagher Brothers, tabs vs spaces edition",
    "Mad for it! ✧",
]


def is_pet(q):
    return (q or "").strip().lower() in PET_WORDS


# ── файлы: «/резюме» ──
def find_files(q, home=None, limit=8, timeout=1.2):
    q = (q or "").strip()
    if len(q) < 2 or any(c in q for c in "*?[]\\"):
        return []
    home = home or os.path.expanduser("~")
    if shutil.which("fd"):
        cmd = ["fd", "-i", "-d", "6", "--max-results", str(limit), "-F", q, home]
    else:
        cmd = ["find", home, "-maxdepth", "6", "-iname", f"*{q}*", "-not", "-path", "*/.*", "-not", "-path", "*/node_modules/*"]
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout).stdout
    except (subprocess.TimeoutExpired, OSError):
        return []
    return [p for p in out.splitlines() if p][:limit]


# ── открытые окна ──
def find_windows(q, limit=4):
    """→ [(заголовок, класс, адрес, стол)] — окна, где q встречается в заголовке или классе."""
    q = (q or "").strip().lower()
    if len(q) < 2 or not shutil.which("hyprctl"):
        return []
    try:
        data = json.loads(subprocess.run(["hyprctl", "clients", "-j"], capture_output=True, text=True, timeout=0.6).stdout or "[]")
    except (subprocess.TimeoutExpired, OSError, ValueError):
        return []
    out = []
    for c in data:
        if not c.get("mapped", True) or c.get("class", "").startswith("northling"):
            continue
        title, cls = c.get("title", ""), c.get("class", "")
        if q in title.lower() or q in cls.lower():
            out.append((title or cls, cls, c.get("address", ""), (c.get("workspace") or {}).get("id", "")))
    return out[:limit]
