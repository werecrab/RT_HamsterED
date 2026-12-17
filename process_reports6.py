# -*- coding: utf-8 -*-
"""Process reports: add hyperlinks to terms in skill description blocks"""
import re, json

with open(r'd:\Work\15\index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# Find the skills descriptions section (between "Описания Умений" and end marker)
skills_start = html.index('<h3>Описания Умений</h3>')
# Find end of skills section - it ends before the next major section or </div><!-- /main-content -->
skills_end = html.index('</div><!-- /main-content -->')
skills_section = html[skills_start:skills_end]

# === REPLACEMENT MAPS ===

# Characteristics -> their anchors
CHARS = {
    'Agility': ('#agility', 'Скорость, рефлексы и чувство равновесия'),
    'Strength': ('#strength', 'Физическая сила и мощь'),
    'Perception': ('#perception', 'Бдительность и острота органов чувств'),
    'Toughness': ('#toughness', 'Здоровье, стойкость и сопротивляемость'),
    'Fellowship': ('#fellowship', 'Убедительность, обаяние и сила личности'),
    'Intelligence': ('#intelligence', 'Проницательность и сообразительность'),
    'Willpower': ('#willpower', 'Сила воли и решимость'),
    'Weapon Skill': ('#weapon-skill', 'Мастерство ближнего боя'),
}

# Aptitudes -> their anchors
APTS = {
    'General': ('#aptitudes-desc', 'Склонность General'),
    'Fieldcraft': ('#aptitudes-desc', 'Склонность Fieldcraft — приспособляемость и выживание'),
    'Social': ('#aptitudes-desc', 'Склонность Social — искусство общения'),
    'Knowledge': ('#aptitudes-desc', 'Склонность Knowledge — доступ к информации'),
    'Leadership': ('#aptitudes-desc', 'Склонность Leadership — командование'),
    'Tech': ('#aptitudes-desc', 'Склонность Tech — понимание машин'),
    'Finesse': ('#aptitudes-desc', 'Склонность Finesse — мастерство и точность'),
    'Psyker': ('#aptitudes-desc', 'Склонность Psyker — психические способности'),
}

# Skills
SKILLS = {
    'Acrobatics': ('#skill-acrobatics', 'Acrobatics (Agility)'),
    'Athletics': ('#skill-athletics', 'Athletics (Strength)'),
    'Awareness': ('#skill-awareness', 'Awareness (Perception)'),
    'Carouse': ('#skill-carouse', 'Carouse (Toughness)'),
    'Charm': ('#skill-charm', 'Charm (Fellowship)'),
    'Ciphers': ('#skill-ciphers', 'Ciphers (Intelligence)'),
    'Commerce': ('#skill-commerce', 'Commerce (Intelligence)'),
    'Command': ('#skill-command', 'Command (Fellowship)'),
    'Common Lore': ('#skill-common-lore', 'Common Lore (Intelligence)'),
    'Deceive': ('#skill-deceive', 'Deceive (Fellowship)'),
    'Demolition': ('#skill-demolition', 'Demolition (Intelligence)'),
    'Drive': ('#skill-drive', 'Drive (Agility)'),
    'Forbidden Lore': ('#skill-forbidden-lore', 'Forbidden Lore (Intelligence)'),
    'Interrogation': ('#skill-interrogation', 'Interrogation (Willpower)'),
    'Intimidate': ('#skill-intimidate', 'Intimidate (Strength/Willpower)'),
    'Linguistics': ('#skill-linguistics', 'Linguistics (Intelligence)'),
    'Logic': ('#skill-logic', 'Logic (Intelligence)'),
    'Medicae': ('#skill-medicae', 'Medicae (Intelligence)'),
    'Navigate': ('#skill-navigate', 'Navigate (Intelligence/Perception)'),
    'Performer': ('#skill-performer', 'Performer (Fellowship)'),
    'Pilot': ('#skill-pilot', 'Pilot (Agility)'),
    'Psyniscience': ('#skill-psyniscience', 'Psyniscience (Perception)'),
    'Scholastic Lore': ('#skill-scholastic-lore', 'Scholastic Lore (Intelligence)'),
    'Scrutiny': ('#skill-scrutiny', 'Scrutiny (Perception)'),
    'Security': ('#skill-security', 'Security (Intelligence)'),
    'Sleight of Hand': ('#skill-sleight-of-hand', 'Sleight of Hand (Agility)'),
    'Stealth': ('#skill-stealth', 'Stealth (Agility)'),
    'Survival': ('#skill-survival', 'Survival (Perception)'),
    'Tech-Use': ('#skill-tech-use', 'Tech-Use (Intelligence)'),
    'Trade': ('#skill-trade', 'Trade (Intelligence)'),
}

def make_link(text, href, tooltip):
    return f'<a href="{href}" class="entity-link" data-tooltip="{tooltip}">{text}</a>'

def is_already_linked(html_str, pos, text):
    """Check if text at position is already inside an <a> tag"""
    # Look backwards for unclosed <a
    before = html_str[max(0,pos-500):pos]
    after = html_str[pos:pos+len(text)+200]
    
    # Check if we're inside an <a> tag
    last_a_open = before.rfind('<a ')
    last_a_close = before.rfind('</a>')
    if last_a_open > last_a_close:
        return True
    
    # Check if we're inside a tag attribute
    last_lt = before.rfind('<')
    last_gt = before.rfind('>')
    if last_lt > last_gt:
        return True
    
    # Check if this text IS the content of an <a> tag (immediately preceded by >)
    stripped_before = before.rstrip()
    if stripped_before.endswith('>') and '</a>' in after[:len(text)+10]:
        # Check if there's an <a before the >
        tag_start = stripped_before.rfind('<')
        if tag_start >= 0 and stripped_before[tag_start:].startswith('<a '):
            return True
    
    return False

def replace_in_section(section_html, text, href, tooltip, whole_word=True):
    """Replace plain text occurrences (not already linked) with links"""
    result = section_html
    if whole_word:
        # Build pattern that matches the text as a whole word (not inside HTML tags)
        pattern = re.compile(r'(?<![а-яА-Яa-zA-Z\-])' + re.escape(text) + r'(?![а-яА-Яa-zA-Z\-])')
    else:
        pattern = re.compile(re.escape(text))
    
    replacements = []
    for m in pattern.finditer(result):
        pos = m.start()
        if not is_already_linked(result, pos, text):
            replacements.append((pos, pos + len(text)))
    
    # Apply replacements in reverse order
    link = make_link(text, href, tooltip)
    for start, end in reversed(replacements):
        result = result[:start] + link + result[end:]
    
    return result

# Process the skills section
new_section = skills_section

# 1. Characteristics in bold "Склонности:" lines and body text
for char_name, (href, tooltip) in CHARS.items():
    new_section = replace_in_section(new_section, char_name, href, tooltip)

# 2. Aptitudes
for apt_name, (href, tooltip) in APTS.items():
    new_section = replace_in_section(new_section, apt_name, href, tooltip)

# 3. Action types (not yet added sections)
action_types = {
    'Full Action': ('#', 'Раздел Боевых Правил ещё не добавлен'),
    'Half Action': ('#', 'Раздел Боевых Правил ещё не добавлен'),
    'No Action': ('#', 'Раздел Боевых Правил ещё не добавлен'),
    'Free Action': ('#', 'Раздел Боевых Правил ещё не добавлен'),
    'Reaction': ('#', 'Раздел Боевых Правил ещё не добавлен'),
}
for term, (href, tooltip) in action_types.items():
    new_section = replace_in_section(new_section, term, href, tooltip)

# 4. Degrees of Success/Failure - various Russian forms
degree_terms = {
    'Степень Успеха': ('#degrees', 'Измерение качества успеха'),
    'Степени Успеха': ('#degrees', 'Измерение качества успеха'),
    'Степеней Успеха': ('#degrees', 'Измерение качества успеха'),
    'Степенях Успеха': ('#degrees', 'Измерение качества успеха'),
    'Степенями Успеха': ('#degrees', 'Измерение качества успеха'),
    'Степень Провала': ('#degrees', 'Измерение качества провала'),
    'Степени Провала': ('#degrees', 'Измерение качества провала'),
    'Степеней Провала': ('#degrees', 'Измерение качества провала'),
    'Степенями Провала': ('#degrees', 'Измерение качества провала'),
}
for term, (href, tooltip) in degree_terms.items():
    new_section = replace_in_section(new_section, term, href, tooltip)

# 5. Combat terms (not yet added)
combat_terms = {
    'Связан в Рукопашной': ('#', 'Раздел Боевых Правил ещё не добавлен'),
    'Свободных Атак': ('#', 'Раздел Боевых Правил ещё не добавлен'),
    'Подавление': ('#', 'Раздел Боевых Правил ещё не добавлен'),
    'Оправится от Шока': ('#', 'Раздел Боевых Правил ещё не добавлен'),
    'Критический Урон': ('#', 'Раздел Боевых Правил ещё не добавлен'),
    'Критического урона': ('#', 'Раздел Боевых Правил ещё не добавлен'),
    'Критически Ранены': ('#', 'Раздел Боевых Правил ещё не добавлен'),
    'Легко Ранены': ('#', 'Раздел Боевых Правил ещё не добавлен'),
    'Тяжело Ранен': ('#', 'Раздел Боевых Правил ещё не добавлен'),
    'Тяжело Ранены': ('#', 'Раздел Боевых Правил ещё не добавлен'),
    'Corruption Points': ('#', 'Раздел ещё не добавлен'),
    'Движения': None,  # Skip - too generic
}

for term, val in combat_terms.items():
    if val is None:
        continue
    href, tooltip = val
    new_section = replace_in_section(new_section, term, href, tooltip)

# 6. Specific game terms
game_terms = {
    'Характеристику': ('#characteristics', 'Девять базовых параметров персонажа'),
    'Тренированный': ('#skills-chapter', 'Уровень умения: +0 к проверкам'),
    'Опытный': ('#skills-chapter', 'Уровень умения: +10 к проверкам'),
    'Усталости': ('#', 'Раздел ещё не добавлен'),
    'Фактор Прибыли': ('#', 'Раздел ещё не добавлен'),
    'Фактору Прибыли': ('#', 'Раздел ещё не добавлен'),
    'Приобретения': ('#', 'Раздел ещё не добавлен'),
    'Качество': None,  # Too generic 
    'Редкость': ('#', 'Раздел ещё не добавлен'),
    'Броней': None,  # Skip - contextual
    'Бронёй': None,  # Skip - contextual
    'Высокий Готик': ('#languages', 'Язык'),
    'Низкого Готика': ('#languages', 'Язык'),
    'PR': None,  # Too short/contextual
    'Scarce': ('#', 'Раздел ещё не добавлен'),
    'Rare': ('#', 'Раздел ещё не добавлен'),
    'Генетор': None,  # It's an elite improvement name, contextual
    'Импланты': ('#', 'Раздел ещё не добавлен'),
    'МИ': None,  # Too short, likely typo for ГМ
}

for term, val in game_terms.items():
    if val is None:
        continue
    href, tooltip = val
    new_section = replace_in_section(new_section, term, href, tooltip)

# Build new HTML
new_html = html[:skills_start] + new_section + html[skills_end:]

# Also handle the reports outside skills section (first 8 reports without section.id)
# These are in the "Получение умений" section above skills descriptions
pre_skills = new_html[:skills_start]

# "Характеристику" in skill levels intro
pre_skills = replace_in_section(pre_skills, 'Характеристику', '#characteristics', 'Девять базовых параметров персонажа')

# "Тренированный" and "Опытный" in skills intro - but only if not already in <span class="highlight">
# Skip these - they're already highlighted in the skills intro table

# Skills mentioned in intro text  
for skill_name, (href, tooltip) in [
    ('Tech-Use', ('#skill-tech-use', 'Tech-Use (Intelligence)')),
    ('Commerce', ('#skill-commerce', 'Commerce (Intelligence)')),
    ('Charm', ('#skill-charm', 'Charm (Fellowship)')),
    ('Pilot', ('#skill-pilot', 'Pilot (Agility)')),
    ('Intimidate', ('#skill-intimidate', 'Intimidate (Strength/Willpower)')),
]:
    # Only in the skills chapter intro section
    chapter_start = pre_skills.index('<h2 id="skills-chapter">Умения</h2>')
    intro_section = pre_skills[chapter_start:]
    intro_section = replace_in_section(intro_section, skill_name, href, tooltip)
    pre_skills = pre_skills[:chapter_start] + intro_section

new_html = pre_skills + new_html[skills_start:]

with open(r'd:\Work\15\index.html', 'w', encoding='utf-8') as f:
    f.write(new_html)

print(f"Original skills section: {len(skills_section)} chars")
print(f"New skills section: {len(new_section)} chars")
print(f"Delta: {len(new_section) - len(skills_section):+d} chars")
print(f"Total HTML: {len(html)} -> {len(new_html)} ({len(new_html)-len(html):+d})")
print("Done!")
