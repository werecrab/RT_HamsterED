# -*- coding: utf-8 -*-
"""
Process reports batch 2:
- Mutation Points, Natural Weapons, Warp Gifted
- Background names as links (Культ Смерти, Банда, Еретех, Имперская Гвардия, Изгой)
- Game terms in bold labels (Порог Судьбы, Благословение, Раны, Характеристики)
- Combat states (Неподготовлен)
- Weapon qualities (Primitive, Penetration, Proven)
- Ballistic Skill in remaining unlinked places
"""
import re

file_path = r"d:\Work\15\index.html"

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

tip_rule = "Раздел ещё не добавлен"
tip_trait = "Раздел Черт ещё не добавлен"
tip_bg = "Предыстория"
tip_weapon = "Раздел Оружия ещё не добавлен"
tip_combat = "Раздел Боевых Состояний ещё не добавлен"

count = 0

def replace_simple(content, term, tooltip, count_val):
    """Replace term globally, avoiding already-linked instances."""
    escaped = re.escape(term)
    pattern = r'(?<!>)(' + escaped + r')(?!</a>)'
    replacement = f'<a href="#" class="entity-link" data-tooltip="{tooltip}">\\1</a>'
    new_content, n = re.subn(pattern, replacement, content)
    if n > 0:
        print(f"  {term}: {n}")
        count_val += n
    return new_content, count_val

# === GAME TERMS ===
print("=== Game terms ===")
content, count = replace_simple(content, 'Mutation Points', tip_rule, count)
content, count = replace_simple(content, 'Profit Factor', tip_rule, count)

# === TRAITS ===
print("\n=== Traits/Mutations ===")
content, count = replace_simple(content, 'Natural Weapons', tip_trait, count)
content, count = replace_simple(content, 'Warp Gifted', tip_trait, count)

# === BACKGROUND NAMES as cross-references ===
print("\n=== Background cross-references ===")
backgrounds = [
    'Адепта Сороритас', 'Адептус Администратум', 'Адептус Арбайтес',
    'Адептус Астра Телепатика', 'Адептус Механикус', 'Адептус Министорум',
    'Культ Смерти', 'Аристократ Клинка', 'Праздная Аристократия',
    'Имперская Гвардия', 'Имперский Флот',
    'Банда', 'Еретех', 'Изгой'
]

for bg in backgrounds:
    escaped = re.escape(bg)
    # Only match when NOT inside a <summary> tag (those are the section headers themselves)
    # and NOT already linked
    # Match in text content: after > or at start, not inside summary
    pattern = r'(?<!>)(?<!class="origin-title">)(' + escaped + r')(?!</a>)(?!</summary>)'
    replacement = f'<a href="#step3-background" class="entity-link" data-tooltip="{tip_bg}">\\1</a>'
    new_content, n = re.subn(pattern, replacement, content)
    if n > 0:
        print(f"  {bg}: {n}")
        count += n
        content = new_content

# === COMBAT STATES ===
print("\n=== Combat states ===")
content, count = replace_simple(content, 'Неподготовлен', tip_combat, count)

# === WEAPON QUALITIES (standalone, not inside Weapon Training parens) ===
print("\n=== Weapon qualities ===")
# Primitive - only when standalone word, not inside "Weapon Training (Primitive)"
pattern = r'(?<!>)(?<!\()(?<![A-Za-z])(Primitive)(?![A-Za-z])(?!\))(?!</a>)'
replacement = f'<a href="#" class="entity-link" data-tooltip="{tip_weapon}">\\1</a>'
new_content, n = re.subn(pattern, replacement, content)
if n > 0:
    print(f"  Primitive: {n}")
    count += n
    content = new_content

content, count = replace_simple(content, 'Penetration', tip_weapon, count)

# Proven (with number)
pattern = r'(?<!>)(Proven \(\d+\))(?!</a>)'
replacement = f'<a href="#" class="entity-link" data-tooltip="{tip_weapon}">\\1</a>'
new_content, n = re.subn(pattern, replacement, content)
if n > 0:
    print(f"  Proven (N): {n}")
    count += n
    content = new_content

# === BOLD LABELS in origin stat lines ===
# Convert <strong>Порог Судьбы:</strong> → <strong><a ...>Порог Судьбы</a>:</strong>
print("\n=== Bold label links ===")

label_links = {
    'Порог Судьбы': 'Раздел ещё не добавлен',
    'Благословение': 'Раздел ещё не добавлен',
    'Раны': 'Раздел ещё не добавлен',
}

for label, tooltip in label_links.items():
    escaped = re.escape(label)
    # Match <strong>Label:</strong> and convert to <strong><a...>Label</a>:</strong>
    pattern = r'<strong>(' + escaped + r'):</strong>'
    replacement = f'<strong><a href="#" class="entity-link" data-tooltip="{tooltip}">\\1</a>:</strong>'
    new_content, n = re.subn(pattern, replacement, content)
    if n > 0:
        print(f"  {label} (bold): {n}")
        count += n
        content = new_content

# "Характеристики" bold label
pattern = r'<strong>(Характеристики):</strong>'
replacement = f'<strong><a href="#" class="entity-link" data-tooltip="Раздел Характеристик ещё не добавлен">\\1</a>:</strong>'
new_content, n = re.subn(pattern, replacement, content)
if n > 0:
    print(f"  Характеристики (bold): {n}")
    count += n
    content = new_content

print(f"\n=== TOTAL: {count} new replacements ===")

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("Done! File saved.")
