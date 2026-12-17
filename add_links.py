# -*- coding: utf-8 -*-
"""
Add entity-link hyperlinks to game terms across ALL character creation steps.
Processes Steps 1-7, skipping lore text blocks.
"""
import re
import sys

file_path = r"d:\Work\15\index.html"

with open(file_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

skill_tip = "Раздел Умений ещё не добавлен"
lang_tip = "Раздел Языков ещё не добавлен"
talent_tip = "Раздел Талантов ещё не добавлен"
equip_tip = "Раздел Снаряжения ещё не добавлен"
char_tip = "Раздел Характеристик ещё не добавлен"

def replace_term(text, term, tooltip):
    """Replace term in text with entity-link, avoiding already-linked text."""
    escaped = re.escape(term)
    # Don't match if preceded by "> (inside a tag content already linked)
    # Don't match if followed by </a>
    pattern = r'(?<!>)(' + escaped + r')(?!</a>)'
    replacement = f'<a href="#" class="entity-link" data-tooltip="{tooltip}">\\1</a>'
    return re.sub(pattern, replacement, text)

# === TERM LISTS (longest first to avoid partial matches) ===

# Skills
skills = [
    'Common Lore (Imperial Creed)', 'Common Lore (Imperial Military)',
    'Common Lore (Techno-Arcana)', 'Common Lore (Underworld)',
    'Common Lore (Imperium)', 'Common Lore (Void)',
    'Scholastic Lore (History and Legend)', 'Scholastic Lore (Tactica Imperialis)',
    'Scholastic Lore (Politicum)', 'Scholastic Lore (на выбор)',
    'Forbidden Lore (Techno-Arcana)', 'Forbidden Lore (The Warp)',
    'Forbidden Lore (Heresy/Warp)', 'Forbidden Lore (Heresy/Techno-Arcana)',
    'Forbidden Lore (Heresy)', 'Forbidden Lore (Xenos)',
    'Forbidden Lore (любой)',
    'Navigate (Surface)', 'Navigate (Stellar)',
    'Pilot (Aeronautica)', 'Pilot (Voidship)',
    'Performer (Dancer)', 'Trade (любой)',
    'Sleight of Hand', 'Tech-Use',
    'Athletics', 'Charm', 'Intimidate', 'Medicae', 'Commerce',
    'Linguistics', 'Logic', 'Scrutiny', 'Interrogation', 'Awareness',
    'Deceive', 'Psyniscience', 'Command', 'Acrobatics', 'Stealth',
    'Carouse', 'Security', 'Survival', 'Drive'
]

# Languages
languages = [
    'Воровской Жаргон', 'Корабельный Жаргон', 'Темное Наречие',
    'Техно-Лингва', 'Высокий Готик', 'Низкий Готик'
]

# Talents (longest first)
talents = [
    'Mechadendrite Use (Utility)', 'Minion (Машина; Низший)',
    'Minion (Человек; Низший)', 'Minion (Зверь; Низший)',
    'Resistance (Психические Силы)', 'Resistance (Страх)',
    'Weapon Training (Primitive)', 'Weapon Training (Flame)',
    'Weapon Training (Chain)', 'Weapon Training (Shock)',
    'Weapon Training (Las)', 'Weapon Training (SP)',
    'Armor Training (Medium)', 'Armor Training (Light)',
    'Patrician Contempt (3)', 'Patrician Contempt (1)',
    'Enemy (Адептус Механикус)', 'Enemy (Экклезиархия/Администратум)',
    'By Writ and Foresight', 'Air of Authority',
    'Workaholic', 'Jaded', 'Decadence'
]

# Equipment (longest first)
equipment = [
    'Монозадачный Сервочереп', 'Оптический Мехадендрит',
    'Легкая Панцирная Кираса', 'Укрепленный Комбинезон',
    'Фильтрационные Затычки', 'Паутинная Граната',
    'Штурмовой Дробовик', 'Флотский Пистолет',
    'Нейральный Кнут', 'Импланты Механикус',
    'Огнемет «Мезоа»', 'Боевой Комбинезон',
    'Комби-Инструмент', 'Набедренные Ножны',
    'Кольцо с Печаткой', 'Рабский Ошейник',
    'Фамильный Герб', 'Легкий Флак Шлем',
    'Кожаный Доспех', 'Наручный Хроно',
    'Шоковая Палица', 'Метательных Ножей',
    'Боевая Маска', 'Боевой Молот', 'Имперская Роба',
    'Флак Униформа', 'Флак Доспех', 'Стаб Револьвер',
    'Стаб Пистолет', 'Авто Пистолет', 'Короткий Меч',
    'Цепной Меч', 'Гарпунный Трос', 'Флак Плащ',
    'Флак Шлем', 'Маг-Сапоги', 'Громкоговоритель',
    'Ручная Пушка', 'Пси Фокус', 'Бионическая Рука',
    'Бионическая Нога', 'Магнокуляры', 'Вокс Бусина',
    'Инфопланшет', 'Светосфера', 'Лазпистолет',
    'Боевой Нож', 'Бандольер', 'Пачка Лхо',
    'Пилотопор', 'Ребризер', 'Наручники',
    'Авто Перо', 'Мед-Кит', 'Инъектор',
    'Пиломеч', 'Автоган', 'Лазган', 'Ауспекс',
    'Ремень', 'Рюкзак', 'Фонарь', 'Рекаф',
    'Электу', 'Посох', 'Кинжал', 'Обскуры',
    'Кнут', 'Меч', 'Бола', 'Хроно',
    'Детокса', 'Тиска', 'Стимма', 'Стимм'
]

# Characteristics (longest first)
characteristics = [
    'Ballistic Skill Bonus', 'Weapon Skill Bonus', 'Willpower Bonus',
    'Perception Bonus', 'Fellowship Bonus', 'Intelligence Bonus',
    'Toughness Bonus', 'Strength Bonus', 'Agility Bonus',
    'Ballistic Skill', 'Weapon Skill',
    'Intelligence', 'Perception', 'Willpower', 'Fellowship',
    'Toughness', 'Strength', 'Agility'
]

# === LINE CONTEXT MARKERS ===

# Lines where we link skills
skill_markers = ['Стартовые Умения:</strong>', 'Умения:</strong>']
# Lines where we link languages
lang_markers = ['Стартовые Языки:</strong>', 'Языки:</strong>']
# Lines where we link talents
talent_markers = ['Стартовые Таланты:</strong>', 'Таланты:</strong>']
# Lines where we link equipment
equip_markers = ['Стартовое Снаряжение:</strong>', 'Снаряжение:</strong>']

# Lines where characteristics should be linked (broader context)
char_context_markers = [
    'Характеристики:</strong>',   # Step 2 origin stat lines
    'Склонности:</strong>',        # Career aptitude lines in Step 5
    'Склонность:</strong>',        # Origin aptitude line
    'Бонус Предыстории',           # Background bonus descriptions
    'Бонус —',                     # Short-form bonus
    'Решимость',                   # Resolve description mentioning WP/Fel bonus
    'Expert at Violence',
    'Sure Kill', 'Preternatural Killer',
    'Follow my Lead', 'Exceptional Leader',
    'Efficient Maneuvers', 'Analyze Enemy', 'Exploit Weakness',
    'Resilient to Harm', 'Threatening Stance',
    'Close Quarters Discipline',
    'The Face of the Law',
    'Slow and Meticulous',
    'The Constant Threat',
]

# Lines where skills/talents appear in Step 4 and other sections
general_skill_talent_markers = [
    'Forbidden Lore', 'Resistance (', 'Peer (',
    'талант ', 'умение ', 'умения ',
    'Ciphers', 'Psyniscience',
]

# === FIND SECTION BOUNDARIES ===
# Process from Step 1 through end of Step 7

start_line = -1
end_line = -1
for i, line in enumerate(lines):
    if '<h2 id="step1-chargen">' in line:
        start_line = i
    if start_line >= 0 and '<!-- REPORT UI -->' in line:
        end_line = i
        break
    if start_line >= 0 and '</div><!-- /main-content -->' in line:
        end_line = i
        break

if start_line == -1 or end_line == -1:
    print(f"ERROR: Could not find section boundaries (start={start_line}, end={end_line})")
    sys.exit(1)

print(f"Processing lines {start_line} to {end_line} (all chargen steps)...")

# Track whether we're inside a lore block
in_lore = False
counts = {'skills': 0, 'langs': 0, 'talents': 0, 'equip': 0, 'chars': 0}

for i in range(start_line, end_line):
    line = lines[i]
    
    # Track lore blocks - skip them entirely
    if '<div class="origin-lore">' in line or '<p class="origin-lore">' in line:
        in_lore = True
    if in_lore:
        if '</div>' in line and '<div class="origin-lore">' not in line:
            in_lore = False
        continue
    
    # Skip lines that already have entity-links (already processed in Step 3)
    # But still process lines that DON'T have links yet
    
    # === SKILLS ===
    if any(m in line for m in skill_markers):
        for skill in skills:
            new_line = replace_term(line, skill, skill_tip)
            if new_line != line:
                counts['skills'] += 1
                line = new_line
        lines[i] = line
        continue
    
    # === LANGUAGES ===
    if any(m in line for m in lang_markers):
        for lang in languages:
            new_line = replace_term(line, lang, lang_tip)
            if new_line != line:
                counts['langs'] += 1
                line = new_line
        lines[i] = line
        continue
    
    # === TALENTS ===
    if any(m in line for m in talent_markers):
        for talent in talents:
            new_line = replace_term(line, talent, talent_tip)
            if new_line != line:
                counts['talents'] += 1
                line = new_line
        lines[i] = line
        continue
    
    # === EQUIPMENT ===
    if any(m in line for m in equip_markers):
        for equip in equipment:
            new_line = replace_term(line, equip, equip_tip)
            if new_line != line:
                counts['equip'] += 1
                line = new_line
        lines[i] = line
        continue
    
    # === CHARACTERISTICS (broader context) ===
    if any(m in line for m in char_context_markers):
        for char in characteristics:
            new_line = replace_term(line, char, char_tip)
            if new_line != line:
                counts['chars'] += 1
                line = new_line
        lines[i] = line
        continue
    
    # === GENERAL: skills and talents in Step 4 list items and other contexts ===
    if any(m in line for m in general_skill_talent_markers):
        for skill in skills:
            new_line = replace_term(line, skill, skill_tip)
            if new_line != line:
                counts['skills'] += 1
                line = new_line
        for talent in talents:
            new_line = replace_term(line, talent, talent_tip)
            if new_line != line:
                counts['talents'] += 1
                line = new_line
        lines[i] = line
        continue

print(f"Replacements:")
print(f"  Skills: {counts['skills']}")
print(f"  Languages: {counts['langs']}")
print(f"  Talents: {counts['talents']}")
print(f"  Equipment: {counts['equip']}")
print(f"  Characteristics: {counts['chars']}")
total = sum(counts.values())
print(f"  Total: {total}")

with open(file_path, 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Done! File saved.")
