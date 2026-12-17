# -*- coding: utf-8 -*-
"""Add hyperlinks to Requirements and Aptitudes in the talents section of index.html"""
import re

with open(r'd:\Work\15\index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# === Build lookup maps ===

# Characteristics -> their IDs
characteristics = {
    'Weapon Skill': 'weapon-skill',
    'Ballistic Skill': 'ballistic-skill',
    'Strength': 'strength',
    'Toughness': 'toughness',
    'Agility': 'agility',
    'Intelligence': 'intelligence',
    'Perception': 'perception',
    'Willpower': 'willpower',
    'Fellowship': 'fellowship',
}

# Aptitude names -> link targets (characteristics link to their section, others to aptitudes-desc or talents-chapter)
aptitude_targets = {
    'Weapon Skill': 'weapon-skill',
    'Ballistic Skill': 'ballistic-skill',
    'Strength': 'strength',
    'Toughness': 'toughness',
    'Agility': 'agility',
    'Intelligence': 'intelligence',
    'Perception': 'perception',
    'Willpower': 'willpower',
    'Fellowship': 'fellowship',
    'General': 'aptitudes-table',
    'Offence': 'aptitudes-table',
    'Offense': 'aptitudes-table',
    'Defence': 'aptitudes-table',
    'Knowledge': 'aptitudes-table',
    'Fieldcraft': 'aptitudes-table',
    'Social': 'aptitudes-table',
    'Tech': 'aptitudes-table',
    'Finesse': 'aptitudes-table',
    'Leadership': 'aptitudes-table',
    'Faith': 'faith-talents',
}

# Talent name -> ID mapping (from the HTML)
talent_map = {}
for m in re.finditer(r'id="(talent-[^"]+)"><summary class="origin-title">(.+?)\s*<span', content):
    tid = m.group(1)
    name = m.group(2).strip()
    talent_map[name] = tid

# Skill name -> ID mapping
skill_map = {}
for m in re.finditer(r'id="(skill-[^"]+)"><summary class="origin-title">(.+?)\s*[\(<]', content):
    sid = m.group(1)
    name = m.group(2).strip()
    skill_map[name] = sid

# Also add common skill name variations
skill_aliases = {
    'Medicae': 'skill-medicae',
    'Acrobatics': 'skill-acrobatics',
    'Athletics': 'skill-athletics',
    'Awareness': 'skill-awareness',
    'Carouse': 'skill-carouse',
    'Command': 'skill-command',
    'Commerce': 'skill-commerce',
    'Linguistics': 'skill-linguistics',
    'Logic': 'skill-logic',
    'Survival': 'skill-survival',
    'Tech-Use': 'skill-tech-use',
    'Tech Use': 'skill-tech-use',
    'Psyniscience': 'skill-psyniscience',
    'Drive': 'skill-drive',
    'Pilot': 'skill-pilot',
    'Trade': 'skill-trade',
    'Forbidden Lore': 'skill-forbidden-lore',
    'Scholastic Lore': 'skill-scholastic-lore',
    'Common Lore': 'skill-common-lore',
}

print(f"Talent map: {len(talent_map)} entries")
print(f"Skill map: {len(skill_map)} entries")

# === Linking functions ===

def link_aptitude(name):
    """Convert an aptitude name to a hyperlink"""
    name = name.strip()
    if not name:
        return name
    target = aptitude_targets.get(name)
    if target:
        return f'<a href="#{target}" class="entity-link">{name}</a>'
    return name

def link_requirement_item(item):
    """Convert a single requirement item to a hyperlink if possible"""
    item = item.strip()
    if not item or item == '-' or item == 'None':
        return item
    
    # Already has a link?
    if '<a ' in item:
        return item
    
    # Characteristic with value: "Fellowship 35", "Weapon Skill 40"
    char_match = re.match(r'^(Weapon Skill|Ballistic Skill|Strength|Toughness|Agility|Intelligence|Perception|Willpower|Fellowship)\s+(\d+)$', item)
    if char_match:
        char_name = char_match.group(1)
        char_val = char_match.group(2)
        cid = characteristics[char_name]
        return f'<a href="#{cid}" class="entity-link">{char_name}</a> {char_val}'
    
    # "Characteristic X или Characteristic Y" pattern
    or_match = re.match(r'^(Weapon Skill|Ballistic Skill|Strength|Toughness|Agility|Intelligence|Perception|Willpower|Fellowship)\s+(\d+)\s+или\s+(Weapon Skill|Ballistic Skill|Strength|Toughness|Agility|Intelligence|Perception|Willpower|Fellowship)\s+(\d+)$', item)
    if or_match:
        c1, v1, c2, v2 = or_match.groups()
        return f'<a href="#{characteristics[c1]}" class="entity-link">{c1}</a> {v1} или <a href="#{characteristics[c2]}" class="entity-link">{c2}</a> {v2}'
    
    # "Char X или Char Y; Char Z" pattern
    semi_or_match = re.match(r'^(Weapon Skill|Ballistic Skill|Strength|Toughness|Agility|Intelligence|Perception|Willpower|Fellowship)\s+(\d+)\s+или\s+(Weapon Skill|Ballistic Skill|Strength|Toughness|Agility|Intelligence|Perception|Willpower|Fellowship)\s+(\d+);\s*(Weapon Skill|Ballistic Skill|Strength|Toughness|Agility|Intelligence|Perception|Willpower|Fellowship)\s+(\d+)$', item)
    if semi_or_match:
        c1, v1, c2, v2, c3, v3 = semi_or_match.groups()
        return f'<a href="#{characteristics[c1]}" class="entity-link">{c1}</a> {v1} или <a href="#{characteristics[c2]}" class="entity-link">{c2}</a> {v2}; <a href="#{characteristics[c3]}" class="entity-link">{c3}</a> {v3}'
    
    # Talent names (exact match)
    if item in talent_map:
        return f'<a href="#{talent_map[item]}" class="entity-link">{item}</a>'
    
    # Talent with specialization: "Resistance (Страх)"
    if '(' in item and item.split('(')[0].strip() in talent_map:
        base = item.split('(')[0].strip()
        return f'<a href="#{talent_map[base]}" class="entity-link">{item}</a>'
    
    # Talent names that might differ slightly: "Two Weapon Wielder" vs "Two-Weapon Wielder"
    item_normalized = item.replace(' ', '-')
    if item_normalized in talent_map:
        return f'<a href="#{talent_map[item_normalized]}" class="entity-link">{item}</a>'
    item_normalized2 = item.replace('-', ' ')
    if item_normalized2 in talent_map:
        return f'<a href="#{talent_map[item_normalized2]}" class="entity-link">{item}</a>'
    
    # Skill with bonus: "Tech-Use +10", "Awareness +20", "Command +0"
    skill_match = re.match(r'^([A-Za-z\-\s]+?)(?:\s*\([^)]*\))?\s*(\+\d+|\+0)$', item)
    if skill_match:
        skill_name = skill_match.group(0).split('+')[0].split('(')[0].strip()
        # Check skill aliases
        if skill_name in skill_aliases:
            return f'<a href="#{skill_aliases[skill_name]}" class="entity-link">{item}</a>'
        # Try direct skill map
        for sname, sid in skill_map.items():
            if skill_name.lower() == sname.lower():
                return f'<a href="#{sid}" class="entity-link">{item}</a>'
    
    # Plain skill name without bonus
    if item in skill_aliases:
        return f'<a href="#{skill_aliases[item]}" class="entity-link">{item}</a>'
    
    # "Psy Rating X+" or "Psy rating"
    if item.lower().startswith('psy rat'):
        return item  # no section for this yet
    
    # "Forbidden Lore(...)" patterns
    fl_match = re.match(r'^(Forbidden Lore|Common Lore|Scholastic Lore)\s*\(([^)]+)\)\s*(.*)$', item)
    if fl_match:
        lore_type = fl_match.group(1)
        if lore_type in skill_aliases:
            return f'<a href="#{skill_aliases[lore_type]}" class="entity-link">{item}</a>'
    
    # "Drive +10 или Survival +10" pattern
    or_skill_match = re.match(r'^([A-Za-z\-]+)\s*(\+\d+)\s+или\s+([A-Za-z\-]+)\s*(\+\d+)$', item)
    if or_skill_match:
        s1, b1, s2, b2 = or_skill_match.groups()
        link1 = f'<a href="#{skill_aliases[s1]}" class="entity-link">{s1} {b1}</a>' if s1 in skill_aliases else f'{s1} {b1}'
        link2 = f'<a href="#{skill_aliases[s2]}" class="entity-link">{s2} {b2}</a>' if s2 in skill_aliases else f'{s2} {b2}'
        return f'{link1} или {link2}'
    
    # "Pilot +10 или Survival +10; Intelligence 20"
    complex_match = re.match(r'^([A-Za-z\-]+)\s*(\+\d+)\s+или\s+([A-Za-z\-]+)\s*(\+\d+);\s*(Weapon Skill|Ballistic Skill|Strength|Toughness|Agility|Intelligence|Perception|Willpower|Fellowship)\s+(\d+)$', item)
    if complex_match:
        s1, b1, s2, b2, c1, v1 = complex_match.groups()
        link1 = f'<a href="#{skill_aliases[s1]}" class="entity-link">{s1} {b1}</a>' if s1 in skill_aliases else f'{s1} {b1}'
        link2 = f'<a href="#{skill_aliases[s2]}" class="entity-link">{s2} {b2}</a>' if s2 in skill_aliases else f'{s2} {b2}'
        link3 = f'<a href="#{characteristics[c1]}" class="entity-link">{c1}</a> {v1}'
        return f'{link1} или {link2}; {link3}'
    
    # "черта X или The Flesh is Weak"
    if item.startswith('черта '):
        trait_name = item[6:].strip()
        if trait_name in talent_map:
            return f'черта <a href="#{talent_map[trait_name]}" class="entity-link">{trait_name}</a>'
        return item
    
    # "черта Cyborg или The Flesh is Weak"
    trait_or_match = re.match(r'^черта\s+(.+?)\s+или\s+(.+)$', item)
    if trait_or_match:
        t1, t2 = trait_or_match.groups()
        link1 = f'<a href="#{talent_map[t1]}" class="entity-link">{t1}</a>' if t1 in talent_map else t1
        link2 = f'<a href="#{talent_map[t2]}" class="entity-link">{t2}</a>' if t2 in talent_map else t2
        return f'черта {link1} или {link2}'
    
    return item


def process_aptitudes_field(apt_text):
    """Process an aptitudes string, adding links to each aptitude"""
    # Already has links?
    if '<a ' in apt_text:
        return apt_text
    
    # Handle "X или Y, Z" pattern (e.g. "Ballistic Skill or Weapon Skill, Finesse")
    # Split by comma first, then handle "или"/"or" within each part
    parts = re.split(r',\s*', apt_text)
    linked_parts = []
    for part in parts:
        part = part.strip()
        if ' или ' in part:
            subparts = part.split(' или ')
            linked_sub = [link_aptitude(sp.strip()) for sp in subparts]
            linked_parts.append(' или '.join(linked_sub))
        elif ' or ' in part:
            subparts = part.split(' or ')
            linked_sub = [link_aptitude(sp.strip()) for sp in subparts]
            linked_parts.append(' or '.join(linked_sub))
        else:
            linked_parts.append(link_aptitude(part))
    
    return ', '.join(linked_parts)


def process_requirements_field(req_text):
    """Process a requirements string, adding links to each item"""
    if '<a ' in req_text:
        return req_text
    if not req_text or req_text.strip() == '-':
        return req_text
    
    # Split by comma (but be careful of commas inside parentheses)
    # Use a smarter split
    items = []
    depth = 0
    current = ''
    for ch in req_text:
        if ch == '(':
            depth += 1
            current += ch
        elif ch == ')':
            depth -= 1
            current += ch
        elif ch == ',' and depth == 0:
            items.append(current.strip())
            current = ''
        else:
            current += ch
    if current.strip():
        items.append(current.strip())
    
    # Also handle semicolons as separators (but within items for complex patterns)
    # Don't split on semicolons here - they're handled within link_requirement_item
    
    linked_items = [link_requirement_item(item) for item in items]
    return ', '.join(linked_items)


# === Apply to HTML ===

# Find the talents section (from <h2 id="talents-chapter"> to next <h2 or </div><!-- /main-content -->)
talents_start = content.find('<h2 id="talents-chapter">')
talents_end = content.find('</div><!-- /main-content -->', talents_start)

if talents_start == -1 or talents_end == -1:
    print("ERROR: Could not find talents section!")
    exit(1)

# Work only within the talents section
before = content[:talents_start]
section = content[talents_start:talents_end]
after = content[talents_end:]

# Process Склонность fields
def replace_aptitude(m):
    label = m.group(1)  # "Склонность" or "Склонности"
    text = m.group(2)
    linked = process_aptitudes_field(text)
    return f'<strong>{label}:</strong> {linked}'

section = re.sub(
    r'<strong>(Склонност[ьи]):</strong>\s*(.+?)(?=</p>|<br>|\s*\|)',
    replace_aptitude,
    section
)

# Process Требования fields
def replace_requirements(m):
    text = m.group(1)
    linked = process_requirements_field(text)
    return f'<strong>Требования:</strong> {linked}'

section = re.sub(
    r'<strong>Требования:</strong>\s*(.+?)(?=<br>|</p>)',
    replace_requirements,
    section
)

content = before + section + after

with open(r'd:\Work\15\index.html', 'w', encoding='utf-8') as f:
    f.write(content)

# Count links added
new_links = len(re.findall(r'<a href="#[^"]*" class="entity-link">', section))
print(f"Total entity links in talents section: {new_links}")
print("Done!")
