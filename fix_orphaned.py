# -*- coding: utf-8 -*-
"""
Fix remaining orphaned </a> tags from partial fix.
Pattern: >Term</a> (Specialization)</a> → >Term (Specialization)</a>
The first </a> is orphaned (its opening was stripped).
"""
import re

file_path = r"d:\Work\15\index.html"

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Count links before
before_count = content.count('</a>')
print(f"Total </a> tags before: {before_count}")

# Fix pattern: inside an <a>...</a> block, there's an extra </a>
# e.g. <a ...>Common Lore</a> (Imperium)</a>
# The inner </a> is orphaned - remove it
# Strategy: find <a ...>text</a> text</a> and merge to <a ...>text text</a>

# Pattern matches: >word(s)</a> more_text)</a> where the middle </a> is orphaned
fixes = 0
prev = content
while True:
    # Match: <a ...>text</a>text_without_angle_brackets</a>
    # This pattern catches orphaned </a> inside a link
    content = re.sub(
        r'(<a [^>]*>)([^<]*)</a>([^<]*</a>)',
        r'\1\2\3',
        content,
        count=0
    )
    if content == prev:
        break
    diff = prev.count('</a>') - content.count('</a>')
    fixes += diff
    prev = content

after_count = content.count('</a>')
print(f"Removed {fixes} orphaned </a> tags")
print(f"Total </a> tags after: {after_count}")

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("Done!")
