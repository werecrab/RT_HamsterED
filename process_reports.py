# -*- coding: utf-8 -*-
"""
Process reports: add entity-links for new terms found in reports.
Terms: Усталость, Resistance, Peer, Insanity Points, Corruption Points,
Prophetic Ramblings, Methodological Madman, Hunted by Authority,
Hunted by Underworld, Ciphers, Очко Судьбы, WS/BS abbreviations,
Xenophobe, Brutal Charge, Psy Rating, and other traits/talents.
"""
import re

file_path = r"d:\Work\15\index.html"

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

tip_talent = "Раздел Талантов ещё не добавлен"
tip_trait = "Раздел Черт ещё не добавлен"
tip_skill = "Раздел Умений ещё не добавлен"
tip_rule = "Раздел ещё не добавлен"
tip_char = "Раздел Характеристик ещё не добавлен"

count = 0

def link(text, tooltip):
    return f'<a href="#" class="entity-link" data-tooltip="{tooltip}">{text}</a>'

def replace_all(content, term, tooltip, count):
    """Replace term globally, avoiding already-linked instances and HTML tags."""
    escaped = re.escape(term)
    # Don't match inside tags or already linked
    pattern = r'(?<!>)(?<![-\w])(' + escaped + r')(?![-\w])(?!</a>)(?![^<]*>)'
    replacement = f'<a href="#" class="entity-link" data-tooltip="{tooltip}">\\1</a>'
    new_content, n = re.subn(pattern, replacement, content)
    if n > 0:
        print(f"  {term}: {n} replacements")
        count += n
    return new_content, count

def replace_all_simple(content, term, tooltip, count):
    """Simpler replacement - just avoid already-linked and tag interiors."""
    escaped = re.escape(term)
    pattern = r'(?<!>)(' + escaped + r')(?!</a>)'
    replacement = f'<a href="#" class="entity-link" data-tooltip="{tooltip}">\\1</a>'
    new_content, n = re.subn(pattern, replacement, content)
    if n > 0:
        print(f"  {term}: {n} replacements")
        count += n
    return new_content, count

# === GAME MECHANIC TERMS ===
print("=== Game mechanic terms ===")
content, count = replace_all_simple(content, 'Очко Судьбы', tip_rule, count)
content, count = replace_all_simple(content, 'Insanity Points', tip_rule, count)
content, count = replace_all_simple(content, 'Corruption Points', tip_rule, count)
content, count = replace_all_simple(content, 'Psy Rating', tip_rule, count)

# Усталость - only as standalone word (capital У), not inside other words
pattern = r'(?<!>)(?<![а-яА-Я])(Усталость|Усталости|Усталостью)(?![а-яА-Я])(?!</a>)'
replacement = f'<a href="#" class="entity-link" data-tooltip="{tip_rule}">\\1</a>'
new_content, n = re.subn(pattern, replacement, content)
if n > 0:
    print(f"  Усталость: {n} replacements")
    count += n
    content = new_content

# === TRAITS (Черты) ===
print("\n=== Traits ===")
traits = [
    'Brutal Charge', 'Xenophobe', 'Mechanicus Implants', 'Sanctioned',
    'Unnatural Agility', 'Unnatural Senses', 'Hunted by Authority',
    'Hunted by Underworld', 'Mutant', 'Low-Light Sight',
]
for trait in traits:
    content, count = replace_all(content, trait, tip_trait, count)

# === TALENTS (additional) ===
print("\n=== Additional Talents ===")
add_talents = [
    'Prophetic Ramblings', 'Methodological Madman',
    'Technical Knock', 'Weapon-Tech', 'Strong Minded',
    'Polyglot', 'Sixth Sense', 'Heightened Senses',
    'Sound Constitution',
]
for t in add_talents:
    content, count = replace_all(content, t, tip_talent, count)

# Peer (with various parentheticals) - match "Peer (anything)"
pattern = r'(?<!>)(Peer \([^)]+\))(?!</a>)'
replacement = f'<a href="#" class="entity-link" data-tooltip="{tip_talent}">\\1</a>'
new_content, n = re.subn(pattern, replacement, content)
if n > 0:
    print(f"  Peer (...): {n} replacements")
    count += n
    content = new_content

# Resistance (with various parentheticals) - not already linked
pattern = r'(?<!>)(Resistance \([^)]+\))(?!</a>)'
replacement = f'<a href="#" class="entity-link" data-tooltip="{tip_talent}">\\1</a>'
new_content, n = re.subn(pattern, replacement, content)
if n > 0:
    print(f"  Resistance (...): {n} replacements")
    count += n
    content = new_content

# Hatred (with parenthetical)
pattern = r'(?<!>)(Hatred \([^)]+\))(?!</a>)'
replacement = f'<a href="#" class="entity-link" data-tooltip="{tip_talent}">\\1</a>'
new_content, n = re.subn(pattern, replacement, content)
if n > 0:
    print(f"  Hatred (...): {n} replacements")
    count += n
    content = new_content

