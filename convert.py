#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Rogue Trader HamEd Rules Converter
Converts raw text rules into interactive HTML with cross-references, tooltips, and navigation.
"""

import re
import json
import html as html_module
from pathlib import Path
from collections import OrderedDict

BASE_FILE = Path("raw/Rogue Trader БАЗА 0.93.txt")
ARSENAL_FILE = Path("raw/АРСЕНАЛ 0.93.txt")
OUTPUT_FILE = Path("index.html")

# ============================================================
# DATA STRUCTURES
# ============================================================

class Entity:
    """Represents a game entity (talent, trait, skill, characteristic, weapon, etc.)"""
    def __init__(self, name, entity_type, anchor_id, short_desc="", full_desc=""):
        self.name = name
        self.entity_type = entity_type  # talent, trait, skill, characteristic, weapon, property
        self.anchor_id = anchor_id
        self.short_desc = short_desc
        self.full_desc = full_desc

# Global entity registry
entities = {}  # name -> Entity

def make_anchor(text):
    """Create a URL-safe anchor ID from text"""
    # Transliterate Russian
    translit_map = {
        'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd', 'е': 'e', 'ё': 'yo',
        'ж': 'zh', 'з': 'z', 'и': 'i', 'й': 'j', 'к': 'k', 'л': 'l', 'м': 'm',
        'н': 'n', 'о': 'o', 'п': 'p', 'р': 'r', 'с': 's', 'т': 't', 'у': 'u',
        'ф': 'f', 'х': 'h', 'ц': 'ts', 'ч': 'ch', 'ш': 'sh', 'щ': 'sch',
        'ъ': '', 'ы': 'y', 'ь': '', 'э': 'e', 'ю': 'yu', 'я': 'ya',
    }
    result = []
    for ch in text.lower():
        if ch in translit_map:
            result.append(translit_map[ch])
        elif ch.isalnum():
            result.append(ch)
        elif ch in ' -_':
            result.append('-')
    anchor = ''.join(result)
    anchor = re.sub(r'-+', '-', anchor).strip('-')
    return anchor[:80]  # Limit length

def register_entity(name, entity_type, short_desc=""):
    """Register an entity for cross-referencing"""
    anchor = make_anchor(name)
    if name not in entities:
        entities[name] = Entity(name, entity_type, anchor, short_desc)
    return anchor

# ============================================================
# PARSING FUNCTIONS
# ============================================================

def parse_talents(lines, start_idx):
    """Parse the ТАЛАНТЫ section and extract individual talents"""
    talents = OrderedDict()
    i = start_idx
    current_talent = None
    current_lines = []
    
    while i < len(lines):
        line = lines[i].rstrip()
        
        # Check if we hit a new major section
        if line in ('ЧЕРТЫ', 'УМЕНИЯ', 'БОЙ', 'ПСИХОСИЛЫ'):
            break
        
        # Detect talent header: a line that's followed by "Tier:" or "Требования:"
        if i + 1 < len(lines) and lines[i+1].strip().startswith('Tier:'):
            # Save previous talent
            if current_talent:
                talents[current_talent] = '\n'.join(current_lines)
            current_talent = line.strip()
            current_lines = [line]
        elif current_talent:
            current_lines.append(line)
        
        i += 1
    
    # Save last talent
    if current_talent:
        talents[current_talent] = '\n'.join(current_lines)
    
    return talents, i

def parse_traits(lines, start_idx):
    """Parse the ЧЕРТЫ section"""
    traits = OrderedDict()
    i = start_idx
    current_trait = None
    current_lines = []
    
    # Skip introductory paragraphs until first trait
    intro_done = False
    
    while i < len(lines):
        line = lines[i].rstrip()
        
        # Check if we hit a new major section
        if line in ('БОЙ', 'ПСИХОСИЛЫ', 'УМЕНИЯ', 'СОЗДАНИЕ ПЕРСОНАЖА'):
            break
        
        # Trait names are typically single lines that are short and followed by description
        # They often match pattern: English name or English name (X)
        if (re.match(r'^[A-Z][A-Za-z\s\-]+(\s*\([^)]*\))?$', line.strip()) and 
            len(line.strip()) < 60 and
            line.strip() not in ('Описания черт', 'Приобретение черт')):
            
            if not intro_done:
                intro_done = True
            
            if current_trait:
                traits[current_trait] = '\n'.join(current_lines)
            current_trait = line.strip()
            current_lines = [line]
        elif intro_done and current_trait:
            current_lines.append(line)
        
        i += 1
    
    if current_trait:
        traits[current_trait] = '\n'.join(current_lines)
    
    return traits, i

def parse_skills(lines, start_idx):
    """Parse the УМЕНИЯ section"""
    skills = OrderedDict()
    i = start_idx
    current_skill = None
    current_lines = []
    
    while i < len(lines):
        line = lines[i].rstrip()
        
        # Check if we hit a new major section
        if line in ('ТАЛАНТЫ', 'ЧЕРТЫ', 'БОЙ', 'ПСИХОСИЛЫ'):
            break
        
        # Skill headers match: Name (Characteristic)
        match = re.match(r'^([A-Z][A-Za-z\s]+)\s*\(([A-Za-z/\s]+)\)\s*$', line.strip())
        if match:
            if current_skill:
                skills[current_skill] = '\n'.join(current_lines)
            current_skill = match.group(1).strip()
            current_lines = [line]
        elif current_skill:
            current_lines.append(line)
        
        i += 1
    
    if current_skill:
        skills[current_skill] = '\n'.join(current_lines)
    
    return skills, i

def parse_weapon_properties(lines, start_idx):
    """Parse weapon properties from Arsenal"""
    properties = OrderedDict()
    i = start_idx
    current_prop = None
    current_lines = []
    
    while i < len(lines):
        line = lines[i].rstrip()
        
        # Stop at major sections
        if line in ('СТРЕЛКОВОЕ ОРУЖИЕ', 'РУКОПАШНОЕ ОРУЖИЕ', 'ГРАНАТА', 'ГРАНАТЫ',
                    'БРОНЯ', 'СНАРЯЖЕНИЕ', 'КИБЕРНЕТИКА', 'БОЕПРИПАСЫ'):
            break
        
        # Property names are typically single English words/phrases
        if (re.match(r'^[A-Z][A-Za-z\s\-]+(\s*\([^)]*\))?$', line.strip()) and 
            len(line.strip()) < 40 and
            line.strip() not in ('Свойства Оружия', 'Название', 'Тип', 'Бросок', 'Эффект')):
            if current_prop:
                properties[current_prop] = '\n'.join(current_lines)
            current_prop = line.strip()
            current_lines = [line]
        elif current_prop:
            current_lines.append(line)
        
        i += 1
    
    if current_prop:
        properties[current_prop] = '\n'.join(current_lines)
    
    return properties, i

# ============================================================
# HTML GENERATION
# ============================================================

def escape(text):
    """HTML escape text"""
    return html_module.escape(text)

def get_short_description(full_text, max_sentences=2):
    """Extract first 1-2 meaningful sentences as short description"""
    # Remove the header line and metadata lines
    lines = full_text.split('\n')
    desc_lines = []
    for line in lines[1:]:  # Skip header
        stripped = line.strip()
        if stripped.startswith('Tier:') or stripped.startswith('Требования:') or stripped.startswith('Склонность:') or stripped.startswith('Склонности:') or stripped.startswith('Дескриптор:') or stripped.startswith('Использование умения:'):
            continue
        if stripped:
            desc_lines.append(stripped)
    
    desc = ' '.join(desc_lines)
    # Get first 2 sentences
    sentences = re.split(r'(?<=[.!?])\s+', desc)
    result = ' '.join(sentences[:max_sentences])
    if len(result) > 200:
        result = result[:197] + '...'
    return result

def format_content_block(text, entity_type=""):
    """Convert a text block to HTML with proper formatting"""
    lines = text.split('\n')
    html_parts = []
    in_table = False
    table_data = []
    
    for line in lines:
        stripped = line.strip()
        if not stripped:
            if in_table and table_data:
                html_parts.append(render_simple_table(table_data))
                table_data = []
                in_table = False
            html_parts.append('')
            continue
        
        # Format metadata for talents
        if stripped.startswith('Tier:'):
            html_parts.append(f'<div class="meta tier">{escape(stripped)}</div>')
        elif stripped.startswith('Требования:'):
            html_parts.append(f'<div class="meta requirements">{escape(stripped)}</div>')
        elif stripped.startswith(('Склонность:', 'Склонности:')):
            html_parts.append(f'<div class="meta aptitude">{escape(stripped)}</div>')
        elif stripped.startswith('Дескриптор:'):
            html_parts.append(f'<div class="meta descriptor">{escape(stripped)}</div>')
        elif stripped.startswith('Использование умения:'):
            html_parts.append(f'<div class="meta usage">{escape(stripped)}</div>')
        else:
            html_parts.append(f'<p>{escape(stripped)}</p>')
    
    return '\n'.join(html_parts)

def render_simple_table(rows):
    """Render a simple table from rows of tab-separated data"""
    if not rows:
        return ''
    html = '<table class="data-table"><tbody>'
    for i, row in enumerate(rows):
        tag = 'th' if i == 0 else 'td'
        html += '<tr>'
        for cell in row:
            html += f'<{tag}>{escape(cell)}</{tag}>'
        html += '</tr>'
    html += '</tbody></table>'
    return html

def build_cross_references(html_content):
    """Add cross-reference links to entity mentions in HTML content.
    Uses a tag-aware approach: only replaces text outside of HTML tags."""
    
    # Sort entities by name length (longest first) to avoid partial matches
    sorted_entities = sorted(entities.items(), key=lambda x: len(x[0]), reverse=True)
    
    # Filter: skip short/ambiguous names
    skip_names = {'Trade', 'Flame', 'Basic', 'Heavy', 'Light', 'Lance', 'Force',
                  'Spray', 'Storm', 'Smoke', 'Proven', 'Blind', 'Surge', 'Melta',
                  'Snare', 'Toxic', 'Wrist', 'Dodge', 'Frag'}
    valid_entities = [(name, ent) for name, ent in sorted_entities
                      if len(name) >= 6 and name not in skip_names
                      or (ent.entity_type == 'characteristic' and len(name) >= 6)]
    
    if not valid_entities:
        return html_content
    
    # Build single alternation regex (longest first already sorted)
    alternatives = '|'.join(re.escape(name) for name, _ in valid_entities)
    entity_pattern = re.compile(r'\b(' + alternatives + r')\b')
    
    # Create lookup dict
    entity_lookup = {name: ent for name, ent in valid_entities}
    
    # Track replacements per entity to limit
    replacement_counts = {}
    max_per_entity = 25
    
    def replace_in_text(text_segment):
        """Replace entity mentions in a plain text segment"""
        def replacer(m):
            name = m.group(1)
            if name not in entity_lookup:
                return m.group(0)
            count = replacement_counts.get(name, 0)
            if count >= max_per_entity:
                return m.group(0)
            replacement_counts[name] = count + 1
            ent = entity_lookup[name]
            tooltip = escape(ent.short_desc) if ent.short_desc else ''
            return (
                f'<a href="#{ent.anchor_id}" class="entity-link {ent.entity_type}" '
                f'data-entity="{escape(name)}" data-type="{ent.entity_type}" '
                f'data-tooltip="{tooltip}">{name}</a>'
            )
        return entity_pattern.sub(replacer, text_segment)
    
    # Split HTML into tags and text, only process text parts
    parts = re.split(r'(<[^>]+>)', html_content)
    result = []
    inside_link = 0
    inside_skip = False
    
    for part in parts:
        if part.startswith('<'):
            tag_lower = part.lower()
            if '<a ' in tag_lower or '<a>' in tag_lower:
                inside_link += 1
            elif '</a' in tag_lower:
                inside_link = max(0, inside_link - 1)
            elif tag_lower.startswith('<script') or tag_lower.startswith('<style'):
                inside_skip = True
            elif tag_lower.startswith('</script') or tag_lower.startswith('</style'):
                inside_skip = False
            # Skip entity-name headers and tooltip attributes to avoid self-linking
            elif 'entity-name' in tag_lower or 'data-tooltip' in tag_lower:
                inside_link += 1
            elif '</h4' in tag_lower or '</h3' in tag_lower:
                inside_link = max(0, inside_link - 1)
            result.append(part)
        else:
            if inside_link > 0 or inside_skip:
                result.append(part)
            else:
                result.append(replace_in_text(part))
    
    return ''.join(result)

# ============================================================
# MAIN DOCUMENT PROCESSING
# ============================================================

def process_base_document(lines):
    """Process the base rules document into HTML sections"""
    sections = []
    
    # Define major sections with their line ranges
    # We'll process the document linearly, identifying sections
    current_section = None
    current_content = []
    section_stack = []
    
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        
        # Detect major headers (all caps, short lines)
        is_major = (re.match(r'^[А-ЯЁІЇЄҐA-Z\s]{4,}$', line) and 
                   len(line.strip()) < 60 and
                   line.strip() in get_major_sections())
        
        if is_major:
            if current_section:
                sections.append((current_section, '\n'.join(current_content)))
            current_section = line.strip()
            current_content = []
        else:
            current_content.append(line)
        
        i += 1
    
    if current_section:
        sections.append((current_section, '\n'.join(current_content)))
    
    return sections

def get_major_sections():
    """Return list of known major section headers"""
    return {
        'ОСНОВА', 'ХАРАКТЕРИСТИКИ', 'БОНУСЫ ХАРАКТЕРИСТИК',
        'ИГРОВЫЕ КОСТИ', 'ОКРУГЛЕНИЕ и УМНОЖЕНИЕ', 'ОСНОВНАЯ МЕХАНИКА',
        'ПРОВЕРКИ УМЕНИЙ', 'ПРОВЕРКИ ХАРАКТЕРИСТИК',
        'ДЛИТЕЛЬНЫЕ ПРОВЕРКИ', 'ВСТРЕЧНЫЕ ПРОВЕРКИ', 'КОМБИНИРОВАННЫЕ ПРОВЕРКИ',
        'СЛОЖНОСТЬ ПРОВЕРКИ', 'ПОМОЩЬ', 'ОЧКИ СУДЬБЫ',
        'СОЗДАНИЕ ПЕРСОНАЖА', 'УМЕНИЯ', 'ТАЛАНТЫ', 'ЧЕРТЫ',
        'БОЙ', 'ПСИХОСИЛЫ',
        'ДВИЖЕНИЕ', 'РАНЫ И ИСЦЕЛЕНИЕ', 'КРИТИЧЕСКИЙ УРОН',
        'УСЛОВИЯ И СОСТОЯНИЯ', 'ОПЫТ И РАНГИ',
    }

def process_document_to_html(base_lines, arsenal_lines):
    """Main processing function - converts both documents to a single HTML page"""
    
    # ============================================================
    # PHASE 1: Extract and register all entities
    # ============================================================
    
    # Register characteristics
    characteristics = [
        ('Weapon Skill', 'WS', 'Определяет компетентность персонажа во всех формах ближнего боя.'),
        ('Ballistic Skill', 'BS', 'Отображает точность стрельбы персонажа из всего стрелкового оружия.'),
        ('Strength', 'S', 'Измеряет мышцы и физическую силу персонажа.'),
        ('Toughness', 'T', 'Определяет здоровье, стойкость и сопротивляемость персонажа.'),
        ('Agility', 'A', 'Измеряет скорость, рефлексы и чувство равновесия персонажа.'),
        ('Intelligence', 'I', 'Отображает проницательность, сообразительность и образование персонажа.'),
        ('Perception', 'P', 'Определяет бдительность персонажа и остроту органов чувств.'),
        ('Willpower', 'WP', 'Измеряет ментальную силу и стойкость.'),
        ('Fellowship', 'F', 'Отображает убедительность персонажа и силу личности.'),
    ]
    for name, abbr, desc in characteristics:
        register_entity(name, 'characteristic', desc)
    
    # Find and parse talents section
    talents_start = None
    for i, line in enumerate(base_lines):
        if line.strip() == 'ТАЛАНТЫ' and i > 2000:  # The main talents section, not the intro mention
            talents_start = i + 1
            break
    
    talents = OrderedDict()
    if talents_start:
        talents, _ = parse_talents(base_lines, talents_start)
    
    for name, content in talents.items():
        short = get_short_description(content)
        register_entity(name, 'talent', short)
    
    # Find and parse traits section
    traits_start = None
    for i, line in enumerate(base_lines):
        if line.strip() == 'ЧЕРТЫ' and i > 4000:
            traits_start = i + 1
            break
    
    traits = OrderedDict()
    if traits_start:
        traits, _ = parse_traits(base_lines, traits_start)
    
    for name, content in traits.items():
        short = get_short_description(content)
        register_entity(name, 'trait', short)
    
    # Find and parse skills section  
    skills_start = None
    for i, line in enumerate(base_lines):
        if line.strip() == 'УМЕНИЯ' and i > 2000:
            skills_start = i + 1
            break
    
    skills = OrderedDict()
    if skills_start:
        skills, _ = parse_skills(base_lines, skills_start)
    
    for name, content in skills.items():
        short = get_short_description(content)
        register_entity(name, 'skill', short)
    
    # Parse weapon properties from arsenal
    props_start = None
    for i, line in enumerate(arsenal_lines):
        if line.strip() == 'Свойства Оружия':
            props_start = i + 1
            break
    
    weapon_props = OrderedDict()
    if props_start:
        weapon_props, _ = parse_weapon_properties(arsenal_lines, props_start)
    
    for name, content in weapon_props.items():
        short = get_short_description(content)
        register_entity(name, 'property', short)
    
    # Parse weapons from arsenal (find weapon names in tables)
    weapon_names = extract_weapon_names(arsenal_lines)
    for name in weapon_names:
        register_entity(name, 'weapon', '')
    
    print(f"Registered entities: {len(entities)} total")
    print(f"  Talents: {len(talents)}")
    print(f"  Traits: {len(traits)}")
    print(f"  Skills: {len(skills)}")
    print(f"  Weapon Properties: {len(weapon_props)}")
    print(f"  Weapons: {len(weapon_names)}")
    
    # ============================================================
    # PHASE 2: Generate HTML
    # ============================================================
    
    html = generate_full_html(base_lines, arsenal_lines, talents, traits, skills, weapon_props)
    
    return html

def extract_weapon_names(arsenal_lines):
    """Extract weapon names from arsenal tables"""
    names = []
    # Weapon names appear before type indicators like SP, Las, Bolt, etc.
    # They're usually Russian names on their own line
    weapon_types = {'SP', 'Las', 'Bolt', 'Flame', 'Plasma', 'Melta', 'Launcher', 
                    'Exotic', 'Power', 'Chain', 'Shock', 'Low-Tech', 'Force', 'Xenos'}
    
    for i, line in enumerate(arsenal_lines):
        stripped = line.strip()
        # Check if next line is a weapon type indicator
        if i + 1 < len(arsenal_lines):
            next_line = arsenal_lines[i + 1].strip()
            if next_line in weapon_types:
                # This line is likely a weapon name
                if stripped and len(stripped) < 60 and not stripped.startswith(('•', '-', '+', '(')):
                    if not re.match(r'^\d', stripped) and stripped not in ('Название', 'Тип', 'Свойства'):
                        names.append(stripped)
    
    return names

def generate_full_html(base_lines, arsenal_lines, talents, traits, skills, weapon_props):
    """Generate the complete HTML document"""
    
    # Build navigation structure
    nav_items = build_navigation(base_lines, arsenal_lines, talents, traits, skills)
    
    # Build main content
    base_content = build_base_html(base_lines, talents, traits, skills)
    arsenal_content = build_arsenal_html(arsenal_lines, weapon_props)
    
    # Combine content
    main_content = base_content + arsenal_content
    
    # Apply cross-references
    print("  Applying cross-references...")
    main_content = build_cross_references(main_content)
    
    # Build tooltip data as JSON
    tooltip_data = {}
    for name, entity in entities.items():
        tooltip_data[name] = {
            'type': entity.entity_type,
            'anchor': entity.anchor_id,
            'desc': entity.short_desc
        }
    
    html = HTML_TEMPLATE.format(
        nav_html=build_nav_html(nav_items),
        content_html=main_content,
        tooltip_json=json.dumps(tooltip_data, ensure_ascii=False, indent=None),
        entity_count=len(entities)
    )
    
    return html

def build_navigation(base_lines, arsenal_lines, talents, traits, skills):
    """Build hierarchical navigation structure"""
    nav = []
    
    # Base document sections
    nav.append(('ОСНОВА', 'osnova', [
        ('Характеристики', 'harakteristiki'),
        ('Игровые Кости', 'igrovye-kosti'),
        ('Основная Механика', 'osnovnaya-mehanika'),
        ('Проверки Умений', 'proverki-umenij'),
        ('Проверки Характеристик', 'proverki-harakteristik'),
        ('Степени Успеха и Провала', 'stepeni-uspeha-i-provala'),
        ('Длительные Проверки', 'dlitelnye-proverki'),
        ('Встречные Проверки', 'vstrechnye-proverki'),
        ('Комбинированные Проверки', 'kombinirovannye-proverki'),
        ('Сложность Проверки', 'slozhnost-proverki'),
        ('Помощь', 'pomosch'),
        ('Очки Судьбы', 'ochki-sudby'),
    ]))
    
    nav.append(('СОЗДАНИЕ ПЕРСОНАЖА', 'sozdanie-personazha', [
        ('Генерация Характеристик', 'generatsiya-harakteristik'),
        ('Родные Миры', 'rodnye-miry'),
        ('Предыстории', 'predystorii'),
    ]))
    
    nav.append(('УМЕНИЯ', 'umeniya', [
        (name, make_anchor(name)) for name in list(skills.keys())[:30]
    ]))
    
    nav.append(('ТАЛАНТЫ', 'talanty', [
        (name, make_anchor(name)) for name in list(talents.keys())[:20]
    ] + [('... все таланты', 'talanty')]))
    
    nav.append(('ЧЕРТЫ', 'cherty', [
        (name, make_anchor(name)) for name in list(traits.keys())[:15]
    ] + [('... все черты', 'cherty')]))
    
    nav.append(('БОЙ', 'boj', [
        ('Структура Раунда', 'struktura-raunda'),
        ('Действия', 'dejstviya'),
        ('Урон и Раны', 'uron-i-rany'),
    ]))
    
    nav.append(('ПСИХОСИЛЫ', 'psihosilyy', []))
    
    nav.append(('АРСЕНАЛ', 'arsenal', [
        ('Редкость', 'redkost'),
        ('Качество Снаряжения', 'kachestvo-snaryazheniya'),
        ('Свойства Оружия', 'svojstva-oruzhiya'),
        ('Стрелковое Оружие', 'strelkovoe-oruzhie'),
        ('Рукопашное Оружие', 'rukopashnoe-oruzhie'),
        ('Броня', 'bronya'),
        ('Снаряжение', 'snaryazhenie'),
    ]))
    
    return nav

def build_nav_html(nav_items):
    """Generate sidebar navigation HTML"""
    html = '<nav class="sidebar-nav">\n'
    html += '<div class="nav-header">ROGUE TRADER</div>\n'
    html += '<div class="nav-subtitle">HamEd v0.93</div>\n'
    html += '<div class="nav-search"><input type="text" id="nav-search" placeholder="Поиск..." /></div>\n'
    
    for section_name, section_id, children in nav_items:
        html += f'<div class="nav-section">\n'
        html += f'  <a href="#{section_id}" class="nav-section-title">{escape(section_name)}</a>\n'
        if children:
            html += f'  <div class="nav-children">\n'
            for child_name, child_id in children:
                html += f'    <a href="#{child_id}" class="nav-item">{escape(child_name)}</a>\n'
            html += f'  </div>\n'
        html += f'</div>\n'
    
    html += '</nav>\n'
    return html

def build_base_html(base_lines, talents, traits, skills):
    """Build HTML content for the base rules document"""
    html_parts = []
    
    # Process the base document line by line, creating sections
    full_text = '\n'.join(base_lines)
    
    # Split into major sections
    sections = split_into_sections(base_lines)
    
    for section_title, section_lines in sections:
        anchor = make_anchor(section_title)
        
        if section_title == 'ТАЛАНТЫ':
            html_parts.append(render_talents_section(talents))
        elif section_title == 'ЧЕРТЫ':
            html_parts.append(render_traits_section(traits))
        elif section_title == 'УМЕНИЯ' and len(section_lines) > 100:
            html_parts.append(render_skills_section(skills, section_lines))
        else:
            html_parts.append(render_generic_section(section_title, anchor, section_lines))
    
    return '\n'.join(html_parts)

def split_into_sections(lines):
    """Split document into sections based on major headers"""
    sections = []
    current_title = None
    current_lines = []
    
    major_headers = get_major_sections()
    
    for line in lines:
        stripped = line.strip()
        if stripped in major_headers:
            if current_title is not None:
                sections.append((current_title, current_lines))
            current_title = stripped
            current_lines = []
        else:
            current_lines.append(line)
    
    if current_title:
        sections.append((current_title, current_lines))
    
    return sections

def render_generic_section(title, anchor, lines):
    """Render a generic section with paragraphs and tables"""
    html = f'<section id="{anchor}" class="content-section">\n'
    html += f'<h2 class="section-title">{escape(title)}</h2>\n'
    
    # Process lines into paragraphs
    current_para = []
    in_table = False
    table_rows = []
    table_header_line = None
    
    for line in lines:
        stripped = line.strip()
        
        if not stripped:
            if current_para:
                html += f'<p>{escape(" ".join(current_para))}</p>\n'
                current_para = []
            continue
        
        # Detect sub-headers (mixed case, short)
        if (len(stripped) < 60 and 
            re.match(r'^[А-ЯA-Z][а-яa-zА-ЯA-Z\s\-()]+$', stripped) and
            not stripped.startswith(('•', '-', '+', '–'))):
            if current_para:
                html += f'<p>{escape(" ".join(current_para))}</p>\n'
                current_para = []
            sub_anchor = make_anchor(stripped)
            html += f'<h3 id="{sub_anchor}" class="sub-title">{escape(stripped)}</h3>\n'
        # Detect list items
        elif stripped.startswith(('•', '–')) or re.match(r'^[-•]\s', stripped):
            if current_para:
                html += f'<p>{escape(" ".join(current_para))}</p>\n'
                current_para = []
            html += f'<li class="list-item">{escape(stripped.lstrip("•–- "))}</li>\n'
        # Detect modifier lines like +30: or -10:
        elif re.match(r'^[+\-]\d+:', stripped):
            if current_para:
                html += f'<p>{escape(" ".join(current_para))}</p>\n'
                current_para = []
            html += f'<div class="modifier-line">{escape(stripped)}</div>\n'
        else:
            current_para.append(stripped)
    
    if current_para:
        html += f'<p>{escape(" ".join(current_para))}</p>\n'
    
    html += '</section>\n'
    return html

def render_talents_section(talents):
    """Render the talents section with individual talent cards"""
    html = '<section id="talanty" class="content-section">\n'
    html += '<h2 class="section-title">ТАЛАНТЫ</h2>\n'
    html += '<p>Таланты — это улучшения, позволяющие персонажу использовать свои умения по-новому или выходить за рамки возможностей, доступных обычным людям.</p>\n'
    html += '<div class="entity-grid">\n'
    
    for name, content in talents.items():
        anchor = make_anchor(name)
        lines = content.split('\n')
        
        # Extract metadata
        tier = ""
        requirements = ""
        aptitude = ""
        desc_lines = []
        
        for line in lines[1:]:  # Skip name line
            stripped = line.strip()
            if stripped.startswith('Tier:'):
                tier = stripped.replace('Tier:', '').strip()
            elif stripped.startswith('Требования:'):
                requirements = stripped.replace('Требования:', '').strip()
            elif stripped.startswith('Склонность:'):
                aptitude = stripped.replace('Склонность:', '').strip()
            elif stripped:
                desc_lines.append(stripped)
        
        description = ' '.join(desc_lines)
        
        html += f'<div id="{anchor}" class="entity-card talent-card">\n'
        html += f'  <div class="entity-header">\n'
        html += f'    <h4 class="entity-name">{escape(name)}</h4>\n'
        if tier:
            html += f'    <span class="tier-badge">Tier {escape(tier)}</span>\n'
        html += f'  </div>\n'
        if requirements:
            html += f'  <div class="entity-meta"><span class="meta-label">Требования:</span> {escape(requirements)}</div>\n'
        if aptitude:
            html += f'  <div class="entity-meta"><span class="meta-label">Склонность:</span> {escape(aptitude)}</div>\n'
        html += f'  <div class="entity-description">{escape(description)}</div>\n'
        html += f'</div>\n'
    
    html += '</div>\n</section>\n'
    return html

def render_traits_section(traits):
    """Render the traits section"""
    html = '<section id="cherty" class="content-section">\n'
    html += '<h2 class="section-title">ЧЕРТЫ</h2>\n'
    html += '<p>Черты — следствие существования человека: странной анатомии, мутации, эволюции или воздействия Варпа.</p>\n'
    html += '<div class="entity-grid">\n'
    
    for name, content in traits.items():
        anchor = make_anchor(name)
        lines = content.split('\n')
        desc_lines = [l.strip() for l in lines[1:] if l.strip()]
        description = ' '.join(desc_lines)
        
        html += f'<div id="{anchor}" class="entity-card trait-card">\n'
        html += f'  <h4 class="entity-name">{escape(name)}</h4>\n'
        html += f'  <div class="entity-description">{escape(description)}</div>\n'
        html += f'</div>\n'
    
    html += '</div>\n</section>\n'
    return html

def render_skills_section(skills, all_lines):
    """Render the skills section"""
    html = '<section id="umeniya" class="content-section">\n'
    html += '<h2 class="section-title">УМЕНИЯ</h2>\n'
    
    # Add intro text (lines before first skill)
    intro_lines = []
    for line in all_lines:
        if re.match(r'^[A-Z][A-Za-z\s]+\s*\([A-Za-z/\s]+\)\s*$', line.strip()):
            break
        intro_lines.append(line)
    
    if intro_lines:
        intro_text = ' '.join(l.strip() for l in intro_lines if l.strip())
        if intro_text:
            html += f'<p>{escape(intro_text[:500])}</p>\n'
    
    html += '<div class="entity-grid skills-grid">\n'
    
    for name, content in skills.items():
        anchor = make_anchor(name)
        lines = content.split('\n')
        
        # Extract metadata
        aptitude = ""
        descriptor = ""
        usage = ""
        desc_lines = []
        modifiers = []
        specials = []
        in_special = False
        special_name = ""
        
        for line in lines[1:]:
            stripped = line.strip()
            if stripped.startswith('Склонности:'):
                aptitude = stripped.replace('Склонности:', '').strip()
            elif stripped.startswith('Дескриптор:'):
                descriptor = stripped.replace('Дескриптор:', '').strip()
            elif stripped.startswith('Использование умения:'):
                usage = stripped.replace('Использование умения:', '').strip()
            elif re.match(r'^[+\-]\d+:', stripped):
                modifiers.append(stripped)
            elif stripped.startswith('Особые применения'):
                in_special = True
            elif in_special:
                if stripped and not stripped.startswith('+') and not stripped.startswith('-') and len(stripped) < 40 and re.match(r'^[А-ЯA-Z]', stripped):
                    special_name = stripped
                    specials.append((special_name, []))
                elif specials:
                    specials[-1][1].append(stripped)
                else:
                    desc_lines.append(stripped)
            elif stripped:
                desc_lines.append(stripped)
        
        description = ' '.join(desc_lines[:5])  # First 5 meaningful lines
        
        html += f'<div id="{anchor}" class="entity-card skill-card">\n'
        html += f'  <div class="entity-header">\n'
        html += f'    <h4 class="entity-name">{escape(name)}</h4>\n'
        if descriptor:
            html += f'    <span class="descriptor-badge">{escape(descriptor)}</span>\n'
        html += f'  </div>\n'
        if aptitude:
            html += f'  <div class="entity-meta"><span class="meta-label">Склонности:</span> {escape(aptitude)}</div>\n'
        if usage:
            html += f'  <div class="entity-meta"><span class="meta-label">Время:</span> {escape(usage)}</div>\n'
        html += f'  <div class="entity-description">{escape(description)}</div>\n'
        
        if modifiers:
            html += f'  <details class="modifiers-details">\n'
            html += f'    <summary>Модификаторы</summary>\n'
            html += f'    <div class="modifiers-list">\n'
            for mod in modifiers:
                html += f'      <div class="modifier-line">{escape(mod)}</div>\n'
            html += f'    </div>\n'
            html += f'  </details>\n'
        
        if specials:
            html += f'  <details class="specials-details">\n'
            html += f'    <summary>Особые применения</summary>\n'
            for sp_name, sp_lines in specials:
                html += f'    <div class="special-use">\n'
                html += f'      <h5>{escape(sp_name)}</h5>\n'
                html += f'      <p>{escape(" ".join(sp_lines))}</p>\n'
                html += f'    </div>\n'
            html += f'  </details>\n'
        
        html += f'</div>\n'
    
    html += '</div>\n</section>\n'
    return html

def build_arsenal_html(arsenal_lines, weapon_props):
    """Build HTML content for the Arsenal document"""
    html_parts = []
    html_parts.append('<section id="arsenal" class="content-section arsenal-section">\n')
    html_parts.append('<h2 class="section-title">АРСЕНАЛ</h2>\n')
    
    # Process arsenal content
    sections = split_arsenal_sections(arsenal_lines)
    
    for section_title, section_lines in sections:
        anchor = make_anchor(section_title)
        
        if section_title == 'Свойства Оружия':
            html_parts.append(render_weapon_props_section(weapon_props))
        elif 'ОРУЖИЕ' in section_title or 'ОРУЖИ' in section_title:
            html_parts.append(render_weapon_table_section(section_title, anchor, section_lines))
        else:
            html_parts.append(render_generic_section(section_title, anchor, section_lines))
    
    html_parts.append('</section>\n')
    return '\n'.join(html_parts)

def split_arsenal_sections(lines):
    """Split arsenal document into sections"""
    sections = []
    current_title = None
    current_lines = []
    
    arsenal_headers = {
        'АРСЕНАЛ', 'РЕДКОСТЬ', 'КАЧЕСТВО СНАРЯЖЕНИЯ', 'Свойства Оружия',
        'СТРЕЛКОВОЕ ОРУЖИЕ', 'ТВЕРДОТЕЛЬНОЕ ОРУЖИЕ', 'ЛАЗЕРНОЕ ОРУЖИЕ',
        'БОЛТЕРНОЕ ОРУЖИЕ', 'ПЛАЗМЕННОЕ ОРУЖИЕ', 'ОРУЖИЕ РАСПЛАВА',
        'ОГНЕМЕТНОЕ ОРУЖИЕ', 'ЭКЗОТИЧЕСКОЕ СТРЕЛКОВОЕ ОРУЖИЕ',
        'РУКОПАШНОЕ ОРУЖИЕ', 'НИЗКОТЕХНОЛОГИЧНОЕ ОРУЖИЕ',
        'ЦЕПНОЕ ОРУЖИЕ', 'ШОКОВОЕ ОРУЖИЕ', 'СИЛОВОЕ ОРУЖИЕ',
        'ЭКЗОТИЧЕСКОЕ РУКОПАШНОЕ ОРУЖИЕ', 'ГРАНАТЫ', 'МЕТАТЕЛЬНОЕ ОРУЖИЕ',
        'БРОНЯ', 'СНАРЯЖЕНИЕ', 'КИБЕРНЕТИКА', 'БОЕПРИПАСЫ',
        'МОДИФИКАЦИИ ОРУЖИЯ', 'СИЛОВЫЕ ЩИТЫ', 'ТРАНСПОРТ',
    }
    
    for line in lines:
        stripped = line.strip()
        if stripped in arsenal_headers or (stripped.isupper() and len(stripped) > 3 and len(stripped) < 50 and 'ОРУЖИЕ' in stripped):
            if current_title:
                sections.append((current_title, current_lines))
            current_title = stripped
            current_lines = []
        else:
            current_lines.append(line)
    
    if current_title:
        sections.append((current_title, current_lines))
    
    return sections

def render_weapon_props_section(weapon_props):
    """Render weapon properties section"""
    html = '<div id="svojstva-oruzhiya" class="subsection">\n'
    html += '<h3 class="sub-title">Свойства Оружия</h3>\n'
    html += '<div class="entity-grid">\n'
    
    for name, content in weapon_props.items():
        anchor = make_anchor(name)
        lines = content.split('\n')
        desc_lines = [l.strip() for l in lines[1:] if l.strip()]
        description = ' '.join(desc_lines)
        
        html += f'<div id="{anchor}" class="entity-card property-card">\n'
        html += f'  <h4 class="entity-name">{escape(name)}</h4>\n'
        html += f'  <div class="entity-description">{escape(description)}</div>\n'
        html += f'</div>\n'
    
    html += '</div>\n</div>\n'
    return html

def render_weapon_table_section(title, anchor, lines):
    """Render a weapon category with its table"""
    html = f'<div id="{anchor}" class="subsection weapon-category">\n'
    html += f'<h3 class="sub-title">{escape(title)}</h3>\n'
    
    # Try to parse weapon table data
    weapons = parse_weapon_table_lines(lines)
    
    if weapons:
        html += '<div class="table-wrapper"><table class="weapon-table">\n'
        html += '<thead><tr><th>Название</th><th>Тип</th><th>Range</th><th>RoF</th><th>Dmg</th><th>Pen</th><th>Clip</th><th>Rld</th><th>Свойства</th><th>Wt</th><th>Rarity</th></tr></thead>\n'
        html += '<tbody>\n'
        for w in weapons:
            w_anchor = make_anchor(w.get('name', ''))
            html += f'<tr id="{w_anchor}">'
            html += f'<td class="weapon-name">{escape(w.get("name", ""))}</td>'
            html += f'<td>{escape(w.get("type", ""))}</td>'
            html += f'<td>{escape(w.get("range", ""))}</td>'
            html += f'<td>{escape(w.get("rof", ""))}</td>'
            html += f'<td class="damage">{escape(w.get("dmg", ""))}</td>'
            html += f'<td>{escape(w.get("pen", ""))}</td>'
            html += f'<td>{escape(w.get("clip", ""))}</td>'
            html += f'<td>{escape(w.get("rld", ""))}</td>'
            html += f'<td class="properties">{escape(w.get("properties", ""))}</td>'
            html += f'<td>{escape(w.get("wt", ""))}</td>'
            html += f'<td class="rarity">{escape(w.get("rarity", ""))}</td>'
            html += '</tr>\n'
        html += '</tbody></table></div>\n'
    else:
        # Fall back to paragraph rendering
        for line in lines:
            stripped = line.strip()
            if stripped:
                html += f'<p>{escape(stripped)}</p>\n'
    
    html += '</div>\n'
    return html

def parse_weapon_table_lines(lines):
    """Parse weapon data from sequential lines (column-per-line format)"""
    weapons = []
    weapon_types = {'SP', 'Las', 'Bolt', 'Flame', 'Plasma', 'Melta', 'Launcher', 
                    'Exotic', 'Power', 'Chain', 'Shock', 'Low-Tech', 'Force', 'Xenos',
                    'Grenade', 'Thrown'}
    class_types = {'Pistol', 'Basic', 'Rifle', 'Heavy', 'Melee', 'Thrown', 'Grenade'}
    
    i = 0
    while i < len(lines):
        stripped = lines[i].strip()
        
        # Look for weapon type indicator
        if stripped in weapon_types and i >= 1:
            # Go back to find weapon name
            name_idx = i - 1
            while name_idx >= 0 and not lines[name_idx].strip():
                name_idx -= 1
            
            if name_idx >= 0:
                name = lines[name_idx].strip()
                # Also check if name continues from previous line
                if name_idx > 0 and lines[name_idx-1].strip() and len(lines[name_idx-1].strip()) < 30:
                    prev = lines[name_idx-1].strip()
                    if not prev in weapon_types and prev not in class_types and not re.match(r'^\d', prev):
                        name = prev + ' ' + name
                
                weapon = {'name': name, 'type': stripped}
                
                # Read subsequent fields
                j = i + 1
                field_order = ['class', 'range', 'rof', 'dmg', 'pen', 'clip', 'rld', 'properties', 'wt', 'rarity']
                field_idx = 0
                
                while j < len(lines) and field_idx < len(field_order):
                    val = lines[j].strip()
                    if not val:
                        j += 1
                        continue
                    
                    # Stop if we hit another weapon name (followed by weapon type)
                    if j + 1 < len(lines) and lines[j+1].strip() in weapon_types:
                        break
                    if j + 2 < len(lines) and lines[j+2].strip() in weapon_types and not lines[j+1].strip():
                        break
                    
                    field = field_order[field_idx]
                    weapon[field] = val
                    field_idx += 1
                    j += 1
                
                if len(weapon) > 3:  # Has meaningful data
                    weapons.append(weapon)
        
        i += 1
    
    return weapons

# ============================================================
# HTML TEMPLATE
# ============================================================

HTML_TEMPLATE = '''<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Rogue Trader HamEd v0.93 — Правила</title>
    <style>
        :root {{
            --bg-primary: #1a1a2e;
            --bg-secondary: #16213e;
            --bg-card: #0f3460;
            --bg-hover: #1a4080;
            --text-primary: #e0e0e0;
            --text-secondary: #b0b0b0;
            --text-dim: #808080;
            --accent-gold: #c9a227;
            --accent-red: #8b0000;
            --accent-red-light: #c41e3a;
            --accent-blue: #4a90d9;
            --border-color: #2a2a4a;
            --border-gold: #8b7020;
            --talent-color: #4a90d9;
            --trait-color: #9b59b6;
            --skill-color: #27ae60;
            --weapon-color: #e74c3c;
            --property-color: #f39c12;
            --characteristic-color: #c9a227;
            --sidebar-width: 280px;
            --font-main: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            --font-header: 'Georgia', 'Times New Roman', serif;
        }}

        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: var(--font-main);
            background: var(--bg-primary);
            color: var(--text-primary);
            line-height: 1.6;
            overflow-x: hidden;
        }}

        /* SIDEBAR */
        .sidebar {{
            position: fixed;
            top: 0;
            left: 0;
            width: var(--sidebar-width);
            height: 100vh;
            background: var(--bg-secondary);
            border-right: 1px solid var(--border-gold);
            overflow-y: auto;
            z-index: 1000;
            padding: 1rem 0;
        }}

        .nav-header {{
            font-family: var(--font-header);
            font-size: 1.4rem;
            color: var(--accent-gold);
            text-align: center;
            padding: 0.5rem 1rem;
            text-transform: uppercase;
            letter-spacing: 3px;
            border-bottom: 1px solid var(--border-gold);
        }}

        .nav-subtitle {{
            text-align: center;
            color: var(--text-dim);
            font-size: 0.8rem;
            padding: 0.3rem;
            margin-bottom: 0.5rem;
        }}

        .nav-search {{
            padding: 0.5rem 1rem;
        }}

        .nav-search input {{
            width: 100%;
            padding: 0.4rem 0.6rem;
            background: var(--bg-primary);
            border: 1px solid var(--border-color);
            color: var(--text-primary);
            border-radius: 4px;
            font-size: 0.85rem;
        }}

        .nav-search input:focus {{
            outline: none;
            border-color: var(--accent-gold);
        }}

        .nav-section {{
            margin: 0.3rem 0;
        }}

        .nav-section-title {{
            display: block;
            padding: 0.5rem 1rem;
            color: var(--accent-gold);
            text-decoration: none;
            font-weight: bold;
            font-size: 0.85rem;
            text-transform: uppercase;
            letter-spacing: 1px;
            transition: background 0.2s;
        }}

        .nav-section-title:hover {{
            background: var(--bg-hover);
        }}

        .nav-children {{
            display: none;
            padding-left: 0.5rem;
        }}

        .nav-section:hover .nav-children,
        .nav-section.active .nav-children {{
            display: block;
        }}

        .nav-item {{
            display: block;
            padding: 0.25rem 1.5rem;
            color: var(--text-secondary);
            text-decoration: none;
            font-size: 0.8rem;
            transition: color 0.2s, padding-left 0.2s;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }}

        .nav-item:hover {{
            color: var(--accent-gold);
            padding-left: 1.8rem;
        }}

        /* MAIN CONTENT */
        .main-content {{
            margin-left: var(--sidebar-width);
            padding: 2rem 3rem;
            max-width: 1000px;
        }}

        .content-section {{
            margin-bottom: 3rem;
            padding-bottom: 2rem;
            border-bottom: 1px solid var(--border-color);
        }}

        .section-title {{
            font-family: var(--font-header);
            font-size: 2rem;
            color: var(--accent-gold);
            margin-bottom: 1.5rem;
            padding-bottom: 0.5rem;
            border-bottom: 2px solid var(--accent-red);
            text-transform: uppercase;
            letter-spacing: 2px;
        }}

        .sub-title {{
            font-family: var(--font-header);
            font-size: 1.4rem;
            color: var(--accent-gold);
            margin: 1.5rem 0 0.8rem;
            opacity: 0.9;
        }}

        p {{
            margin-bottom: 0.8rem;
            text-align: justify;
        }}

        .modifier-line {{
            font-family: monospace;
            font-size: 0.9rem;
            padding: 0.2rem 0.5rem;
            margin: 0.2rem 0;
            border-left: 3px solid var(--accent-gold);
            background: rgba(201, 162, 39, 0.05);
        }}

        .list-item {{
            margin: 0.3rem 0 0.3rem 1.5rem;
            list-style: none;
            position: relative;
        }}

        .list-item::before {{
            content: '⚔';
            position: absolute;
            left: -1.3rem;
            color: var(--accent-red-light);
        }}

        /* ENTITY CARDS */
        .entity-grid {{
            display: grid;
            gap: 1rem;
        }}

        .entity-card {{
            background: var(--bg-card);
            border: 1px solid var(--border-color);
            border-radius: 6px;
            padding: 1rem 1.2rem;
            transition: border-color 0.3s, box-shadow 0.3s;
        }}

        .entity-card:hover {{
            border-color: var(--accent-gold);
            box-shadow: 0 0 10px rgba(201, 162, 39, 0.15);
        }}

        .entity-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 0.5rem;
        }}

        .entity-name {{
            color: var(--text-primary);
            font-size: 1.1rem;
            margin-bottom: 0.3rem;
        }}

        .talent-card .entity-name {{ color: var(--talent-color); }}
        .trait-card .entity-name {{ color: var(--trait-color); }}
        .skill-card .entity-name {{ color: var(--skill-color); }}
        .property-card .entity-name {{ color: var(--property-color); }}

        .tier-badge {{
            background: var(--accent-red);
            color: white;
            padding: 0.15rem 0.5rem;
            border-radius: 3px;
            font-size: 0.75rem;
            font-weight: bold;
        }}

        .descriptor-badge {{
            background: var(--skill-color);
            color: white;
            padding: 0.15rem 0.5rem;
            border-radius: 3px;
            font-size: 0.75rem;
        }}

        .entity-meta {{
            font-size: 0.85rem;
            color: var(--text-secondary);
            margin-bottom: 0.3rem;
        }}

        .meta-label {{
            color: var(--accent-gold);
            font-weight: bold;
        }}

        .entity-description {{
            font-size: 0.9rem;
            color: var(--text-secondary);
            line-height: 1.5;
        }}

        details {{
            margin-top: 0.5rem;
        }}

        summary {{
            cursor: pointer;
            color: var(--accent-gold);
            font-size: 0.85rem;
            padding: 0.3rem 0;
        }}

        summary:hover {{
            color: var(--accent-red-light);
        }}

        .modifiers-list {{
            padding: 0.5rem;
            background: rgba(0,0,0,0.2);
            border-radius: 4px;
            margin-top: 0.3rem;
        }}

        .special-use h5 {{
            color: var(--accent-gold);
            margin: 0.5rem 0 0.2rem;
        }}

        /* WEAPON TABLES */
        .table-wrapper {{
            overflow-x: auto;
            margin: 1rem 0;
        }}

        .weapon-table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 0.8rem;
        }}

        .weapon-table th {{
            background: var(--accent-red);
            color: white;
            padding: 0.5rem;
            text-align: left;
            font-weight: bold;
            white-space: nowrap;
        }}

        .weapon-table td {{
            padding: 0.4rem 0.5rem;
            border-bottom: 1px solid var(--border-color);
            vertical-align: top;
        }}

        .weapon-table tr:hover td {{
            background: var(--bg-hover);
        }}

        .weapon-table .weapon-name {{
            color: var(--weapon-color);
            font-weight: bold;
            white-space: nowrap;
        }}

        .weapon-table .damage {{
            color: var(--accent-red-light);
            font-weight: bold;
        }}

        .weapon-table .properties {{
            max-width: 200px;
            font-size: 0.75rem;
        }}

        .weapon-table .rarity {{
            font-style: italic;
            color: var(--text-dim);
        }}

        /* DATA TABLE (generic) */
        .data-table {{
            width: 100%;
            border-collapse: collapse;
            margin: 1rem 0;
        }}

        .data-table th, .data-table td {{
            padding: 0.4rem 0.6rem;
            border: 1px solid var(--border-color);
            text-align: left;
        }}

        .data-table th {{
            background: var(--bg-card);
            color: var(--accent-gold);
        }}

        /* ENTITY LINKS & TOOLTIPS */
        .entity-link {{
            text-decoration: none;
            border-bottom: 1px dotted;
            cursor: pointer;
            transition: color 0.2s;
        }}

        .entity-link.talent {{ color: var(--talent-color); border-color: var(--talent-color); }}
        .entity-link.trait {{ color: var(--trait-color); border-color: var(--trait-color); }}
        .entity-link.skill {{ color: var(--skill-color); border-color: var(--skill-color); }}
        .entity-link.weapon {{ color: var(--weapon-color); border-color: var(--weapon-color); }}
        .entity-link.property {{ color: var(--property-color); border-color: var(--property-color); }}
        .entity-link.characteristic {{ color: var(--characteristic-color); border-color: var(--characteristic-color); }}

        .entity-link:hover {{
            opacity: 0.8;
        }}

        .tooltip {{
            position: fixed;
            background: var(--bg-secondary);
            border: 1px solid var(--accent-gold);
            border-radius: 6px;
            padding: 0.8rem 1rem;
            max-width: 350px;
            z-index: 9999;
            pointer-events: none;
            opacity: 0;
            transition: opacity 0.2s;
            box-shadow: 0 4px 12px rgba(0,0,0,0.5);
        }}

        .tooltip.visible {{
            opacity: 1;
        }}

        .tooltip-name {{
            font-weight: bold;
            color: var(--accent-gold);
            margin-bottom: 0.3rem;
        }}

        .tooltip-type {{
            font-size: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 0.4rem;
            padding: 0.1rem 0.4rem;
            display: inline-block;
            border-radius: 3px;
        }}

        .tooltip-type.talent {{ background: rgba(74,144,217,0.2); color: var(--talent-color); }}
        .tooltip-type.trait {{ background: rgba(155,89,182,0.2); color: var(--trait-color); }}
        .tooltip-type.skill {{ background: rgba(39,174,96,0.2); color: var(--skill-color); }}
        .tooltip-type.weapon {{ background: rgba(231,76,60,0.2); color: var(--weapon-color); }}
        .tooltip-type.property {{ background: rgba(243,156,18,0.2); color: var(--property-color); }}
        .tooltip-type.characteristic {{ background: rgba(201,162,39,0.2); color: var(--characteristic-color); }}

        .tooltip-desc {{
            font-size: 0.85rem;
            color: var(--text-secondary);
            line-height: 1.4;
        }}

        /* BACK TO TOP */
        .back-to-top {{
            position: fixed;
            bottom: 2rem;
            right: 2rem;
            width: 40px;
            height: 40px;
            background: var(--accent-red);
            color: white;
            border: none;
            border-radius: 50%;
            cursor: pointer;
            font-size: 1.2rem;
            display: none;
            align-items: center;
            justify-content: center;
            z-index: 999;
            transition: opacity 0.3s;
        }}

        .back-to-top.visible {{
            display: flex;
        }}

        /* WEAPON CATEGORY */
        .weapon-category {{
            margin: 2rem 0;
            padding: 1rem;
            background: rgba(15, 52, 96, 0.3);
            border-radius: 6px;
            border-left: 3px solid var(--weapon-color);
        }}

        .subsection {{
            margin: 1.5rem 0;
        }}

        /* SCROLLBAR */
        ::-webkit-scrollbar {{
            width: 8px;
        }}

        ::-webkit-scrollbar-track {{
            background: var(--bg-primary);
        }}

        ::-webkit-scrollbar-thumb {{
            background: var(--border-gold);
            border-radius: 4px;
        }}

        ::-webkit-scrollbar-thumb:hover {{
            background: var(--accent-gold);
        }}

        /* RESPONSIVE */
        @media (max-width: 768px) {{
            .sidebar {{
                width: 100%;
                height: auto;
                position: relative;
            }}
            .main-content {{
                margin-left: 0;
                padding: 1rem;
            }}
        }}

        /* DECORATIVE */
        .aquila {{
            text-align: center;
            font-size: 2rem;
            color: var(--accent-gold);
            margin: 1rem 0;
            opacity: 0.6;
        }}
    </style>
</head>
<body>
    <div class="sidebar">
        {nav_html}
    </div>
    
    <div class="main-content" id="top">
        <div class="aquila">⚔ ☠ ⚔</div>
        {content_html}
        <div class="aquila">⚔ ☠ ⚔</div>
    </div>
    
    <div class="tooltip" id="tooltip">
        <div class="tooltip-name" id="tooltip-name"></div>
        <div class="tooltip-type" id="tooltip-type"></div>
        <div class="tooltip-desc" id="tooltip-desc"></div>
    </div>
    
    <button class="back-to-top" id="back-to-top" onclick="window.scrollTo({{top:0,behavior:'smooth'}})">↑</button>
    
    <script>
    // Entity data for tooltips
    const entityData = {tooltip_json};
    
    // Type labels
    const typeLabels = {{
        'talent': 'Талант',
        'trait': 'Черта',
        'skill': 'Умение',
        'weapon': 'Оружие',
        'property': 'Свойство',
        'characteristic': 'Характеристика'
    }};
    
    // Tooltip handling
    const tooltip = document.getElementById('tooltip');
    const tooltipName = document.getElementById('tooltip-name');
    const tooltipType = document.getElementById('tooltip-type');
    const tooltipDesc = document.getElementById('tooltip-desc');
    
    document.addEventListener('mouseover', function(e) {{
        const link = e.target.closest('.entity-link');
        if (link) {{
            const entityName = link.dataset.entity;
            const entityType = link.dataset.type;
            const desc = link.dataset.tooltip;
            
            tooltipName.textContent = entityName;
            tooltipType.textContent = typeLabels[entityType] || entityType;
            tooltipType.className = 'tooltip-type ' + entityType;
            tooltipDesc.textContent = desc || 'Нажмите для перехода к описанию';
            
            const rect = link.getBoundingClientRect();
            tooltip.style.left = Math.min(rect.left, window.innerWidth - 370) + 'px';
            tooltip.style.top = (rect.bottom + 8) + 'px';
            
            // Keep tooltip on screen
            if (rect.bottom + 200 > window.innerHeight) {{
                tooltip.style.top = (rect.top - 100) + 'px';
            }}
            
            tooltip.classList.add('visible');
        }}
    }});
    
    document.addEventListener('mouseout', function(e) {{
        const link = e.target.closest('.entity-link');
        if (link) {{
            tooltip.classList.remove('visible');
        }}
    }});
    
    // Back to top button
    const backToTop = document.getElementById('back-to-top');
    window.addEventListener('scroll', function() {{
        if (window.scrollY > 500) {{
            backToTop.classList.add('visible');
        }} else {{
            backToTop.classList.remove('visible');
        }}
    }});
    
    // Navigation search
    const navSearch = document.getElementById('nav-search');
    if (navSearch) {{
        navSearch.addEventListener('input', function() {{
            const query = this.value.toLowerCase();
            document.querySelectorAll('.nav-item, .nav-section-title').forEach(el => {{
                const text = el.textContent.toLowerCase();
                if (query && !text.includes(query)) {{
                    el.style.display = 'none';
                }} else {{
                    el.style.display = '';
                }}
            }});
            // Show children sections when searching
            if (query) {{
                document.querySelectorAll('.nav-children').forEach(el => {{
                    el.style.display = 'block';
                }});
            }}
        }});
    }}
    
    // Smooth scroll for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {{
        anchor.addEventListener('click', function(e) {{
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {{
                target.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
                // Highlight target briefly
                target.style.transition = 'box-shadow 0.3s';
                target.style.boxShadow = '0 0 15px rgba(201, 162, 39, 0.4)';
                setTimeout(() => {{ target.style.boxShadow = ''; }}, 2000);
            }}
        }});
    }});
    
    // Toggle nav sections on click
    document.querySelectorAll('.nav-section-title').forEach(title => {{
        title.addEventListener('click', function(e) {{
            const section = this.parentElement;
            section.classList.toggle('active');
        }});
    }});
    
    console.log('Rogue Trader HamEd Rules loaded. Entities: {entity_count}');
    </script>
</body>
</html>'''

# ============================================================
# MAIN EXECUTION
# ============================================================

def main():
    print("=== Rogue Trader HamEd Rules Converter ===")
    print(f"Reading {BASE_FILE}...")
    base_lines = BASE_FILE.read_text(encoding='utf-8').split('\n')
    print(f"  {len(base_lines)} lines")
    
    print(f"Reading {ARSENAL_FILE}...")
    arsenal_lines = ARSENAL_FILE.read_text(encoding='utf-8').split('\n')
    print(f"  {len(arsenal_lines)} lines")
    
    print("Processing documents...")
    html = process_document_to_html(base_lines, arsenal_lines)
    
    print(f"Writing {OUTPUT_FILE}...")
    OUTPUT_FILE.write_text(html, encoding='utf-8')
    print(f"  {len(html)} characters written")
    print("Done!")

if __name__ == '__main__':
    main()
