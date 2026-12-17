"""
Process reports from reports_2026-06-24.json
- DELETE reports: unwrap links (keep text, remove <a> tag)
- INCORRECT reports: fix href to point to correct sections
- OTHER reports: handle special cases
"""
import re

with open(r'd:\Work\15\index.html', 'r', encoding='utf-8') as f:
    html = f.read()

original_len = len(html)

# === PHASE 1: Remove self-referential links in stat-block sections ===
# Inside each stat-block div, remove entity-links that reference the same stat

stat_blocks = {
    'weapon-skill': ['Weapon Skill', 'WS'],
    'ballistic-skill': ['Ballistic Skill', 'BS'],
    'strength': ['Strength', 'S'],
    'toughness': ['Toughness', 'T'],
    'agility': ['Agility', 'A'],
    'intelligence': ['Intelligence', 'I'],
    'perception': ['Perception', 'P'],
    'willpower': ['Willpower', 'WP'],
    'fellowship': ['Fellowship', 'F'],
}

count_phase1 = 0
for block_id, terms in stat_blocks.items():
    # Find the stat-block div
    pattern = re.compile(
        r'(<div class="stat-block" id="' + re.escape(block_id) + r'">)(.*?)(</div>)',
        re.DOTALL
    )
    m = pattern.search(html)
    if not m:
        continue
    block_content = m.group(2)
    new_content = block_content
    
    # Remove the abbreviation link in stat-abbr span
    # e.g. (<a href="#" ... >WS</a>) or (<a href="#weapon-skill" ...>WS</a>)
    abbr = terms[1] if len(terms) > 1 else None
    if abbr:
        abbr_pattern = re.compile(
            r'<a\s+href="[^"]*"\s+class="entity-link"\s+data-tooltip="[^"]*">' + re.escape(abbr) + r'</a>'
        )
        new_content_check = abbr_pattern.sub(abbr, new_content)
        if new_content_check != new_content:
            count_phase1 += 1
            new_content = new_content_check
    
    # Remove self-name links (e.g. "Weapon Skill" link inside weapon-skill block)
    name = terms[0]
    name_pattern = re.compile(
        r'<a\s+href="[^"]*"\s+class="entity-link"\s+data-tooltip="[^"]*">' + re.escape(name) + r'</a>'
    )
    new_content_check = name_pattern.sub(name, new_content)
    if new_content_check != new_content:
        count_phase1 += new_content_check != new_content
        new_content = new_content_check
    
    # Remove generic "характеристик*" links and "Agility" etc. references within the block
    char_link_pattern = re.compile(
        r'<a\s+href="#"\s+class="entity-link"\s+data-tooltip="Раздел Характеристик ещё не добавлен">(характеристик\w*)</a>'
    )
    new_content_check = char_link_pattern.sub(r'\1', new_content)
    if new_content_check != new_content:
        count_phase1 += 1
        new_content = new_content_check
    
    if new_content != block_content:
        html = html.replace(m.group(0), m.group(1) + new_content + m.group(3))

print(f'Phase 1 (stat-block self-refs): {count_phase1} fixes')

# === PHASE 2: Remove all "характеристик*" links with placeholder tooltip ===
# These are throughout the ХАРАКТЕРИСТИКИ section and elsewhere
# Pattern: <a href="#" class="entity-link" data-tooltip="Раздел Характеристик ещё не добавлен">характеристик...</a>

char_placeholder_pattern = re.compile(
    r'<a\s+href="#"\s+class="entity-link"\s+data-tooltip="Раздел Характеристик ещё не добавлен(?:\s*\([^)]*\))?">([^<]+)</a>'
)
html_new = char_placeholder_pattern.sub(r'\1', html)
count_phase2 = len(char_placeholder_pattern.findall(html))
html = html_new
print(f'Phase 2 (remove placeholder характеристик links): {count_phase2} fixes')

# === PHASE 3: Remove other "не нужна" links ===
# "умения" and "таланты" links in skills-talents-traits section (with placeholder tooltips)
count_phase3 = 0

# Remove "умения" links with placeholder
pattern = re.compile(r'<a\s+href="#"\s+class="entity-link"\s+data-tooltip="Раздел Умений ещё не добавлен">умения</a>')
html_new = pattern.sub('умения', html)
count_phase3 += len(pattern.findall(html))
html = html_new

