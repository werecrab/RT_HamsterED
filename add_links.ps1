# Script to add entity-link hyperlinks to game terms in Step 3 backgrounds
# Uses line-by-line processing for reliability

$file = "d:\Work\15\index.html"
$lines = [System.IO.File]::ReadAllLines($file, [System.Text.Encoding]::UTF8)

$skillTip = "Раздел Умений ещё не добавлен"
$langTip = "Раздел Языков ещё не добавлен"
$talentTip = "Раздел Талантов ещё не добавлен"
$equipTip = "Раздел Снаряжения ещё не добавлен"
$charTip = "Раздел Характеристик ещё не добавлен"

function Make-Link($text, $tooltip) {
    return "<a href=`"#`" class=`"entity-link`" data-tooltip=`"$tooltip`">$text</a>"
}

# Replaces all occurrences of $term in $text with entity-link version
# Only replaces if not already inside an <a> tag
function Replace-Term($text, $term, $tooltip) {
    $escaped = [regex]::Escape($term)
    # Match term not preceded by "> (which would mean inside a tag)
    # and not followed by </a>
    $pattern = "(?<!>)($escaped)(?!</a>)"
    $replacement = '<a href="#" class="entity-link" data-tooltip="' + $tooltip + '">$1</a>'
    return [regex]::Replace($text, $pattern, $replacement)
}

# Skills list (longest first to avoid partial matches)
$skills = @(
    'Common Lore (Imperial Creed)', 'Common Lore (Imperial Military)',
    'Common Lore (Techno-Arcana)', 'Common Lore (Underworld)',
    'Common Lore (Imperium)', 'Common Lore (Void)',
    'Scholastic Lore (History and Legend)', 'Scholastic Lore (Tactica Imperialis)',
    'Scholastic Lore (Politicum)', 'Scholastic Lore (на выбор)',
    'Forbidden Lore (Techno-Arcana)', 'Forbidden Lore (The Warp)',
    'Forbidden Lore (любой)',
    'Navigate (Surface)', 'Navigate (Stellar)',
    'Pilot (Aeronautica)', 'Pilot (Voidship)',
    'Performer (Dancer)', 'Trade (любой)',
    'Sleight of Hand', 'Tech-Use',
    'Athletics', 'Charm', 'Intimidate', 'Medicae', 'Commerce',
    'Linguistics', 'Logic', 'Scrutiny', 'Interrogation', 'Awareness',
    'Deceive', 'Psyniscience', 'Command', 'Acrobatics', 'Stealth',
    'Carouse', 'Security', 'Survival', 'Drive'
)

# Languages
$languages = @(
    'Воровской Жаргон', 'Корабельный Жаргон', 'Темное Наречие',
    'Техно-Лингва', 'Высокий Готик', 'Низкий Готик'
)

# Talents (longest first)
$talents = @(
    'Mechadendrite Use (Utility)', 'Minion (Машина; Низший)',
    'Minion (Человек; Низший)', 'Minion (Зверь; Низший)',
    'Resistance (Психические Силы)', 'Resistance (Страх)',
    'Weapon Training (Primitive)', 'Weapon Training (Flame)',
    'Weapon Training (Chain)', 'Weapon Training (Shock)',
    'Weapon Training (Las)', 'Weapon Training (SP)',
    'Armor Training (Medium)', 'Armor Training (Light)',
    'Patrician Contempt (3)', 'Enemy (Адептус Механикус)',
    'By Writ and Foresight', 'Air of Authority',
    'Workaholic', 'Jaded', 'Decadence'
)

# Equipment (longest first to avoid partial matches)
$equipment = @(
    'Монозадачный Сервочереп', 'Оптический Мехадендрит',
    'Легкая Панцирная Кираса', 'Укрепленный Комбинезон',
    'Фильтрационные Затычки', 'Паутинная Граната',
    'Штурмовой Дробовик', 'Флотский Пистолет',
    'Нейральный Кнут', 'Импланты Механикус',
    'Огнемет «Мезоа»', 'Боевой Комбинезон',
    'Комби-Инструмент', 'Набедренные Ножны',
    'Кольцо с Печаткой', 'Рабский Ошейник',
    'Фамильный Герб', 'Легкий Флак Шлем',
    'Кожаный Доспех', 'Наручный Хроно',
    'Шоковая Палица', 'Метательных Ножей',
    'Боевая Маска', 'Боевой Молот', 'Имперская Роба',
    'Флак Униформа', 'Флак Доспех', 'Стаб Револьвер',
    'Стаб Пистолет', 'Авто Пистолет', 'Короткий Меч',
    'Цепной Меч', 'Гарпунный Трос', 'Флак Плащ',
    'Флак Шлем', 'Маг-Сапоги', 'Громкоговоритель',
    'Ручная Пушка', 'Пси Фокус', 'Бионическая Рука',
    'Бионическая Нога', 'Магнокуляры', 'Вокс Бусина',
    'Инфопланшет', 'Светосфера', 'Лазпистолет',
    'Боевой Нож', 'Бандольер', 'Пачка Лхо',
    'Пилотопор', 'Ребризер', 'Наручники',
    'Авто Перо', 'Мед-Кит', 'Инъектор',
    'Пиломеч', 'Автоган', 'Лазган', 'Ауспекс',
    'Ремень', 'Рюкзак', 'Фонарь', 'Рекаф',
    'Электу', 'Посох', 'Кинжал', 'Обскуры',
    'Кнут', 'Меч', 'Бола', 'Хроно',
    'Детокса', 'Тиска', 'Стимма', 'Стимм'
)

