# -*- coding: utf-8 -*-
"""
Final cleanup: fix all remaining nested/orphaned <a> tags.
Uses a proper parser approach.
"""
import re

FILE = r"d:\Work\15\index.html"

with open(FILE, 'r', encoding='utf-8') as f:
    content = f.read()

print(f"Before: {content.count('<a ')} opens, {content.count('</a>')} closes")

# Approach: walk through the HTML char by char, tracking <a> depth.
# When we find a nested <a> inside an already-open <a>, strip it.
result = []
i = 0
in_a = 0  # depth
fixes_open = 0
fixes_close = 0

while i < len(content):
    # Check for opening <a tag
    if content[i:i+3] in ('<a ', '<a\t', '<a\n') or content[i:i+3] == '<a>':
        if in_a > 0:
            # NESTED! Skip this opening tag entirely
            tag_end = content.find('>', i)
            if tag_end != -1:
                i = tag_end + 1
                fixes_open += 1
                in_a += 1
                continue
        in_a += 1
        # Keep the tag
        tag_end = content.find('>', i)
        if tag_end != -1:
            result.append(content[i:tag_end+1])
            i = tag_end + 1
        else:
            result.append(content[i])
            i += 1
    elif content[i:i+4] == '</a>':
        if in_a > 1:
            # Nested closing — strip it
            i += 4
            in_a -= 1
            fixes_close += 1
        elif in_a == 1:
            result.append('</a>')
            i += 4
            in_a = 0
        else:
            # Orphaned </a> — strip it
            i += 4
            fixes_close += 1
    else:
        result.append(content[i])
        i += 1

content = ''.join(result)

print(f"Stripped {fixes_open} nested opens, {fixes_close} nested/orphaned closes")
print(f"After: {content.count('<a ')} opens, {content.count('</a>')} closes")

# Verify balance
opens = content.count('<a ')
closes = content.count('</a>')
assert opens == closes, f"IMBALANCED: {opens} opens, {closes} closes"

# Check for remaining nested
nested = re.findall(r'<a [^>]*>[^<]*<a ', content)
print(f"Remaining nested: {len(nested)}")

with open(FILE, 'w', encoding='utf-8') as f:
    f.write(content)

print("Done!")
