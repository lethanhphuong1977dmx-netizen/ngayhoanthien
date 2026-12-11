"""Sinh ngân hàng câu hỏi data/questions.json từ data/figures.json (chỉ hồ sơ đã xác minh). Chạy: python3 scripts/build_questions.py"""
import json, random, re
random.seed(2026)
F = [f for f in json.load(open('data/figures.json', encoding='utf8')) if f['verified']]
PER = ['Cổ – trung đại (đến thế kỷ XV)', 'Thế kỷ XVI – XVIII', 'Thế kỷ XIX', 'Thế kỷ XX – XXI']
sent = lambda t: re.split(r'(?<=\.)\s+', (t or '').strip())[0]
def rl(f):
    r = re.split(r'[,;]| và ', f['role'])[0].strip()
    return (r[:1].upper() + r[1:])[:70]
year = lambda f: (re.search(r'\b(1\d{3})\b', f['born']) or [None, None])[1]
ex = lambda f: f"{f['name']} (đường {f['street']}): {f['role']}. {f['born']}{' – ' + f['died'] if f['died'] else ''}"
hint = lambda f: f"Nhân vật thuộc nhóm “{f['group']}”."
def opts(correct, pool, n=3):
    w = list(dict.fromkeys(x for x in pool if x and x != correct)); random.shuffle(w); o = [correct] + w[:n]; random.shuffle(o)
    return o if len(o) >= 3 else None
def mk(level, text, correct, o, f, image=''):
    return {'level': level, 'text': text, 'image': image, 'options': o, 'answer': o.index(correct), 'hint': hint(f), 'explain': ex(f), 'enabled': True}
Q = []
def gen(level, cap, fn):
    n = 0
    for f in random.sample(F, len(F)):
        if n >= cap: break
        q = fn(f)
        if q: Q.append(q); n += 1
same = lambda f: [x for x in F if x['group'] == f['group'] and x is not f]
other = lambda f: [x for x in F if x['group'] != f['group']]
# Cấp 1: đoán nhân vật qua ảnh + vai trò
gen(1, 15, lambda f: f['image'] and (lambda o: o and mk(1, 'Nhân vật trong ảnh là ai?', f['name'], o, f, f['image']))(opts(f['name'], [x['name'] for x in other(f) + same(f)])))
gen(1, 10, lambda f: (lambda o: o and mk(1, f"Đường {f['street']} mang tên nhân vật có vai trò nào?", rl(f), o, f))(opts(rl(f), [rl(x) for x in other(f)])))
# Cấp 2: năm sinh
pure = [re.fullmatch(r'1\d{3}', x['born']) and x['born'] for x in F]
gen(2, 25, lambda f: year(f) and not re.search(r'hoặc|theo|ghi', f['born']) and (lambda o: o and mk(2, f"{f['name']} sinh năm nào?", year(f), o, f))(opts(year(f), pure)))
# Cấp 3: giai đoạn
gen(3, 25, lambda f: f['period'] in PER and mk(3, f"{f['name']} (đường {f['street']}) thuộc giai đoạn lịch sử nào?", f['period'], PER[:], f))
# Cấp 4: năm sinh + vai trò -> tên
gen(4, 20, lambda f: year(f) and not any(x is not f and year(x) == year(f) for x in F) and (lambda o: o and mk(4, f"Nhân vật nào sinh năm {year(f)}, với vai trò: {f['role'][:90].lower()}?", f['name'], o, f))(opts(f['name'], [x['name'] for x in (same(f) if len(same(f)) > 2 else F)])))
# Cấp 5: sự kiện -> tên ; Cấp 6: di sản -> tên
def desc(level, field, lead):
    def fn(f):
        s = sent(f[field])
        if len(s) < 30 or f['name'] in s: return None
        o = opts(f['name'], [x['name'] for x in (same(f) if len(same(f)) > 2 else F)])
        return o and mk(level, f"{lead} “{s[:230]}”", f['name'], o, f)
    return fn
gen(5, 25, desc(5, 'events', 'Sự kiện sau gắn với nhân vật nào?'))
gen(6, 25, desc(6, 'legacy', 'Di sản sau thuộc về ai?'))
for i, q in enumerate(Q, 1): q['id'] = f'q{i}'
json.dump(Q, open('data/questions.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
from collections import Counter
print(len(Q), 'câu;', dict(sorted(Counter(q['level'] for q in Q).items())))
assert all(len(set(q['options'])) == len(q['options']) and 0 <= q['answer'] < len(q['options']) for q in Q)