# Remove "таланты" links with placeholder
pattern = re.compile(r'<a\s+href="#"\s+class="entity-link"\s+data-tooltip="Раздел Талантов ещё не добавлен">таланты</a>')
html_new = pattern.sub('таланты', html)
count_phase3 += len(pattern.findall(html))
html = html_new

# Remove "Порог Судьбы" / "Порога Судьбы" self-links within fate-points section
# These are links inside section #fate-points that link to #fate-points (self-ref) 
# Pattern: links within the Очки Судьбы section that reference Порог/Порога Судьбы
fate_section_pattern = re.compile(
    r'(<!-- ============ ОЧКИ СУДЬБЫ ============ -->.*?)(?=<!-- ====)',
    re.DOTALL
)
m = fate_section_pattern.search(html)
if m:
    fate_content = m.group(0)
    # Remove Порог Судьбы self-links
    porog_pattern = re.compile(
        r'<a\s+href="#fate-points"\s+class="entity-link"\s+data-tooltip="[^"]*">(Порог[а]?\s+Судьбы)</a>'
    )
    new_fate = porog_pattern.sub(r'\1', fate_content)
    count_phase3 += len(porog_pattern.findall(fate_content))
    html = html.replace(fate_content, new_fate)

# Remove "Обычная" links (difficulty level - not needed as separate link)
pattern = re.compile(r'<a\s+href="[^"]*"\s+class="entity-link"\s+data-tooltip="[^"]*">Обычная</a>')
if pattern.search(html):
    html = pattern.sub('Обычная', html)
    count_phase3 += 1

# Remove "Очки Снаряжения" links in step 6 (self-referential)
pattern = re.compile(r'<a\s+href="#"\s+class="entity-link"\s+data-tooltip="Раздел ещё не добавлен">Очки Снаряжения</a>')
html_new = pattern.sub('Очки Снаряжения', html)
count_phase3 += len(pattern.findall(html))
html = html_new

# Remove "Склонности"/"Склонностей"/"склонность" links that are self-referential in step 6
# (links in the aptitude section pointing to aptitudes-desc should stay, but generic ones removed)
pattern = re.compile(r'<a\s+href="#"\s+class="entity-link"\s+data-tooltip="Раздел ещё не добавлен">(Склонност[а-яё]*|склонност[а-яё]*)</a>')
html_new = pattern.sub(r'\1', html)
count_phase3 += len(pattern.findall(html))
html = html_new

# Remove "Адептус Механикус/Министорум/Астра Телепатика" links that have no target
for term in ['Адептус Механикус', 'Адептус Министорум', 'Адептус Астра Телепатика']:
    pattern = re.compile(r'<a\s+href="#"\s+class="entity-link"\s+data-tooltip="Раздел ещё не добавлен">' + re.escape(term) + r'</a>')
    if pattern.search(html):
        html = pattern.sub(term, html)
        count_phase3 += 1

print(f'Phase 3 (remove other unwanted links): {count_phase3} fixes')

# === PHASE 4: Fix INCORRECT links ===
count_phase4 = 0

# 4a. Fix characteristic names to point to their sections
char_map = {
    'Weapon Skill': ('#weapon-skill', 'Компетентность в ближнем бою'),
    'Ballistic Skill': ('#ballistic-skill', 'Точность стрельбы'),
    'Strength': ('#strength', 'Мышечная и физическая сила'),
    'Toughness': ('#toughness', 'Здоровье и стойкость'),
    'Agility': ('#agility', 'Скорость и рефлексы'),
    'Intelligence': ('#intelligence', 'Проницательность и сообразительность'),
    'Perception': ('#perception', 'Бдительность и острота чувств'),
    'Willpower': ('#willpower', 'Ментальная сила и стойкость'),
    'Fellowship': ('#fellowship', 'Убедительность и сила личности'),
}

# Fix broken links to characteristics (href="#" with wrong tooltip)
for char_name, (href, tooltip) in char_map.items():
    # Fix full name links
    pattern = re.compile(
        r'<a\s+href="#"\s+class="entity-link"\s+data-tooltip="Раздел (?:Характеристик )?ещё не добавлен(?:\s*\([^)]*\))?">' + re.escape(char_name) + r'</a>'
    )
    matches = pattern.findall(html)
    if matches:
        html = pattern.sub(f'<a href="{href}" class="entity-link" data-tooltip="{tooltip}">{char_name}</a>', html)
        count_phase4 += len(matches)

