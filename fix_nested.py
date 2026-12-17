# -*- coding: utf-8 -*-
"""
Fix nested <a> tags created by over-aggressive global replacements.
Removes inner <a> tags that appear inside outer <a> tags.
Also removes <a> tags that appear inside HTML attributes.
"""
import re

file_path = r"d:\Work\15\index.html"

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

print("=== Fixing nested <a> tags ===")

# Fix 1: Remove <a> tags nested inside other <a> tags
# Pattern: <a ...>...<a ...>text</a>...</a>
# Strategy: Find all <a...>...</a> blocks and strip inner <a> tags from their content

def fix_nested_links(html):
    """Remove nested <a> tags - keep outer, strip inner."""
    # Find all <a ...>...</a> blocks (non-greedy, handling nested)
    # We'll use a state machine approach
    result = []
    i = 0
    fixes = 0
    
    while i < len(html):
        # Look for opening <a 
        if html[i:i+3] == '<a ' or html[i:i+3] == '<a\t' or html[i:i+3] == '<a\n':
            # Find the end of this opening tag
            tag_end = html.find('>', i)
            if tag_end == -1:
                result.append(html[i])
                i += 1
                continue
            
            # Now find the matching </a>
            # But we need to handle nested <a> tags
            opening_tag = html[i:tag_end+1]
            result.append(opening_tag)
            i = tag_end + 1
            
            # Now collect content until </a>, stripping any inner <a>...</a>
            depth = 1
            inner_start = i
            inner_content = []
            
            while i < len(html) and depth > 0:
                if html[i:i+4] == '</a>':
                    depth -= 1
                    if depth == 0:
                        # This is our closing tag
                        result.append(''.join(inner_content))
                        result.append('</a>')
                        i += 4
                    else:
                        # Nested closing - strip it (don't append)
                        i += 4
                        fixes += 1
                elif html[i:i+3] == '<a ' or html[i:i+3] == '<a\t':
                    # Nested opening <a> - strip the tag but keep content
                    nested_tag_end = html.find('>', i)
                    if nested_tag_end == -1:
                        inner_content.append(html[i])
                        i += 1
                    else:
                        # Skip the opening tag entirely
                        depth += 1
                        i = nested_tag_end + 1
                        fixes += 1
                else:
                    inner_content.append(html[i])
                    i += 1
        else:
            result.append(html[i])
            i += 1
    
    return ''.join(result), fixes

content, fixes = fix_nested_links(content)
print(f"  Fixed {fixes} nested link tag parts")

# Fix 2: Remove entity-links from inside data-tooltip attributes
# Pattern: data-tooltip="...<a ...>text</a>..."
pattern = r'(data-tooltip="[^"]*)<a[^>]*>([^<]*)</a>([^"]*")'
prev_content = content
while True:
    content = re.sub(pattern, r'\1\2\3', content)
    if content == prev_content:
        break
    prev_content = content

# Fix 3: Remove entity-links from inside <strong>...</strong> when the strong IS the label
# e.g. <strong>Veiled <a...>Knowledge</a>:</strong> should be <strong>Veiled Knowledge:</strong>
# Pattern: <strong> content with links inside :</strong>
pattern = r'(<strong>[^<]*)<a[^>]*>([^<]*)</a>([^<]*</strong>)'
prev_content = content
rounds = 0
while True:
    content = re.sub(pattern, r'\1\2\3', content)
    if content == prev_content:
        break
    prev_content = content
    rounds += 1
print(f"  Fixed links inside <strong> labels: {rounds} rounds")

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("Done! Nested links fixed.")
