# -*- coding: utf-8 -*-
"""
Process batch 4 reports: add missing hyperlinks.
Uses HTML-aware tokenization to avoid nesting <a> tags.
"""
import re

FILE = r"d:\Work\15\index.html"

with open(FILE, 'r', encoding='utf-8') as f:
    content = f.read()

# ── Phase 1: Fix stat abbreviations in stat-block headers ──
# Convert (S) → (<a href="#strength"...>S</a>) etc., matching WS/BS pattern
abbr_map = {
    'S':  ('strength',  'Мышечная и физическая сила персонажа (Strength)'),
    'T':  ('toughness', 'Здоровье, стойкость и сопротивляемость (Toughness)'),
    'A':  ('agility',   'Скорость, рефлексы и чувство равновесия (Agility)'),
    'I':  ('intelligence', 'Проницательность и сообразительность (Intelligence)'),
    'P':  ('perception', 'Бдительность и острота чувств (Perception)'),
    'WP': ('willpower',  'Ментальная сила и стойкость (Willpower)'),
    'F':  ('fellowship', 'Убедительность и сила личности (Fellowship)'),
}

for abbr, (href, tip) in abbr_map.items():
    old = f'<span class="stat-abbr">({abbr})</span>'
    new = f'<span class="stat-abbr">(<a href="#{href}" class="entity-link" data-tooltip="{tip}">{abbr}</a>)</span>'
    content = content.replace(old, new)
    print(f"  Abbr {abbr} → #{href}")

# ── Phase 2: Define all terms to link ──
# Format: (term_text, href, tooltip)
# Will be sorted longest-first before processing

def T(text, href="#", tooltip="Раздел ещё не добавлен"):
    """Shortcut to create a term tuple."""
    return (text, href, tooltip)

terms = []

# --- Game mechanics with existing sections ---
terms += [
    T("Порог Судьбы", "#fate-points", "Максимальное количество Очков Судьбы"),
    T("Порога Судьбы", "#fate-points", "Максимальное количество Очков Судьбы"),
    T("Степень Успеха", "#degrees", "За каждые 10 разницы между целевым числом и результатом — 1 Степень"),
    T("Степени Провала", "#degrees", "За каждые 10 разницы при провале — 1 Степень Провала"),
    T("Степенями Провала", "#degrees", "За каждые 10 разницы при провале — 1 Степень Провала"),
]

# --- Combat/status terms (no sections yet) ---
terms += [
    T("Критический Урон", tooltip="Раздел Боевых Правил ещё не добавлен"),
    T("Критические Эффекты", tooltip="Раздел Боевых Правил ещё не добавлен"),
    T("Кровотечения", tooltip="Раздел Боевых Правил ещё не добавлен"),
    T("Свободные Атаки", tooltip="Раздел Боевых Правил ещё не добавлен"),
    T("Full Action", tooltip="Раздел Боевых Правил ещё не добавлен"),
    T("Swift Action", tooltip="Раздел Боевых Правил ещё не добавлен"),
    T("Half Action", tooltip="Раздел Боевых Правил ещё не добавлен"),
    T("Free Actions", tooltip="Раздел Боевых Правил ещё не добавлен"),
    T("No Actions", tooltip="Раздел Боевых Правил ещё не добавлен"),
    T("Reactions", tooltip="Раздел Боевых Правил ещё не добавлен"),
    T("Reaction", tooltip="Раздел Боевых Правил ещё не добавлен"),
    T("Полудвижение", tooltip="Раздел Боевых Правил ещё не добавлен"),
    T("Численный Перевес", tooltip="Раздел Боевых Правил ещё не добавлен"),
    T("Инициативу", tooltip="Раздел Боевых Правил ещё не добавлен"),
    T("В Ступоре", tooltip="Состояние: персонаж не может совершать действия"),
    T("Ступоре", tooltip="Состояние: персонаж не может совершать действия"),
    T("Оглушенный", tooltip="Состояние: штраф к действиям"),
    T("Оглушена", tooltip="Состояние: штраф к действиям"),
    T("Беспомощна", tooltip="Состояние: цель не может защищаться"),
    T("Flat-footed", tooltip="Состояние: цель застигнута врасплох"),
    T("Уязвимости", tooltip="Раздел Боевых Правил ещё не добавлен"),
    T("В Упор", tooltip="Дистанция: до 2 метров"),
    T("Короткой дистанции", tooltip="Раздел Боевых Правил ещё не добавлен"),
    T("Раны", tooltip="Раздел ещё не добавлен"),
    T("Pen", tooltip="Пробивная сила — игнорирует указанное количество очков брони"),
    T("Dodge/Parry", tooltip="Раздел Боевых Правил ещё не добавлен"),
    T("Брони", tooltip="Раздел Экипировки ещё не добавлен"),
]

