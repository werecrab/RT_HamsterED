# -*- coding: utf-8 -*-
"""Find and fix all remaining talent links in index.html"""
import re

with open(r'd:\Work\15\index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Extract all talent IDs from the talents section
talent_ids = set(re.findall(r'id="(talent-[^"]+)"', content))
print(f"Available talent IDs: {len(talent_ids)}")

# Build name->id mapping from details blocks
talent_map = {}
for m in re.finditer(r'id="(talent-[^"]+)"><summary class="origin-title">(.+?)\s*<span', content):
    tid = m.group(1)
    name = m.group(2).strip()
    talent_map[name] = tid
    # Also add lowercase version
    talent_map[name.lower()] = tid

# Add special mappings
talent_map['Таланты Веры'] = 'faith-talents'
talent_map['Талантов Веры'] = 'faith-talents'
talent_map['талантов'] = 'talents-chapter'

# Print all talent names for reference
print(f"\nMapped talent names: {len(talent_map)//2}")

# Find ALL remaining placeholder links
pattern = r'<a href="#" class="entity-link" data-tooltip="Раздел Талантов ещё не добавлен">(.+?)</a>'
matches = re.findall(pattern, content)
print(f"\nRemaining placeholder talent links: {len(matches)}")

unique_names = sorted(set(matches))
print(f"Unique names: {len(unique_names)}")

# Try to match each name
def find_talent_id(name):
    # Direct match
    if name in talent_map:
        return talent_map[name]
    
    # Case-insensitive match
    if name.lower() in talent_map:
        return talent_map[name.lower()]
    
    # Specialization match: "Enemy (something)" -> "Enemy"
    if '(' in name:
        base = name.split('(')[0].strip()
        if base in talent_map:
            return talent_map[base]
        if base.lower() in talent_map:
            return talent_map[base.lower()]
    
    # Try matching with slight variations
    # "Mechadendrite Use (Utility)" -> "Mechadendrite Use"
    # "Patrician Contempt (3)" -> "Patrician Contempt"
    for key in talent_map:
        if name.lower().startswith(key.lower()) and key.lower() != name.lower():
            return talent_map[key]
    
    return None

matched = {}
unmatched = []
for name in unique_names:
    tid = find_talent_id(name)
    if tid:
        matched[name] = tid
    else:
        unmatched.append(name)

print(f"\nCan resolve: {len(matched)}")
for name, tid in sorted(matched.items()):
    print(f"  {name} -> #{tid}")

print(f"\nCannot resolve ({len(unmatched)}):")
for name in unmatched:
    print(f"  {name}")

# Apply replacements
count = 0
def replacer(m):
    global count
    name = m.group(1)
    tid = find_talent_id(name)
    if tid:
        count += 1
        return f'<a href="#{tid}" class="entity-link">{name}</a>'
    return m.group(0)

content = re.sub(pattern, replacer, content)
print(f"\nReplaced: {count} links")

with open(r'd:\Work\15\index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Done!")
