# -*- coding: utf-8 -*-
"""Fix placeholder talent links in index.html to point to actual talent anchors"""
import re

translit = {
    'а':'a','б':'b','в':'v','г':'g','д':'d','е':'e','ё':'e','ж':'zh',
    'з':'z','и':'i','й':'y','к':'k','л':'l','м':'m','н':'n','о':'o',
    'п':'p','р':'r','с':'s','т':'t','у':'u','ф':'f','х':'kh','ц':'ts',
    'ч':'ch','ш':'sh','щ':'shch','ъ':'','ы':'y','ь':'','э':'e','ю':'yu','я':'ya'
}

def make_id(name):
    s = name.lower()
    result = []
    for c in s:
        if c in translit:
            result.append(translit[c])
        elif c.isascii() and (c.isalnum() or c in ' -'):
            result.append(c)
        elif c == ' ':
            result.append(' ')
    s = ''.join(result)
    s = re.sub(r'[^a-z0-9\s\-]', '', s)
    s = re.sub(r'\s+', '-', s.strip())
    return f'talent-{s}'

with open(r'd:\Work\15\index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Extract talent name->id mapping from generated details blocks
talent_names = {}
for m in re.finditer(r'id="(talent-[^"]+)"><summary class="origin-title">(.+?)\s*<span', content):
    tid = m.group(1)
    name = m.group(2).strip()
    talent_names[name] = tid

print(f"Mapped {len(talent_names)} talent names to IDs")

# Also handle the faith talents section header
talent_names['Таланты Веры'] = 'faith-talents'

def resolve_link(name):
    """Try to resolve a talent name to an anchor ID"""
    # Direct match
    if name in talent_names:
        return talent_names[name]
    
    # Try base name for specializations like 'Enemy (something)'
    if '(' in name:
        base = name.split('(')[0].strip()
        if base in talent_names:
            return talent_names[base]
    
    # Try with make_id to match computed IDs
    computed = make_id(name)
    # Check if this ID exists in HTML
    if f'id="{computed}"' in content:
        return computed
    
    # Handle edge cases
    # "Hatred (любой)" -> Hatred
    # "Resistance (Допрос)" -> Resistance
    # "Weapon Training (Chain)" -> Weapon Training
    # "Peer (Администратум)" -> Peer
    # "Minion (Зверь; Низший)" -> Minion (Зверь; Низший) or base Minion
    
    return None

# Count and replace
pattern = r'<a href="#" class="entity-link" data-tooltip="Раздел Талантов ещё не добавлен">(.+?)</a>'

replaced = 0
unmatched_names = []

def replacer(m):
    global replaced
    name = m.group(1)
    tid = resolve_link(name)
    if tid:
        replaced += 1
        return f'<a href="#{tid}" class="entity-link">{name}</a>'
    else:
        unmatched_names.append(name)
        return m.group(0)  # Keep as-is

content = re.sub(pattern, replacer, content)

# Also fix "Талантов Веры" and "талантов" references
content = content.replace(
    '<a href="#" class="entity-link" data-tooltip="Раздел Талантов ещё не добавлен">Талантов Веры</a>',
    '<a href="#faith-talents" class="entity-link">Талантов Веры</a>'
)
content = content.replace(
    '<a href="#" class="entity-link" data-tooltip="Раздел Талантов ещё не добавлен">талантов</a>',
    '<a href="#talents-chapter" class="entity-link">талантов</a>'
)

print(f"Replaced {replaced} links")
print(f"Unmatched ({len(set(unmatched_names))} unique):")
for name in sorted(set(unmatched_names)):
    print(f"  {name}")

with open(r'd:\Work\15\index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("\nDone!")