# --- Character creation terms ---
terms += [
    T("Благословение Императора", tooltip="Раздел ещё не добавлен"),
    T("Благословение", tooltip="Раздел ещё не добавлен"),
    T("Интеллект", "#intelligence", "Проницательность и сообразительность (Intelligence)"),
    T("Реквизицию", tooltip="Раздел Экипировки ещё не добавлен"),
    T("Реквизиции", tooltip="Раздел Экипировки ещё не добавлен"),
    T("Священного Масла", tooltip="Раздел Экипировки ещё не добавлен"),
    T("Мутаций", tooltip="Раздел ещё не добавлен"),
    T("Тренированный", tooltip="Уровень владения умением: +0 к тесту"),
    T("Помощи", "#assistance", "Правила оказания помощи при тестах"),
    T("Обычная", "#difficulty", "Сложность теста: +0"),
    T("Бионический протез", tooltip="Раздел Экипировки ещё не добавлен"),
    T("бионическую руку", tooltip="Раздел Экипировки ещё не добавлен"),
    T("Характеристик", "#characteristics", "Девять базовых параметров персонажа"),
    T("Умений", tooltip="Раздел Умений ещё не добавлен"),
    T("Талантов", tooltip="Раздел Талантов ещё не добавлен"),
    T("умения", tooltip="Раздел Умений ещё не добавлен"),
    T("Авангард", tooltip="Раздел Карьер ещё не добавлен"),
    T("Псайкер", tooltip="Раздел Психических Сил ещё не добавлен"),
    T("Minion", tooltip="Раздел ещё не добавлен"),
    T("СУ", "#degrees", "Степени Успеха"),
]

# --- Skills (placeholder links) ---
skill_tip = "Раздел Умений ещё не добавлен"
skills = [
    "Acrobatics", "Scrutiny", "Medicae", "Command", "Commerce", "Deceive",
    "Tech-Use", "Trade", "Linguistics", "Logic", "Security",
    "Navigate (Surface)", "Navigate (Stellar)", "Navigation",
    "Pilot (Aeronautica)", "Pilot (Voidship)", "Pilot", "Navigate",
]
for s in skills:
    terms.append(T(s, tooltip=skill_tip))

# --- Difficulty ---
terms += [
    T("Very Hard", "#difficulty", "Сложность теста: −30"),
]

# --- Rarity terms ---
rarity_tip = "Раздел Экипировки ещё не добавлен"
terms += [
    T("Extremely Rare", tooltip=rarity_tip),
    T("Near Unique", tooltip=rarity_tip),
    T("Very Rare", tooltip=rarity_tip),
    T("Plentiful", tooltip=rarity_tip),
    T("Scarce", tooltip=rarity_tip),
    T("Average", "#difficulty", "Доступность / Сложность: средняя"),
    T("Rare", tooltip=rarity_tip),
]

# --- Weapon categories ---
wep_tip = "Раздел Экипировки ещё не добавлен"
terms += [
    T("Weapon Training", tooltip="Раздел Талантов ещё не добавлен"),
    T("Melee", tooltip=wep_tip),
    T("Thrown", tooltip=wep_tip),
    T("Pistol", tooltip=wep_tip),
    T("Basic", tooltip=wep_tip),
    T("Rifle", tooltip=wep_tip),
    T("Heavy", tooltip=wep_tip),
    T("Легкие Пули", tooltip=wep_tip),
    T("Бронебойных Пуль", tooltip=wep_tip),
    T('Пуль «Дум-дум»', tooltip=wep_tip),
    T("Кольцевой Ускоритель", tooltip=wep_tip),
    T("Косметическая", tooltip="Тип модификации тела"),
    T("Термальная", tooltip="Тип модификации тела"),
]