# 4b. Fix abbreviation links (WS, BS, S, T, A, I, P, WP, F, TB, WPB, Int, Per)
abbr_map = {
    'WS': ('#weapon-skill', 'Weapon Skill — компетентность в ближнем бою'),
    'BS': ('#ballistic-skill', 'Ballistic Skill — точность стрельбы'),
    'TB': ('#toughness', 'Toughness Bonus'),
    'WPB': ('#willpower', 'Willpower Bonus'),
    'Int': ('#intelligence', 'Intelligence — проницательность'),
    'Per': ('#perception', 'Perception — бдительность'),
}

for abbr, (href, tooltip) in abbr_map.items():
    pattern = re.compile(
        r'<a\s+href="#"\s+class="entity-link"\s+data-tooltip="[^"]*">' + re.escape(abbr) + r'</a>'
    )
    matches = pattern.findall(html)
    if matches:
        html = pattern.sub(f'<a href="{href}" class="entity-link" data-tooltip="{tooltip}">{abbr}</a>', html)
        count_phase4 += len(matches)

# Also fix "Willpower Bonus" link
pattern = re.compile(r'<a\s+href="#"\s+class="entity-link"\s+data-tooltip="[^"]*">Willpower Bonus</a>')
if pattern.search(html):
    html = pattern.sub('<a href="#willpower" class="entity-link" data-tooltip="Willpower Bonus">Willpower Bonus</a>', html)
    count_phase4 += 1

# 4c. Fix "Очки/Очков/Очка/Очками Судьбы" links to point to #fate-points
fate_terms_pattern = re.compile(
    r'<a\s+href="#"\s+class="entity-link"\s+data-tooltip="Раздел ещё не добавлен">(Очк[а-яё]*\s+Судьбы)</a>'
)
matches = fate_terms_pattern.findall(html)
if matches:
    html = fate_terms_pattern.sub(r'<a href="#fate-points" class="entity-link" data-tooltip="Ресурс для манипулирования ситуацией">\1</a>', html)
    count_phase4 += len(matches)

# Also fix "Очко Судьбы" variant
pattern = re.compile(r'<a\s+href="#"\s+class="entity-link"\s+data-tooltip="[^"]*">(Очк[а-яё]*\s+Судьбы)</a>')
matches = pattern.findall(html)
if matches:
    html = pattern.sub(r'<a href="#fate-points" class="entity-link" data-tooltip="Ресурс для манипулирования ситуацией">\1</a>', html)
    count_phase4 += len(matches)

# 4d. Fix "Степени Успеха" / "Степеней Успеха" links to point to #degrees
pattern = re.compile(
    r'<a\s+href="#"\s+class="entity-link"\s+data-tooltip="[^"]*">(Степен[а-яё]*\s+Успех[а-яё]*)</a>'
)
matches = pattern.findall(html)
if matches:
    html = pattern.sub(r'<a href="#degrees" class="entity-link" data-tooltip="Измерение качества успеха/провала">\1</a>', html)
    count_phase4 += len(matches)

# 4e. Fix aptitude name links (Offence, Finesse, Defence, etc.) to point to #aptitudes-desc
aptitude_names = ['Offence', 'Finesse', 'Defence', 'Psyker', 'Tech', 'Knowledge', 'Leadership', 'Fieldcraft', 'Social']
for apt in aptitude_names:
    pattern = re.compile(
        r'<a\s+href="#"\s+class="entity-link"\s+data-tooltip="[^"]*">' + re.escape(apt) + r'</a>'
    )
    matches = pattern.findall(html)
    if matches:
        html = pattern.sub(f'<a href="#aptitudes-desc" class="entity-link" data-tooltip="Склонность">{apt}</a>', html)
        count_phase4 += len(matches)

# 4f. Fix language links to point to #languages
lang_names = ['Низкий Готик', 'Высокий Готик', 'Техно-Лингва', 'Темное Наречие', 'Тёмно-Эльдарского', 'Эльдарского', 'Воровской Жаргон']
for lang in lang_names:
    pattern = re.compile(
        r'<a\s+href="#"\s+class="entity-link"\s+data-tooltip="[^"]*">' + re.escape(lang) + r'[^<]*</a>'
    )
    matches = pattern.findall(html)
    if matches:
        for match in matches:
            # Extract the actual text
            text_match = re.search(r'>([^<]+)</a>', match)
            text = text_match.group(1) if text_match else lang
            html = html.replace(match, f'<a href="#languages" class="entity-link" data-tooltip="Язык">{text}</a>')
            count_phase4 += 1

