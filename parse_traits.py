# -*- coding: utf-8 -*-
"""Parse ЧЕРТЫ section from source and convert to HTML"""
import re

with open(r'd:\Work\15\raw\Rogue Trader БАЗА 0.93.txt', 'r', encoding='utf-8') as f:
    lines = [l.rstrip('\n') for l in f.readlines()]

# Traits section: line 4586 (ЧЕРТЫ) to line 4958 (before ВЕС И РАЗГРУЗКА)
start_idx = 4586 - 1  # 0-indexed
end_idx = 4958 - 1

trait_lines = lines[start_idx:end_idx]
print(f"Traits section: {len(trait_lines)} lines")

# Known trait names (detected from the source)
# Traits are lines that are short, start with uppercase Latin letter, and
# are followed by description text (not by "Tier:" like talents)
KNOWN_TRAITS = [
    'Amorphous', 'Amphibious', 'Apostate Mechanicus Implants', 'Auto-Stabilised',
    'Bestial', 'Big and Clumsy', 'Blind', 'Blunted (X)', 'Brutal Charge (X)',
    'Burrower (X)', "But It's Dark in Here!", 'Crawler', 'Cyborg',
    'Daemonic (X)', 'Daemonic Armament (X/Y)', 'Daemonic Presence (X/Y)',
    'Dark Sight', 'Deadly Natural Weapons (X)', 'Digitigrade (X)',
    'Fast Healer (X)', 'Fear (X)', 'Fearless', 'Flyer (X / Y)',
    'From Beyond', 'Hoverer (X / Y)', 'Incorporeal', 'Low-Light Sight',
    'Machine (X)', 'Mechanicus Implants', 'Mind Lock', 'Monodevotant',
    'Multiple Arms (X)', 'Mutant', 'Natural Armour (X)', 'Natural Weapons (X)',
    'Nimble (X)', 'Phase', 'Possession', 'Psyker', 'Quadruped (X)',
    'Regeneration (X)', 'Sanctioned', 'Scent (X)', 'Size (X)',
    'Sonar Sense', 'Soul Bound', 'Stampede', 'Stuff of Nightmares',
    'Stupid', 'Sturdy', 'Sycophant', 'Touched by the Fates (X)',
    'Toxic (X)', 'Undying', 'Unnatural Characteristic (X)',
    'Unnatural Senses (X)', 'Warp Gifted (X)', 'Warp Instability',
    'Warp Sight', 'Warp Weapons', 'Xenophobe',
]

# Build a set for fast lookup
trait_names_set = set(KNOWN_TRAITS)

def is_trait_name(line):
    """Check if a line is a trait name"""
    return line.strip() in trait_names_set

# Parse traits
traits = []
i = 0

# Skip header "ЧЕРТЫ"
i = 1

# Collect intro text until first trait
intro_lines = []
while i < len(trait_lines):
    if is_trait_name(trait_lines[i]):
        break
    intro_lines.append(trait_lines[i])
    i += 1

# Parse each trait
while i < len(trait_lines):
    if not is_trait_name(trait_lines[i]):
        i += 1
        continue
    
    name = trait_lines[i].strip()
    i += 1
    
    # Collect description lines until next trait
    desc_lines = []
    while i < len(trait_lines) and not is_trait_name(trait_lines[i]):
        desc_lines.append(trait_lines[i])
        i += 1
    
    traits.append({
        'name': name,
        'description': '\n'.join(desc_lines).strip(),
    })

print(f"Parsed {len(traits)} traits")

# === HTML Generation ===

translit = {
    'а':'a','б':'b','в':'v','г':'g','д':'d','е':'e','ё':'e','ж':'zh',
    'з':'z','и':'i','й':'y','к':'k','л':'l','м':'m','н':'n','о':'o',
    'п':'p','р':'r','с':'s','т':'t','у':'u','ф':'f','х':'kh','ц':'ts',
    'ч':'ch','ш':'sh','щ':'shch','ъ':'','ы':'y','ь':'','э':'e','ю':'yu','я':'ya'
}

def make_id(name):
    """Generate HTML id from trait name"""
    # Remove (X), (X/Y), etc for ID
    base = re.sub(r'\s*\([^)]*\)\s*', '', name).strip()
    s = base.lower()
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
    return f'trait-{s}'

def escape_html(text):
    return text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

