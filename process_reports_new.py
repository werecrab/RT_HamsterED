# -*- coding: utf-8 -*-
"""Process 322 reports: add hyperlinks in talent descriptions"""
import re, json

with open(r'd:\Work\15\index.html', 'r', encoding='utf-8') as f:
    content = f.read()

with open(r'd:\Work\15\reports_2026-06-25.json', 'r', encoding='utf-8') as f:
    reports = json.load(f)

print(f"Processing {len(reports)} reports")

# === Build link target mappings ===

# Characteristics
char_map = {
    'Weapon Skill': 'weapon-skill', 'WS': 'weapon-skill',
    'Ballistic Skill': 'ballistic-skill', 'BS': 'ballistic-skill',
    'Strength': 'strength', 'Toughness': 'toughness',
    'Agility': 'agility', 'Intelligence': 'intelligence',
    'Perception': 'perception', 'Willpower': 'willpower',
    'Fellowship': 'fellowship',
    'Agility Bonus': 'agility',
}

# Skills
skill_map = {
    'Dodge': 'skill-dodge', 'Parry': 'skill-parry',
    'Acrobatics': 'skill-acrobatics', 'Athletics': 'skill-athletics',
    'Awareness': 'skill-awareness', 'Stealth': 'skill-stealth',
    'Charm': 'skill-charm', 'Command': 'skill-command',
    'Commerce': 'skill-commerce', 'Deceive': 'skill-deceive',
    'Intimidate': 'skill-intimidate', 'Logic': 'skill-logic',
    'Medicae': 'skill-medicae', 'Survival': 'skill-survival',
    'Linguistics': 'skill-linguistics',
    'Common Lore': 'skill-common-lore',
    'Scholastic Lore': 'skill-scholastic-lore',
    'Forbidden Lore': 'skill-forbidden-lore',
}

# Talents (extract from HTML)
talent_map = {}
for m in re.finditer(r'id="(talent-[^"]+)"><summary class="origin-title">(.+?)\s*<span', content):
    talent_map[m.group(2).strip()] = m.group(1)

# Terms that exist as sections/IDs or should get placeholder links
# Check which IDs exist
all_ids = set(re.findall(r'id="([^"]+)"', content))

# Game terms - map to existing IDs or placeholder
term_map = {}

# Check for specific IDs that might exist
possible_terms = {
    'Движения': 'movement', 'Движение': 'movement',
    'Полное Движение': 'movement', 'Бег': 'movement',
    'Натиск': 'charge', 'Натиска': 'charge',
    'Half Action': 'action-types', 'Full Action': 'action-types',
    'Free Action': 'action-types', 'Swift Action': 'action-types',
    'Reaction': 'action-types',
    'Стандартную Атаку': 'standard-attack', 'Стандартная Атака': 'standard-attack',
    'Стандартные Атаки': 'standard-attack',
    'Рукопашные Атаки': 'melee-attacks', 'Стрелковые Атаки': 'ranged-attacks',
    'Одиночный Выстрел': 'single-shot', 'Одиночным Выстрелом': 'single-shot',
    'Быстрая Атака': 'talent-swift-attack',
    'Избирательным': 'called-shot', 'Избирательные атаки': 'called-shot',
    'Оглушить': 'stun-action', 'Оглушенным': 'stun-action',
    'Встать': 'stand-up',
    'Усталости': 'fatigue', 'Усталость': 'fatigue',
    'Кровотечения': 'bleeding', 'Кровотечение': 'bleeding',
    'Страх': 'fear', 'Страха': 'fear', 'Страху': 'fear',
    'Подавления': 'pinning', 'Подавлению': 'pinning',
    'Ярость': 'frenzy-state', 'Ярости': 'frenzy-state',
    'Морали': 'morale', 'Мораль': 'morale',
    'Очко Судьбы': 'fate-points', 'Очко Судьбы,': 'fate-points',
    'Степень Успеха': 'degrees-of-success', 'Степеней Успеха': 'degrees-of-success',
    'Степени Успеха': 'degrees-of-success',
    'Потрясенный': 'stunned-state', 'Потрясенной': 'stunned-state',
    'Легко Раненным': 'wound-states', 'Тяжело Ранен': 'wound-states',
    'Критические Ранения': 'critical-damage', 'Критическую Рану': 'critical-damage',
    'Первую Помощь,': 'skill-medicae', 'Первую Помощь': 'skill-medicae',
    'Тренирован': 'skill-training',
    'Численное Преимущество': 'outnumber',
    'Агрессивной Стойке': 'aggressive-stance',
    'Penetration': 'penetration', 'Concussive': 'concussive',
    'Blast': 'blast', 'Spray': 'spray',
    'Pistol': 'weapon-classes', 'Basic': 'weapon-classes',
    'Rifle': 'weapon-classes', 'Heavy': 'weapon-classes',
    'Two-Handed,': 'weapon-classes',
    'Weapon Training': 'talent-weapon-training',
    'Daemonic Presence': 'daemonic-presence',
    'Corruption Points': 'corruption', 'Corruption Points.': 'corruption',
    'Психических сил': 'psychic-powers', 'Психической силой': 'psychic-powers',
    'Психосилы': 'psychic-powers', 'Психической Силы': 'psychic-powers',
    'Психических Феноменов': 'psychic-phenomena', 'Психический Феномен': 'psychic-phenomena',
    'Варп Прорыв': 'warp-breach',
    'Фактор Прибыли': 'profit-factor',
    'Реквизиции': 'requisition', 'Реквизиция': 'requisition',
    'Надежность': 'reliability', 'Заклинивании': 'jamming', 'Заклинивание': 'jamming',
    'SPD': 'speed', 'AP': 'action-points',
    'Трудный Ландшафт': 'difficult-terrain',
    'Размер цели': 'target-size',
    'Избегания': 'evasion', 'Избегать': 'evasion', 'Избежать': 'evasion',
    'Уклонение': 'evasion',
    'Отчаянное Залегание,': 'desperate-dodge',
    'Неподготовлен': 'unaware', 'Незримых': 'invisible', 'Незримое': 'invisible',
    'Рану': 'wounds', 'PR': 'psy-rating',
    'Талант': 'talents-chapter',
    'Крафте': 'crafting', 'Крафта': 'crafting', 'Крафт': 'crafting',
    'Качестве': 'crafting-quality', 'Качества': 'crafting-quality',
    'Объема Работы': 'crafting-volume', 'Объема Работ': 'crafting-volume',
    'Хорошего': 'crafting-quality', 'Родного': 'native-language',
    'Social': 'aptitudes-desc', 'Leadership': 'aptitudes-desc',
    'Психотест': 'psychic-test',
    'Тяжелый Болтер': 'heavy-bolter',
}

