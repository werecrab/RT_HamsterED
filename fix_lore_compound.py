# -*- coding: utf-8 -*-
"""
Fix standalone 'Lore' links that split compound terms.
Convert: Forbidden <a...>Lore</a> (Xenos) → <a...>Forbidden Lore (Xenos)</a>
Also: Scholastic <a...>Lore</a> (X) → <a...>Scholastic Lore (X)</a>
"""
import re

file_path = r"d:\Work\15\index.html"

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Pattern: (Forbidden|Common|Scholastic) <a ...entity-link...>Lore</a> (specialization)
# Replace with: <a ...entity-link... tooltip updated>Forbidden/Common/Scholastic Lore (specialization)</a>
pattern = r'(Forbidden|Common|Scholastic) <a href="#" class="entity-link" data-tooltip="Раздел Умений ещё не добавлен">Lore</a>( \([^)]+\))?'

def replace_compound(m):
    prefix = m.group(1)  # Forbidden/Common/Scholastic
    spec = m.group(2) if m.group(2) else ''  # (specialization) or empty
    full_term = f'{prefix} Lore{spec}'
    return f'<a href="#" class="entity-link" data-tooltip="Раздел Умений ещё не добавлен">{full_term}</a>'

count = len(re.findall(pattern, content))
content = re.sub(pattern, replace_compound, content)
print(f"Fixed {count} standalone Lore → compound Lore links")

# Also fix standalone "Lore" on line 1011 which says "−5 на Lore об Имперском Кредо"
# This one is fine as standalone since it refers to generic Lore skills

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

# Verify balance
opens = content.count('<a ')
closes = content.count('</a>')
print(f"Link balance: {opens} opens, {closes} closes, balanced={opens==closes}")
print("Done!")