# Characteristics (longest first)
$characteristics = @(
    'Ballistic Skill Bonus', 'Weapon Skill Bonus', 'Willpower Bonus',
    'Perception Bonus', 'Ballistic Skill', 'Weapon Skill',
    'Intelligence', 'Perception', 'Willpower', 'Fellowship',
    'Toughness', 'Strength', 'Agility'
)

# Skill line markers (both full and short format from Адептус Механикус)
$skillMarkers = @('Стартовые Умения:</strong>', 'Умения:</strong>')
$langMarkers = @('Стартовые Языки:</strong>', 'Языки:</strong>')
$talentMarkers = @('Стартовые Таланты:</strong>', 'Таланты:</strong>')
$equipMarkers = @('Стартовое Снаряжение:</strong>', 'Снаряжение:</strong>')
$bonusMarkers = @('Бонус Предыстории', 'Бонус —')

# Find section boundaries
$inSection = $false
$startLine = -1
$endLine = -1

for ($i = 0; $i -lt $lines.Count; $i++) {
    if ($lines[$i] -match '<h2 id="step3-background">') {
        $startLine = $i
        $inSection = $true
    }
    if ($inSection -and $lines[$i] -match '<!-- ====== ШАГ 4 ====== -->') {
        $endLine = $i
        break
    }
}

if ($startLine -eq -1 -or $endLine -eq -1) {
    Write-Error "Could not find section boundaries (start=$startLine, end=$endLine)"
    exit 1
}

Write-Host "Processing lines $startLine to $endLine..."

$skillCount = 0
$langCount = 0
$talentCount = 0
$equipCount = 0
$charCount = 0

for ($i = $startLine; $i -lt $endLine; $i++) {
    $line = $lines[$i]
    
    # Check if this is a skill line
    $isSkill = $false
    foreach ($m in $skillMarkers) { if ($line.Contains($m)) { $isSkill = $true; break } }
    
    if ($isSkill) {
        foreach ($skill in $skills) {
            $before = $line
            $line = Replace-Term $line $skill $skillTip
            if ($line -ne $before) { $skillCount++ }
        }
        # Also handle "+10" / "+20" suffixed skills - wrap the whole thing
        # e.g. "Common Lore (Imperium) +10" - the link already wraps "Common Lore (Imperium)"
        # so +10 stays outside, which is fine
        $lines[$i] = $line
        continue
    }
    
    # Check if this is a language line
    $isLang = $false
    foreach ($m in $langMarkers) { if ($line.Contains($m)) { $isLang = $true; break } }
    
    if ($isLang) {
        foreach ($lang in $languages) {
            $before = $line
            $line = Replace-Term $line $lang $langTip
            if ($line -ne $before) { $langCount++ }
        }
        $lines[$i] = $line
        continue
    }
    
    # Check if this is a talent line
    $isTalent = $false
    foreach ($m in $talentMarkers) { if ($line.Contains($m)) { $isTalent = $true; break } }
    
    if ($isTalent) {
        foreach ($talent in $talents) {
            $before = $line
            $line = Replace-Term $line $talent $talentTip
            if ($line -ne $before) { $talentCount++ }
        }
        $lines[$i] = $line
        continue
    }
    
    # Check if this is an equipment line
    $isEquip = $false
    foreach ($m in $equipMarkers) { if ($line.Contains($m)) { $isEquip = $true; break } }
    
    if ($isEquip) {
        foreach ($equip in $equipment) {
            $before = $line
            $line = Replace-Term $line $equip $equipTip
            if ($line -ne $before) { $equipCount++ }
        }
        $lines[$i] = $line
        continue
    }
    
    # Check if this is a bonus line (for characteristics)
    $isBonus = $false
    foreach ($m in $bonusMarkers) { if ($line.Contains($m)) { $isBonus = $true; break } }
    
    if ($isBonus) {
        foreach ($char in $characteristics) {
            $before = $line
            $line = Replace-Term $line $char $charTip
            if ($line -ne $before) { $charCount++ }
        }
        $lines[$i] = $line
        continue
    }
}

Write-Host "Replacements made:"
Write-Host "  Skills: $skillCount"
Write-Host "  Languages: $langCount"
Write-Host "  Talents: $talentCount"
Write-Host "  Equipment: $equipCount"
Write-Host "  Characteristics: $charCount"
Write-Host "  Total: $($skillCount + $langCount + $talentCount + $equipCount + $charCount)"

[System.IO.File]::WriteAllLines($file, $lines, [System.Text.Encoding]::UTF8)
Write-Host "Done! File saved."