# --- Organizations ---
org_tip = "Раздел ещё не добавлен"
orgs = [
    ("Экклезиархией", org_tip), ("Экклезиархия", org_tip), ("Экклезиархии", org_tip),
    ("Механикус", org_tip), ("Администратум", org_tip), ("Гвардия", org_tip),
    ("Астропаты", org_tip), ("Пираты", org_tip), ("Криминал", org_tip),
    ("Культы", org_tip), ("Работяги", org_tip), ("Флот", org_tip),
    ("аристократами", org_tip), ("имперскими чиновниками", org_tip),
    ("Высокородный", org_tip), ("Аристократ", org_tip),
    ("Астропатия", "Раздел Психических Сил ещё не добавлен"),
    ("Телепатия", "Раздел Психических Сил ещё не добавлен"),
]
for name, tip in orgs:
    terms.append(T(name, tooltip=tip))

# --- Talents & Traits ---
talent_tip = "Раздел Талантов ещё не добавлен"
talents = [
    # Background traits
    "Quick Draw", "Dark-sight", "Patrician Contempt", "Jaded", "Light Sleeper",
    "Air of Authority", "Warp Witch", "Corrupt Mastery", "Die Hard",
    "Flagellant", "Iron Jaw", "Blessed Scars", "Xenophile", "Lure of the Alien",
    "Soul Bound", "Astral Telepath", "Thought Sending",
    "Barrier of Faith", "Battle Telepath", "Bound to the Highest Power",
    "Emperor's Hands", "Second Sight", "Smite the Foul!", "Soul Ward", "Warp Awareness",
    "Regimented Thought", "Code of Honour", "Well Paid", "Oathbound",
    "Mad Certainty", "Pound of Flesh", "Time Served", "Underground Resources",
    "Insanity Point",
    # Weapon master talents
    "Arms Master", "Cautious Attack", "Devastating Attack",
    "Finger in the Nozzle", "Horde Breaker", "Versatility Strike",
    "Master Blaster", "Spray and Pray",
    # Assassin talents
    "Death From Nowhere", "First Blood", "In For the Kill",
    "Kill Confirmed", "Nowhere to Hide", "Weak Point",
    # Commander talents
    "Fortress of Resolve", "Follow Me!", "Get Back in the Fight!",
    "Duelist", "I Still Need You", "Obey Me!", "Pistol Flair",
    "Too Proud To Show Weakness", "Shield of Allies",
    # Analyst talents
    "Attack Pattern Prediction", "Continuous Analysis", "Cover Mastery",
    "Crippling Strike", "Damage Patterns", "Fresh Target",
    "Persistent Wound", "Sundering Attack", "Swift Analysis",
    # Sage talents
    "Battlefield Master", "Calculated Charm", "Expert's Mastery",
    "Frontier Surveyor", "Gun-Kata Evasion", "Innumerations",
    "Instinctive Piloting", "Logic Bomb", "Strategic Coordination",
    "Target Highlight", "Trusted Patients", "Ultimate Gambit",
    # Vanguard talents
    "Bulwark of Rockrete", "Counter Volley", "Counter Volley Expertise",
    "Improved Taunt", "No Escape", "Second Wind",
    "Stand Behind Me!", "Steel Skin", "Taunt",
    # Misc from reports
    "Enemy",
    "WT",
    "Варп Феноменов",
]
for t in talents:
    terms.append(T(t, tooltip=talent_tip))

# ── Phase 3: Sort terms longest-first to avoid partial matches ──
terms.sort(key=lambda t: -len(t[0]))

# ── Phase 4: HTML-aware replacement ──
# Tokenize: split into HTML tags and text nodes
# Process only text nodes that are NOT inside <a> tags

tag_re = re.compile(r'(<[^>]+>)')
tokens = tag_re.split(content)

in_a = 0  # depth inside <a> tags
total_replacements = 0
term_counts = {}

