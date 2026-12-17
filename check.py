import re
with open(r'd:\Work\15\index.html', 'r', encoding='utf-8') as f:
    c = f.read()
opens = c.count('<a ')
closes = c.count('</a>')
nested = re.findall(r'<a [^>]*>[^<]*<a ', c)
print(f'Balance: {opens} opens, {closes} closes, balanced={opens==closes}')
print(f'Nested: {len(nested)}')
for s in ['languages', 'language-learning', 'free-time']:
    print(f'  #{s}: {"present" if f"id=\"{s}\"" in c else "MISSING"}')
