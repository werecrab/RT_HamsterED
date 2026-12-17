# -*- coding: utf-8 -*-
"""
Process reports batch 3: Link terms GLOBALLY across the entire document,
not just in specific line contexts. Handles skills, characteristics,
aptitudes, origins, game terms that were missed by context-specific scripts.
"""
import re

file_path = r"d:\Work\15\index.html"

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

tip_skill = "Раздел Умений ещё не добавлен"
tip_char = "Раздел Характеристик ещё не добавлен"
tip_talent = "Раздел Талантов ещё не добавлен"
tip_rule = "Раздел ещё не добавлен"
tip_apt = "Склонность"
tip_origin = "Происхождение"
tip_lang = "Раздел Языков ещё не добавлен"
tip_combat = "Раздел Боевых Правил ещё не добавлен"

count = 0

def do_replace(content, term, tooltip, count_val, word_boundary=True):
    """Replace term globally avoiding already-linked text and tag interiors."""
    escaped = re.escape(term)
    if word_boundary:
        # Avoid matching inside tags or already-linked content
        pattern = r'(?<!>)(?<![-/\w])(' + escaped + r')(?![-\w])(?!</a>)'
    else:
        pattern = r'(?<!>)(' + escaped + r')(?!</a>)'
    replacement = f'<a href="#" class="entity-link" data-tooltip="{tooltip}">\\1</a>'
    new_content, n = re.subn(pattern, replacement, content)
    if n > 0:
        print(f"  {term}: {n}")
        count_val += n
    return new_content, count_val

# === SKILLS (globally, not just in skill lines) ===
print("=== Skills (global) ===")
skills_global = [
    'Charm', 'Commerce', 'Deceive', 'Intimidate', 'Command',
    'Interrogation', 'Scrutiny', 'Survival',
]
for s in skills_global:
    content, count = do_replace(content, s, tip_skill, count)

# Navigate standalone (when followed by space but not by "(")
pattern = r'(?<!>)(?<![A-Za-z])(Navigate)(?! \()(?![A-Za-z])(?!</a>)'
replacement = f'<a href="#" class="entity-link" data-tooltip="{tip_skill}">\\1</a>'
new_content, n = re.subn(pattern, replacement, content)
if n > 0:
    print(f"  Navigate (standalone): {n}")
    count += n
    content = new_content

# "Lore" standalone (like "-5 на Lore")
pattern = r'(?<!>)(?<![A-Za-z])(Lore)(?![A-Za-z(])(?!</a>)'
replacement = f'<a href="#" class="entity-link" data-tooltip="{tip_skill}">\\1</a>'
new_content, n = re.subn(pattern, replacement, content)
if n > 0:
    print(f"  Lore (standalone): {n}")
    count += n
    content = new_content

# === CHARACTERISTICS (global) ===
print("\n=== Characteristics (global) ===")
chars_global = ['Ballistic Skill', 'Weapon Skill', 'Fellowship',
                'Willpower', 'Toughness', 'Strength', 'Agility',
                'Intelligence', 'Perception']
for c in chars_global:
    content, count = do_replace(content, c, tip_char, count)

# === APTITUDES ===
print("\n=== Aptitudes ===")
aptitudes = ['Offence', 'Defence', 'Finesse', 'Fieldcraft', 'Leadership',
             'Knowledge', 'Social', 'Tech', 'Psyker']
for apt in aptitudes:
    content, count = do_replace(content, apt, tip_apt, count)

# "Склонность" / "Склонности" / "склонность" in running text (not in bold labels)
pattern = r'(?<!>)(?<!</strong>)(?<![а-яА-Я])([Сс]клонност[ьией]+)(?![а-яА-Я])(?!</a>)(?!:</strong>)'
replacement = f'<a href="#aptitudes-desc" class="entity-link" data-tooltip="{tip_apt}">\\1</a>'
new_content, n = re.subn(pattern, replacement, content)
if n > 0:
    print(f"  Склонность (variants): {n}")
    count += n
    content = new_content

# === GAME TERMS ===
print("\n=== Game terms ===")
# Очко/Очка/Очков Судьбы - all declensions
pattern = r'(?<!>)(Очк[оаи]\w* Судьбы)(?!</a>)'
replacement = f'<a href="#" class="entity-link" data-tooltip="{tip_rule}">\\1</a>'
new_content, n = re.subn(pattern, replacement, content)
if n > 0:
    print(f"  Очко Судьбы (all forms): {n}")
    count += n
    content = new_content