# Weapon stat table headers
WEAPON_HEADERS = ['Название', 'Тип', 'Range', 'Dmg', 'Pen', 'Свойства', 'Parry*']
WEAPON_HEADERS_WT = ['Название', 'Тип', 'Range', 'Dmg', 'Pen', 'Свойства', 'Wt', 'Rarity']

# Size table rows
SIZE_TABLE_MARKER = 'Таблица: Размеры'
FEAR_TABLE_MARKER = 'Таблица: Рейтинг Страха'

def desc_to_html(desc, trait_name):
    """Convert description to HTML, handling tables properly"""
    if not desc:
        return ''
    
    lines_list = desc.split('\n')
    result = []
    i = 0
    
    while i < len(lines_list):
        line = lines_list[i].strip()
        
        if not line:
            i += 1
            continue
        
        # Check for weapon stat table (7 columns)
        if line == 'Название' and i + 6 < len(lines_list) and lines_list[i+1].strip() == 'Тип':
            # Detect number of header columns
            headers = []
            j = i
            # Read header cells
            while j < len(lines_list) and lines_list[j].strip() in ['Название', 'Тип', 'Range', 'Dmg', 'Pen', 'Свойства', 'Parry*', 'Wt', 'Rarity']:
                headers.append(lines_list[j].strip())
                j += 1
            
            num_cols = len(headers)
            
            # Read data rows (each row = num_cols lines)
            rows = []
            while j < len(lines_list):
                # Check if next num_cols lines form a data row
                # A row starts when the line doesn't match known patterns for "after table" text
                row_cells = []
                valid_row = True
                for k in range(num_cols):
                    if j + k >= len(lines_list):
                        valid_row = False
                        break
                    cell = lines_list[j + k].strip()
                    if not cell and k > 0:
                        cell = '-'
                    row_cells.append(cell)
                
                if not valid_row:
                    break
                
                # Heuristic: first cell of data should be a weapon name (short, capitalized)
                # or we've run into description text
                first_cell = row_cells[0]
                if first_cell.startswith(('Рога ', 'Укус ', 'Копыта ', 'Эта черта', 'Этот Трейт', 'Если ', 'Special:')):
                    break
                
                # Check if this looks like a weapon name
                if len(first_cell) > 60 or (first_cell and first_cell[0].islower() and first_cell not in ['-']):
                    break
                
                rows.append(row_cells)
                j += num_cols
            
            # Generate table HTML
            header_html = ''.join(f'<th>{escape_html(h)}</th>' for h in headers)
            rows_html = ''
            for row in rows:
                cells = ''.join(f'<td>{escape_html(c)}</td>' for c in row)
                rows_html += f'        <tr>{cells}</tr>\n'
            
            result.append(f'<table class="rules-table">\n    <thead><tr>{header_html}</tr></thead>\n    <tbody>\n{rows_html}    </tbody>\n</table>')
            i = j
            continue
        
        # Check for Size table
        if line == SIZE_TABLE_MARKER:
            i += 1
            # Skip header line "Размер и примеры  Модификатор  Попадания  Stealth  SPD"
            # Read until we hit a non-table line
            # Headers
            if i < len(lines_list) and 'Размер и примеры' in lines_list[i].strip():
                i += 1
            # Subheaders
            sub_headers = ['Размер', 'Попадания', 'Stealth', 'SPD']
            if i < len(lines_list) and lines_list[i].strip() in ['Модификатор', 'Попадания']:
                # Skip individual header cells
                while i < len(lines_list) and lines_list[i].strip() in ['Модификатор', 'Попадания', 'Stealth', 'SPD']:
                    i += 1
            
            # Read size table rows (4 cells each: name, mod_hit, mod_stealth, spd)
            size_rows = []
            while i < len(lines_list):
                line_check = lines_list[i].strip()
                if not line_check:
                    i += 1
                    continue
                # Size rows start with size name like "Tiny (-4):" etc
                if re.match(r'^(Tiny|Miniscule|Puny|Scrawny|Average|Hulking|Enormous|Massive|Immense|Monumental|Titanic)', line_check):
                    name_cell = line_check
                    # Read next 3 values
                    vals = []
                    for k in range(1, 4):
                        if i + k < len(lines_list):
                            vals.append(lines_list[i + k].strip())
                    if len(vals) == 3:
                        size_rows.append([name_cell] + vals)
                        i += 4
                    else:
                        break
                else:
                    break
            
            # Generate size table
            result.append('<table class="rules-table">\n    <thead><tr><th>Размер и примеры</th><th>Попадания</th><th>Stealth</th><th>SPD</th></tr></thead>\n    <tbody>')
            for row in size_rows:
                cells = ''.join(f'<td>{escape_html(c)}</td>' for c in row)
                result.append(f'        <tr>{cells}</tr>')
            result.append('    </tbody>\n</table>')
            continue
        
        # Check for Fear rating table
        if line == FEAR_TABLE_MARKER:
            i += 1
            # Skip "Рейтинг Страха" and "Модификатор" headers
            while i < len(lines_list) and lines_list[i].strip() in ['Рейтинг Страха', 'Модификатор']:
                i += 1
            
            fear_rows = []
            while i < len(lines_list):
                line_check = lines_list[i].strip()
                if line_check.startswith('Страх '):
                    name_cell = line_check
                    if i + 1 < len(lines_list):
                        mod = lines_list[i + 1].strip()
                        fear_rows.append([name_cell, mod])
                        i += 2
                    else:
                        break
                else:
                    break
            
            result.append('<table class="rules-table">\n    <thead><tr><th>Рейтинг Страха</th><th>Модификатор</th></tr></thead>\n    <tbody>')
            for row in fear_rows:
                cells = ''.join(f'<td>{escape_html(c)}</td>' for c in row)
                result.append(f'        <tr>{cells}</tr>')
            result.append('    </tbody>\n</table>')
            continue
        
        # Check for Machine trait list items
        if trait_name == 'Machine (X)' and line.startswith(('Не нуждается', 'Иммунитет', 'На персонажа не', 'Не восстанавливает', 'Любые бионические', 'Особая уязвимость', 'Когда персонаж получает', 'Персонаж уменьшает')):
            # Collect list items
            list_items = []
            while i < len(lines_list):
                ll = lines_list[i].strip()
                if not ll:
                    i += 1
                    continue
                # Check if this is still a list item (short, starts with specific patterns)
                if ll.startswith(('Не ', 'Иммунитет', 'На персонажа', 'Любые ', 'Особая ', 'Когда ', 'Персонаж ', '+X ')):
                    list_items.append(ll)
                    i += 1
                else:
                    break
            
            items_html = '\n'.join(f'    <li>{escape_html(item)}</li>' for item in list_items)
            result.append(f'<ul class="rules-list">\n{items_html}\n</ul>')
            continue
        
        # Regular paragraph
        result.append(f'<p>{escape_html(line)}</p>')
        i += 1
    
    return '\n'.join(result)

