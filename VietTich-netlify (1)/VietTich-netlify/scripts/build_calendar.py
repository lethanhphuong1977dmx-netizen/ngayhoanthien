"""Chuyển file lịch .xlsx (3 sheet) -> data/calendar.json. Chạy: python3 scripts/build_calendar.py <xlsx>"""
import openpyxl, re, json, sys
src = sys.argv[1] if len(sys.argv) > 1 else 'Lịch.xlsx'
wb = openpyxl.load_workbook(src)
items, notes, n = [], [], 0
def add(**k):
    global n; n += 1
    items.append({'id': f'c{n}', 'type': 'solar', 'd': None, 'm': None, 'y': None, 'hol': None, 'holNote': '', 'note': '', 'cat': '', **k})
# --- Sheet 3: ngày nghỉ theo luật ---
hol = {}
for r in wb['Ngày nghỉ theo luật'].iter_rows(min_row=2, values_only=True):
    if not r[0] or not r[2]: continue
    key = re.match(r'\d{2}/\d{2}', str(r[0]))
    hol[(r[1], key.group(0) if key else str(r[0]))] = (int(float(r[3])), (r[5] or '').strip(), r[2].strip())
# --- Sheet 1: lịch theo tháng ---
for r in wb['Lịch theo tháng'].iter_rows(min_row=2, values_only=True):
    if r[1] and re.fullmatch(r'\d{2}/\d{2}', str(r[1])) and r[3]:
        d, m = map(int, r[1].split('/'))
        ys = re.findall(r'\((\d{4})\)', r[3])
        h = hol.get(('Dương lịch', r[1]))
        add(type='solar', d=d, m=m, y=int(ys[-1]) if ys else None, name=r[3].strip(), cat=(r[4] or '').strip(), note=(r[5] or '').strip(),
            hol=h[0] if h else None, holNote=h[1] if h else '')
    elif r[0] and str(r[0]).strip().upper().startswith('LƯU Ý'): pass
    elif r[0] and r[0] != 'Tháng' and not str(r[0]).startswith('Tháng'): notes.append(str(r[0]).strip())
# --- ngày âm lịch trong sheet 3 ---
for (lt, key), (days, note, name) in hol.items():
    if lt == 'Âm lịch':
        d, m = (1, 1) if key.startswith('Tết') else map(int, key.split('/'))
        add(type='lunar', d=d, m=m, name=name + ' (âm lịch ' + (f'{d}/{m}' if not key.startswith('Tết') else '1/1') + ')', cat='Ngày lễ, nghỉ chính thức', note=note, hol=days, holNote=note)
# --- Sheet 2: mốc lịch sử bổ sung ---
for r in wb['Mốc lịch sử bổ sung'].iter_rows(min_row=2, values_only=True):
    if not r[2]: continue
    y, when, name, note = int(r[0]), str(r[1]), r[2].strip(), (r[3] or '').strip()
    base = dict(y=y, name=name, cat='Mốc lịch sử bổ sung', note=note)
    if re.fullmatch(r'\d{2}/\d{2}/\d{4}', when): d, m, _ = map(int, when.split('/')); add(type='solar', d=d, m=m, **base)
    elif re.search(r'[Mm]ùng (\d+) tháng Giêng', when): add(type='lunar', d=int(re.search(r'[Mm]ùng (\d+)', when).group(1)), m=1, **base)
    elif re.search(r'[Tt]háng (\d+)', when): add(type='solar', m=int(re.search(r'[Tt]háng (\d+)', when).group(1)), **base)
    else: add(type='solar', **base)
json.dump({'notes': notes, 'items': items}, open('data/calendar.json', 'w'), ensure_ascii=False, indent=1)
print(len(items), 'mục;', sum(1 for i in items if i['type'] == 'lunar'), 'âm lịch;', sum(1 for i in items if i['hol']), 'ngày nghỉ;', len(notes), 'ghi chú')