content, count = do_replace(content, 'Очко Снаряжения', tip_rule, count, False)
# "Очки Снаряжения" too
content, count = do_replace(content, 'Очков Снаряжения', tip_rule, count, False)
content, count = do_replace(content, 'Очки Снаряжения', tip_rule, count, False)

content, count = do_replace(content, 'Фактору Прибыли Династии', tip_rule, count, False)
content, count = do_replace(content, 'Фактор Прибыли', tip_rule, count, False)

content, count = do_replace(content, 'XP', tip_rule, count)
content, count = do_replace(content, 'Half Action', tip_combat, count)
content, count = do_replace(content, 'Степеней Успеха', tip_combat, count, False)
content, count = do_replace(content, 'Степени Успеха', tip_combat, count, False)

content, count = do_replace(content, 'Malignancies', tip_rule, count)
content, count = do_replace(content, 'Mutations', tip_rule, count)
content, count = do_replace(content, 'Талантов Веры', tip_talent, count, False)
content, count = do_replace(content, 'Таланты Веры', tip_talent, count, False)

# Insanity/Corruption standalone (not followed by "Points" which is already linked)
pattern = r'(?<!>)(?<![A-Za-z])(Insanity)(?! Points)(?![A-Za-z])(?!</a>)'
replacement = f'<a href="#" class="entity-link" data-tooltip="{tip_rule}">\\1</a>'
new_content, n = re.subn(pattern, replacement, content)
if n > 0:
    print(f"  Insanity (standalone): {n}")
    count += n
    content = new_content

pattern = r'(?<!>)(?<![A-Za-z])(Corruption)(?! Points)(?![A-Za-z])(?!</a>)'
replacement = f'<a href="#" class="entity-link" data-tooltip="{tip_rule}">\\1</a>'
new_content, n = re.subn(pattern, replacement, content)
if n > 0:
    print(f"  Corruption (standalone): {n}")
    count += n
    content = new_content

# "характеристик/характеристику" etc - lowercase game term reference
pattern = r'(?<!>)(?<![а-яА-Я])(характеристик[уиа]?)(?![а-яА-Я])(?!</a>)'
replacement = f'<a href="#" class="entity-link" data-tooltip="{tip_char}">\\1</a>'
new_content, n = re.subn(pattern, replacement, content)
if n > 0:
    print(f"  характеристик* (lowercase): {n}")
    count += n
    content = new_content

# === TALENTS ===
print("\n=== Talents ===")
# Patrician Contempt without number
pattern = r'(?<!>)(Patrician Contempt)(?! \(\d)(?!</a>)'
replacement = f'<a href="#" class="entity-link" data-tooltip="{tip_talent}">\\1</a>'
new_content, n = re.subn(pattern, replacement, content)
if n > 0:
    print(f"  Patrician Contempt (no number): {n}")
    count += n
    content = new_content

# Peer standalone (not followed by parenthetical, not already linked)
pattern = r'(?<!>)(?<![A-Za-z])(Peer)(?! \()(?![A-Za-z])(?!</a>)'
replacement = f'<a href="#" class="entity-link" data-tooltip="{tip_talent}">\\1</a>'
new_content, n = re.subn(pattern, replacement, content)
if n > 0:
    print(f"  Peer (standalone): {n}")
    count += n
    content = new_content

# === ORIGIN NAMES (cross-references) ===
print("\n=== Origin cross-references ===")
origins = ['Мир Кузница', 'Мутант', 'Чужерожденный']
for o in origins:
    escaped = re.escape(o)
    # Don't link inside <summary> titles
    pattern = r'(?<!>)(?<!class="origin-title">)(' + escaped + r')(?!</a>)(?!</summary>)'
    replacement = f'<a href="#step2-origin" class="entity-link" data-tooltip="{tip_origin}">\\1</a>'
    new_content, n = re.subn(pattern, replacement, content)
    if n > 0:
        print(f"  {o}: {n}")
        count += n
        content = new_content

# === LANGUAGES ===
print("\n=== Languages ===")
content, count = do_replace(content, 'Эльдарского', tip_lang, count)
content, count = do_replace(content, 'Тёмно-Эльдарского', tip_lang, count)

print(f"\n=== TOTAL: {count} new replacements ===")

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("Done! File saved.")