# Enemy (with parenthetical) - not already linked
pattern = r'(?<!>)(Enemy \([^)]+\))(?!</a>)'
replacement = f'<a href="#" class="entity-link" data-tooltip="{tip_talent}">\\1</a>'
new_content, n = re.subn(pattern, replacement, content)
if n > 0:
    print(f"  Enemy (...): {n} replacements")
    count += n
    content = new_content

# === SKILLS (additional) ===
print("\n=== Additional Skills ===")
content, count = replace_all(content, 'Ciphers', tip_skill, count)
content, count = replace_all(content, 'Psyniscience', tip_skill, count)

# === CHARACTERISTIC ABBREVIATIONS ===
print("\n=== Characteristic abbreviations ===")
# WS, BS standalone (word boundary) - must be careful not to match inside words
# Match WS/BS only when surrounded by non-word chars or specific patterns
abbrevs = {
    'WS': 'Weapon Skill',
    'BS': 'Ballistic Skill', 
    'WPB': 'Willpower Bonus',
    'BSB': 'Ballistic Skill Bonus',
    'WSB': 'Weapon Skill Bonus',
}

# WS Bonus, BS Bonus patterns
pattern = r'(?<!>)(?<![A-Za-z])(WS Bonus)(?![A-Za-z])(?!</a>)'
replacement = f'<a href="#" class="entity-link" data-tooltip="{tip_char} (Weapon Skill Bonus)">\\1</a>'
new_content, n = re.subn(pattern, replacement, content)
if n > 0:
    print(f"  WS Bonus: {n} replacements")
    count += n
    content = new_content

pattern = r'(?<!>)(?<![A-Za-z])(BS Bonus)(?![A-Za-z])(?!</a>)'
replacement = f'<a href="#" class="entity-link" data-tooltip="{tip_char} (Ballistic Skill Bonus)">\\1</a>'
new_content, n = re.subn(pattern, replacement, content)
if n > 0:
    print(f"  BS Bonus: {n} replacements")
    count += n
    content = new_content

# WPB
pattern = r'(?<!>)(?<![A-Za-z])(WPB)(?![A-Za-z])(?!</a>)'
replacement = f'<a href="#" class="entity-link" data-tooltip="{tip_char} (Willpower Bonus)">\\1</a>'
new_content, n = re.subn(pattern, replacement, content)
if n > 0:
    print(f"  WPB: {n} replacements")
    count += n
    content = new_content

# TB (Toughness Bonus)
pattern = r'(?<!>)(?<![A-Za-z])(TB)(?![A-Za-z])(?!</a>)'
replacement = f'<a href="#" class="entity-link" data-tooltip="{tip_char} (Toughness Bonus)">\\1</a>'
new_content, n = re.subn(pattern, replacement, content)
if n > 0:
    print(f"  TB: {n} replacements")
    count += n
    content = new_content

# WS standalone (not WS Bonus which is already done)
pattern = r'(?<!>)(?<![A-Za-z])(WS)(?! Bonus)(?![A-Za-z])(?!</a>)'
replacement = f'<a href="#" class="entity-link" data-tooltip="{tip_char} (Weapon Skill)">\\1</a>'
new_content, n = re.subn(pattern, replacement, content)
if n > 0:
    print(f"  WS: {n} replacements")
    count += n
    content = new_content

# BS standalone (not BS Bonus which is already done)
pattern = r'(?<!>)(?<![A-Za-z])(BS)(?! Bonus)(?![A-Za-z])(?!</a>)'
replacement = f'<a href="#" class="entity-link" data-tooltip="{tip_char} (Ballistic Skill)">\\1</a>'
new_content, n = re.subn(pattern, replacement, content)
if n > 0:
    print(f"  BS: {n} replacements")
    count += n
    content = new_content

# Int Bonus / Per Bonus (from career descriptions)
pattern = r'(?<!>)(?<![A-Za-z])(Int bonus)(?![A-Za-z])(?!</a>)'
replacement = f'<a href="#" class="entity-link" data-tooltip="{tip_char} (Intelligence Bonus)">\\1</a>'
new_content, n = re.subn(pattern, replacement, content)
if n > 0:
    print(f"  Int bonus: {n} replacements")
    count += n
    content = new_content

pattern = r'(?<!>)(?<![A-Za-z])(Per bonus)(?![A-Za-z])(?!</a>)'
replacement = f'<a href="#" class="entity-link" data-tooltip="{tip_char} (Perception Bonus)">\\1</a>'
new_content, n = re.subn(pattern, replacement, content)
if n > 0:
    print(f"  Per bonus: {n} replacements")
    count += n
    content = new_content

print(f"\n=== TOTAL: {count} new replacements ===")

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("Done! File saved.")
