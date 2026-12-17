import json

with open(r'd:\Work\15\reports_2026-06-24.json', 'r', encoding='utf-8') as f:
    reports = json.load(f)

print(f'Total reports: {len(reports)}')

delete_reports = [r for r in reports if 'не нужна' in r['comment']]
incorrect_reports = [r for r in reports if 'некорректный' in r['comment']]
other_reports = [r for r in reports if 'не нужна' not in r['comment'] and 'некорректный' not in r['comment']]

print(f'Delete (d): {len(delete_reports)}')
print(f'Incorrect (i): {len(incorrect_reports)}')
print(f'Other: {len(other_reports)}')

if other_reports:
    for r in other_reports:
        print(f'  OTHER: [{r["selectedText"]}] {r["comment"][:80]}')

# Show unique terms for delete
print('\n--- DELETE terms (unique) ---')
del_terms = set()
for r in delete_reports:
    del_terms.add((r['selectedText'].strip('.,;'), r['section']['id']))
for t, s in sorted(del_terms):
    print(f'  "{t}" in section: {s or "(no section)"}')

# Show unique terms for incorrect
print('\n--- INCORRECT terms (unique) ---')
inc_terms = set()
for r in incorrect_reports:
    inc_terms.add((r['selectedText'].strip('.,;'), r['section']['id']))
for t, s in sorted(inc_terms):
    print(f'  "{t}" in section: {s or "(no section)"}')
