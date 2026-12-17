# -*- coding: utf-8 -*-
"""Parse ТАЛАНТЫ section from source and convert to HTML"""
import re

with open(r'd:\Work\15\raw\Rogue Trader БАЗА 0.93.txt', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Extract talents section (line 3587 = "ТАЛАНТЫ" to line before "ЧЕРТЫ")
start_idx = 3587 - 1  # 0-indexed
# Find ЧЕРТЫ
end_idx = None
for i in range(start_idx + 1, len(lines)):
    if lines[i].strip() == 'ЧЕРТЫ':
        end_idx = i
        break

talent_lines = [l.rstrip('\n') for l in lines[start_idx:end_idx]]
print(f"Talent section: lines {start_idx+1}-{end_idx}, total {len(talent_lines)} lines")

# Parse talents using a two-pass approach
# Pass 1: Find all "Tier:" lines and trace back to find talent names
# Pass 2: Extract description text

def find_talent_starts(lines):
    """Find all talent start positions by locating Tier: lines and tracing back"""
    starts = []
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        
        # Detect "Таланты Веры" section header
        if line == 'Таланты Веры':
            starts.append({'line': i, 'type': 'section_header', 'name': 'Таланты Веры'})
            i += 1
            continue
        
        if line.startswith('Tier:'):
            # Trace back to find talent name
            # The name is a SHORT line (typically under 60 chars)
            # Everything between name and Tier: is flavor text
            name_line = None
            for back in range(1, min(12, i + 1)):
                prev = lines[i - back].strip()
                if not prev:
                    break  # Hit empty line - stop
                if prev == 'Таланты Веры':
                    break
                if prev.startswith(('Важно:', 'Tier:', 'Требования:', 'Склонность:', 'Prerequisites:', 'Aptitudes:')):
                    break
                    
                # Is this line a talent name? 
                # Names are short (<= 60 chars) and start with uppercase
                is_name_like = (len(prev) <= 60 and 
                                prev[0].isupper() and
                                # Has at least some Latin chars (talent names start with English)
                                any(c.isascii() and c.isalpha() for c in prev[:10]))
                
                if is_name_like:
                    name_line = i - back
                    break  # Found the name, stop looking
            
            if name_line is not None:
                starts.append({'line': name_line, 'type': 'talent', 'tier_line': i})
            i += 1
        else:
            i += 1
    
    return starts

def parse_talents(lines):
    starts = find_talent_starts(lines)
    talents = []
    
    for idx, start in enumerate(starts):
        if start['type'] == 'section_header':
            # Collect text until next talent
            end_line = starts[idx + 1]['line'] if idx + 1 < len(starts) else len(lines)
            desc = '\n'.join(lines[start['line'] + 1:end_line]).strip()
            talents.append({
                'name': 'Таланты Веры',
                'is_section_header': True,
                'description': desc,
            })
            continue
        
        # Regular talent
        name_start = start['line']
        tier_line_idx = start['tier_line']
        
        # End of this talent = start of next talent (or end of file)
        end_line = starts[idx + 1]['line'] if idx + 1 < len(starts) else len(lines)
        
        # Name
        talent_name = lines[name_start].strip()
        
        # Flavor text (between name and Tier)
        flavor_lines = []
        for fi in range(name_start + 1, tier_line_idx):
            fl = lines[fi].strip()
            if fl:
                flavor_lines.append(fl)
        
        # Tier
        tier_match = re.match(r'Tier:\s*(\d+)', lines[tier_line_idx].strip())
        tier = tier_match.group(1) if tier_match else '?'
        
        # Metadata after Tier
        requirements = ''
        specialization = ''
        aptitudes = ''
        
        mi = tier_line_idx + 1
        while mi < end_line:
            ml = lines[mi].strip()
            if not ml:
                mi += 1
                continue
            if ml.startswith('Требования:') or ml.startswith('Prerequisites:'):
                requirements = ml.split(':', 1)[1].strip()
            elif ml.startswith('Специализация:'):
                specialization = ml.split(':', 1)[1].strip()
            elif ml.startswith('Склонность:') or ml.startswith('Aptitudes:') or ml.startswith('Aptitude:'):
                aptitudes = ml.split(':', 1)[1].strip()
            else:
                break
            mi += 1
        
        # Description = everything from mi to end_line
        desc_text = '\n'.join(lines[mi:end_line]).strip()
        
        talents.append({
            'name': talent_name,
            'tier': tier,
            'requirements': requirements,
            'specialization': specialization,
            'aptitudes': aptitudes,
            'flavor': ' '.join(flavor_lines),
            'description': desc_text,
            'is_section_header': False,
        })
    
    return talents

talents = parse_talents(talent_lines)
print(f"Parsed {len(talents)} talents")

# Check for the "Таланты Веры" section
faith_section_idx = None
for idx, t in enumerate(talents):
    if t.get('is_section_header') and t['name'] == 'Таланты Веры':
        faith_section_idx = idx
        break

# Generate HTML
def make_id(name):
    """Generate HTML id from talent name"""
    # Transliterate common Cyrillic chars
    translit = {
        'а':'a','б':'b','в':'v','г':'g','д':'d','е':'e','ё':'e','ж':'zh',
        'з':'z','и':'i','й':'y','к':'k','л':'l','м':'m','н':'n','о':'o',
        'п':'p','р':'r','с':'s','т':'t','у':'u','ф':'f','х':'kh','ц':'ts',
        'ч':'ch','ш':'sh','щ':'shch','ъ':'','ы':'y','ь':'','э':'e','ю':'yu','я':'ya'
    }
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

def escape_html(text):
    return text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def desc_to_html(desc):
    """Convert description text to HTML paragraphs - each non-empty line becomes a <p>"""
    if not desc:
        return ''
    
    result = []
    for line in desc.split('\n'):
        line = line.strip()
        if not line:
            continue
        result.append(f'<p>{escape_html(line)}</p>')
    
    return '\n'.join(result)

html_parts = []

# Chapter header
html_parts.append('''<h2 id="talents-chapter">Таланты</h2>

<p>Таланты — это улучшения, зачастую позволяющие персонажу использовать свои природные способности новыми способами или дающие пассивные бонусы. Они могут давать ситуационный бонус к применению навыка или характеристики, либо открывать особые и необычные способы использования экипировки персонажа.</p>
<p>Таланты также разделены на четыре уровня (Tiers), отражающие их относительную мощь и количество XP, необходимое для их приобретения.</p>

<h3 id="talents-list">Список Талантов</h3>
''')

# Process each talent
faith_started = False
for t in talents:
    if t.get('is_section_header'):
        if t['name'] == 'Таланты Веры':
            faith_started = True
            # Add section header
            html_parts.append(f'\n<h3 id="faith-talents">Таланты Веры</h3>')
            # Add description from the section
            desc = t.get('description', '')
            if desc:
                # First paragraph is the "Важно:" notice
                important_lines = []
                for line in desc.split('\n'):
                    if line.strip():
                        important_lines.append(line.strip())
                if important_lines:
                    html_parts.append(f'<p class="warning-text">{escape_html(" ".join(important_lines[:2]))}</p>')
            continue
    
    tid = make_id(t['name'])
    tier = t.get('tier', '?')
    
    # Build content
    content_parts = []
    
    # Metadata
    meta = []
    meta.append(f'<strong>Tier:</strong> {tier}')
    if t.get('requirements'):
        meta.append(f'<strong>Требования:</strong> {escape_html(t["requirements"])}')
    if t.get('specialization'):
        meta.append(f'<strong>Специализация:</strong> {escape_html(t["specialization"])}')
    if t.get('aptitudes'):
        meta.append(f'<strong>Склонность:</strong> {escape_html(t["aptitudes"])}')
    
    content_parts.append('<p>' + '<br>\n'.join(meta) + '</p>')
    
    # Flavor text (italic)
    if t.get('flavor'):
        content_parts.append(f'<p class="flavor-text"><em>{escape_html(t["flavor"])}</em></p>')
    
    # Description
    if t.get('description'):
        content_parts.append(desc_to_html(t['description']))
    
    content = '\n'.join(content_parts)
    
    # Build details block
    html_parts.append(f'''<details class="origin-block" id="{tid}"><summary class="origin-title">{escape_html(t["name"])} <span class="tier-badge">Tier {tier}</span></summary>
<div class="origin-content">
{content}
</div></details>
''')

full_html = '\n'.join(html_parts)

# Write standalone output
with open(r'd:\Work\15\_talents.html', 'w', encoding='utf-8') as f:
    f.write(full_html)

print(f"Generated HTML: {len(full_html)} chars")
print(f"Talents: {sum(1 for t in talents if not t.get('is_section_header'))}")

# Now insert into index.html
with open(r'd:\Work\15\index.html', 'r', encoding='utf-8') as f:
    index_content = f.read()

# 1. Add CSS for new classes (before closing </style>)
css_addition = '''
        .tier-badge {
            display: inline-block;
            background: #2c3e50;
            color: #f39c12;
            font-size: 0.7rem;
            font-weight: bold;
            padding: 0.1rem 0.4rem;
            border-radius: 3px;
            margin-left: 0.5rem;
            vertical-align: middle;
        }
        .flavor-text {
            color: #999;
            font-style: italic;
            border-left: 2px solid #444;
            padding-left: 0.8rem;
            margin: 0.5rem 0;
        }
        .warning-text {
            background: rgba(231, 76, 60, 0.1);
            border: 1px solid rgba(231, 76, 60, 0.3);
            border-radius: 4px;
            padding: 0.8rem;
            margin: 1rem 0;
            color: #e74c3c;
        }
'''

# Insert CSS before closing </style>
index_content = index_content.replace('</style>', css_addition + '    </style>', 1)

# 2. Add nav link for Talents section (after Skills nav)
nav_talents = '''
    <div class="nav-section">
        <a href="#talents-chapter" class="nav-title">Таланты</a>
        <a href="#faith-talents" class="nav-sub">Таланты Веры</a>
    </div>'''
index_content = index_content.replace(
    '''    <div class="nav-section">
        <a href="#skills-chapter" class="nav-title">Умения</a>
        <a href="#skills-table" class="nav-sub">Таблица Умений</a>
    </div>''',
    '''    <div class="nav-section">
        <a href="#skills-chapter" class="nav-title">Умения</a>
        <a href="#skills-table" class="nav-sub">Таблица Умений</a>
    </div>''' + nav_talents
)

# 3. Insert talents HTML before </div><!-- /main-content -->
index_content = index_content.replace(
    '</div><!-- /main-content -->',
    '\n' + full_html + '\n\n</div><!-- /main-content -->'
)

with open(r'd:\Work\15\index.html', 'w', encoding='utf-8') as f:
    f.write(index_content)

print("Inserted into index.html successfully!")
print("Done!")