# Build combined map (only selectedText -> target)
def get_link_target(text):
    """Get the link target for a selected text"""
    text_clean = text.rstrip('.,;:')
    
    # Check characteristics
    if text_clean in char_map:
        return char_map[text_clean]
    
    # Check skills
    if text_clean in skill_map:
        return skill_map[text_clean]
    
    # Check talents
    if text_clean in talent_map:
        return talent_map[text_clean]
    
    # Check game terms
    if text in term_map:
        return term_map[text]
    if text_clean in term_map:
        return term_map[text_clean]
    
    # Check possible_terms
    if text in possible_terms:
        return possible_terms[text]
    if text_clean in possible_terms:
        return possible_terms[text_clean]
    
    return None

# Process reports
processed = 0
skipped = 0
placeholder_count = 0

for report in reports:
    sel_text = report['selectedText']
    section_id = report.get('section', {}).get('id', '')
    
    if not section_id or not sel_text:
        skipped += 1
        continue
    
    target = get_link_target(sel_text)
    
    if not target:
        print(f"  NO TARGET for: '{sel_text}' in section {section_id}")
        skipped += 1
        continue
    
    # Find the section in HTML
    section_pattern = f'id="{section_id}"'
    section_start = content.find(section_pattern)
    if section_start == -1:
        print(f"  SECTION NOT FOUND: {section_id}")
        skipped += 1
        continue
    
    # Find the end of this section (next </details> or end of document)
    section_end = content.find('</details>', section_start)
    if section_end == -1:
        section_end = len(content)
    else:
        section_end += len('</details>')
    
    # Find the selected text within the section (only in description, not in summary/metadata)
    # Look for the text NOT already wrapped in a link
    section_text = content[section_start:section_end]
    
    # Escape for regex
    escaped_sel = re.escape(sel_text)
    
    # Find first occurrence that's NOT inside an <a> tag and NOT in summary/metadata
    # Strategy: find the text, check if it's inside an <a> tag
    found = False
    for match in re.finditer(escaped_sel, section_text):
        pos = match.start()
        
        # Check if already inside a link (look back for unclosed <a)
        before = section_text[:pos]
        # Count <a and </a> to see if we're inside a link
        open_a = len(re.findall(r'<a\s', before))
        close_a = len(re.findall(r'</a>', before))
        if open_a > close_a:
            continue  # Inside a link, skip
        
        # Check if it's in the summary (before first </summary>)
        summary_end = section_text.find('</summary>')
        if pos < summary_end:
            continue  # In summary, skip
        
        # Check if it's in the metadata <p> (first <p> after origin-content)
        content_start = section_text.find('origin-content')
        if content_start != -1:
            first_p_end = section_text.find('</p>', content_start)
            if pos < first_p_end:
                continue  # In metadata, skip
        
        # Good - create the link
        # Determine if target ID exists or needs placeholder
        if target in all_ids:
            link = f'<a href="#{target}" class="entity-link">{sel_text}</a>'
        else:
            link = f'<a href="#" class="entity-link" data-tooltip="Раздел ещё не добавлен">{sel_text}</a>'
            placeholder_count += 1
        
        # Replace in the section
        new_section = section_text[:pos] + link + section_text[pos + len(sel_text):]
        content = content[:section_start] + new_section + content[section_end:]
        
        processed += 1
        found = True
        break
    
    if not found:
        # Try broader search - maybe the text is slightly different
        skipped += 1

print(f"\nProcessed: {processed}")
print(f"Placeholder links: {placeholder_count}")
print(f"Skipped: {skipped}")

# Save
with open(r'd:\Work\15\index.html', 'w', encoding='utf-8') as f:
    f.write(content)

# Delete reports file
import os
os.remove(r'd:\Work\15\reports_2026-06-25.json')
print("\nReports file deleted.")
print("Done!")