# 4g. Fix "умения" links (not in skills-talents-traits section) to point to #skill-checks
pattern = re.compile(
    r'<a\s+href="#"\s+class="entity-link"\s+data-tooltip="Раздел ещё не добавлен">умения</a>'
)
matches = pattern.findall(html)
if matches:
    html = pattern.sub('<a href="#skill-checks" class="entity-link" data-tooltip="Проверки умений">умения</a>', html)
    count_phase4 += len(matches)

# 4h. Fix "характеристик/и/у" links elsewhere (not in ХАРАКТЕРИСТИКИ section) to point to #characteristics
pattern = re.compile(
    r'<a\s+href="#"\s+class="entity-link"\s+data-tooltip="Раздел ещё не добавлен">(характеристик[а-яё]*)</a>'
)
matches = pattern.findall(html)
if matches:
    html = pattern.sub(r'<a href="#characteristics" class="entity-link" data-tooltip="Базовые параметры персонажа">\1</a>', html)
    count_phase4 += len(matches)

# 4i. Fix "5 Agility" and similar compound char references
pattern = re.compile(
    r'<a\s+href="#"\s+class="entity-link"\s+data-tooltip="[^"]*">(\d+\s*)(Agility|Strength|Toughness|Intelligence|Perception|Willpower|Fellowship|Weapon Skill|Ballistic Skill)(;?)</a>'
)
matches = pattern.findall(html)
if matches:
    for m_full in pattern.finditer(html):
        num = m_full.group(1)
        char_name = m_full.group(2)
        suffix = m_full.group(3)
        href, tooltip = char_map.get(char_name, ('#characteristics', 'Характеристика'))
        replacement = f'<a href="{href}" class="entity-link" data-tooltip="{tooltip}">{num}{char_name}{suffix}</a>'
        html = html.replace(m_full.group(0), replacement)
        count_phase4 += 1

print(f'Phase 4 (fix incorrect links): {count_phase4} fixes')

# === PHASE 5: Handle OTHER (special) reports ===
count_phase5 = 0

# 5a. "умения и таланты" - merge 2 links into one pointing to #skills-talents-traits
# Pattern: <a ...>умения</a> и <a ...>таланты</a>
pattern = re.compile(
    r'<a\s+href="[^"]*"\s+class="entity-link"\s+data-tooltip="[^"]*">умения</a>\s+и\s+<a\s+href="[^"]*"\s+class="entity-link"\s+data-tooltip="[^"]*">таланты</a>'
)
if pattern.search(html):
    html = pattern.sub('<a href="#skills-talents-traits" class="entity-link" data-tooltip="Умения, Таланты и Черты">умения и таланты</a>', html)
    count_phase5 += 1

# 5b. "Изучение Языков" - add link to #language-learning
# Find unlinked "Изучение Языков" and add link
# This might need manual check - skip if already linked or not found as plain text

# 5c. "Крафт" - no section yet, skip (placeholder)

# 5d. "Низкого Готика" - add link to #languages
# Find unlinked instances
pattern = re.compile(r'(?<!</a>)(Низкого Готика)(?!</a>)')
# This is complex - skip for now, these are "add link" reports not "fix link" reports

# 5e. "Вокальный Имплант" / "Респираторный Блок" - no section, skip

# 5f. "Medium", "Common", "Опытный", "Ветеран", "Эксперт" - these are skill/item quality levels
# No section exists for these yet, skip

print(f'Phase 5 (other special): {count_phase5} fixes')

# === FINAL: Write result ===
with open(r'd:\Work\15\index.html', 'w', encoding='utf-8') as f:
    f.write(html)

total = count_phase1 + count_phase2 + count_phase3 + count_phase4 + count_phase5
print(f'\nTotal fixes applied: {total}')
print(f'File size: {original_len} -> {len(html)} ({len(html)-original_len:+d} bytes)')

# Validate
opens = html.count('<a ')
closes = html.count('</a>')
nested = re.findall(r'<a [^>]*>[^<]*<a ', html)
print(f'\nValidation: {opens} opens, {closes} closes, balanced={opens==closes}, nested={len(nested)}')