for i, token in enumerate(tokens):
    if token.startswith('<'):
        # HTML tag — track <a> depth
        if re.match(r'<a[\s>]', token, re.IGNORECASE):
            in_a += 1
        elif token.lower().startswith('</a'):
            in_a = max(0, in_a - 1)
        continue

    if in_a > 0:
        continue  # skip text inside <a> tags

    # This is a text node outside <a> tags — apply replacements
    modified = token
    for term_text, href, tooltip in terms:
        if term_text not in modified:
            continue  # quick skip

        # Build pattern with word boundaries
        # For Russian text, use lookahead/behind for non-word chars
        escaped = re.escape(term_text)

        # Skip if term appears right before ":" (it's a label)
        pattern = re.compile(
            r'(?<![а-яА-ЯёЁa-zA-Z\-])' + escaped + r'(?![а-яА-ЯёЁa-zA-Z\-:])',
            re.IGNORECASE if term_text[0].isupper() and len(term_text) > 3 else 0
        )

        # Special handling for ambiguous short terms
        if term_text in ('Common', 'Basic', 'Heavy', 'Rare'):
            # Don't match if followed by " Lore" or other compound continuations
            pattern = re.compile(
                r'(?<![а-яА-ЯёЁa-zA-Z\-])' + escaped + r'(?! Lore)(?![а-яА-ЯёЁa-zA-Z\-:])'
            )

        if term_text == 'Reaction':
            # Don't match "Reactions" (separate entry)
            pattern = re.compile(r'(?<![а-яА-ЯёЁa-zA-Z\-])Reaction(?!s)(?![а-яА-ЯёЁa-zA-Z\-:])')

        if term_text == 'Navigate':
            # Don't match "Navigate (Surface)" etc. (separate entries)
            pattern = re.compile(r'(?<![а-яА-ЯёЁa-zA-Z\-])Navigate(?! \()(?![а-яА-ЯёЁa-zA-Z\-:])')

        if term_text == 'Pilot':
            pattern = re.compile(r'(?<![а-яА-ЯёЁa-zA-Z\-])Pilot(?! \()(?![а-яА-ЯёЁa-zA-Z\-:])')

        if term_text == 'Enemy':
            # Don't match inside "Analyze Enemy (Half Action)"
            pattern = re.compile(r'(?<![а-яА-ЯёЁa-zA-Z\-])(?<!Analyze )Enemy(?! \(Half)(?![а-яА-ЯёЁa-zA-Z\-:])')

        if term_text == 'Taunt':
            # Don't match "Improved Taunt" (separate entry)
            pattern = re.compile(r'(?<!Improved )(?<![а-яА-ЯёЁa-zA-Z\-])Taunt(?![а-яА-ЯёЁa-zA-Z\-:])')

        if term_text in ('СУ', 'WT'):
            # Very short — exact match only, case sensitive
            pattern = re.compile(r'(?<![а-яА-ЯёЁa-zA-Z])' + escaped + r'(?![а-яА-ЯёЁa-zA-Z])')

        if term_text == 'Раны':
            # Don't link "Раны:" labels or inside "Критический Урон" context
            pattern = re.compile(r'(?<![а-яА-ЯёЁa-zA-Z\-])Раны(?![а-яА-ЯёЁa-zA-Z\-:])')

        if term_text == 'Благословение':
            # Don't match "Благословение Императора" (separate longer entry) or labels
            pattern = re.compile(r'(?<![а-яА-ЯёЁa-zA-Z\-])Благословение(?! Императора)(?![а-яА-ЯёЁa-zA-Z\-:])')

        if term_text in ('Характеристик', 'Умений', 'Талантов', 'умения'):
            # These are generic - only link if not already part of a longer linked term
            pattern = re.compile(r'(?<![а-яА-ЯёЁa-zA-Z\-])' + escaped + r'(?![а-яА-ЯёЁa-zA-Z\-:])')

        link = f'<a href="{href}" class="entity-link" data-tooltip="{tooltip}">{term_text}</a>'

        count = len(pattern.findall(modified))
        if count > 0:
            modified = pattern.sub(link, modified)
            total_replacements += count
            term_counts[term_text] = term_counts.get(term_text, 0) + count

    tokens[i] = modified

content = ''.join(tokens)

# ── Phase 5: Save ──
with open(FILE, 'w', encoding='utf-8') as f:
    f.write(content)

print(f"\n=== Total replacements: {total_replacements} ===")
print(f"Terms linked: {len(term_counts)}")
for term, count in sorted(term_counts.items(), key=lambda x: -x[1]):
    print(f"  {term}: {count}")

# Validate
opens = content.count('<a ')
closes = content.count('</a>')
print(f"\nBalance: {opens} opens, {closes} closes, balanced={opens==closes}")

# Check for nested <a>
nested = re.findall(r'<a [^>]*>[^<]*<a ', content)
print(f"Nested <a> tags: {len(nested)}")