# Generate HTML
html_parts = []

# Section header and intro
html_parts.append('<h2 id="traits-chapter">Черты</h2>')

# Intro paragraphs
intro_text = '\n'.join(intro_lines).strip()
for para in intro_text.split('\n'):
    para = para.strip()
    if para:
        if para.startswith(('Приобретение черт', 'Описания черт')):
            html_parts.append(f'<h3>{escape_html(para)}</h3>')
        else:
            html_parts.append(f'<p>{escape_html(para)}</p>')

html_parts.append('\n<h3 id="traits-list">Список Черт</h3>\n')

# Each trait
for t in traits:
    tid = make_id(t['name'])
    desc_html = desc_to_html(t['description'], t['name'])
    
    html_parts.append(f'''<details class="origin-block" id="{tid}"><summary class="origin-title">{escape_html(t["name"])}</summary>
<div class="origin-content">
{desc_html}
</div></details>
''')

full_html = '\n'.join(html_parts)

# Write standalone file
with open(r'd:\Work\15\_traits.html', 'w', encoding='utf-8') as f:
    f.write(full_html)

print(f"Generated HTML: {len(full_html)} chars")

# Insert into index.html
with open(r'd:\Work\15\index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Add nav link
nav_addition = '''
    <div class="nav-section">
        <a href="#traits-chapter" class="nav-title">Черты</a>
    </div>'''

content = content.replace(
    '''    <div class="nav-section">
        <a href="#talents-chapter" class="nav-title">Таланты</a>
        <a href="#faith-talents" class="nav-sub">Таланты Веры</a>
    </div>''',
    '''    <div class="nav-section">
        <a href="#talents-chapter" class="nav-title">Таланты</a>
        <a href="#faith-talents" class="nav-sub">Таланты Веры</a>
    </div>''' + nav_addition
)

# Insert before </div><!-- /main-content -->
content = content.replace(
    '</div><!-- /main-content -->',
    '\n' + full_html + '\n\n</div><!-- /main-content -->'
)

with open(r'd:\Work\15\index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Inserted into index.html!")
print("Done!")
