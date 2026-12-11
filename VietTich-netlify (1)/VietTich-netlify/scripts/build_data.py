"""Chuyển File_kèm_theo.xlsx -> data/figures.json + public/img/*. Chạy: python3 scripts/build_data.py <xlsx>"""
import openpyxl, re, json, sys, os, unicodedata
src = sys.argv[1] if len(sys.argv) > 1 else 'File_kèm_theo.xlsx'
ws = openpyxl.load_workbook(src).active
imgs = {}
for im in ws._images:
    a = im.anchor._from
    imgs[a.row + 1] = im
def slug(s):
    s = unicodedata.normalize('NFD', s.replace('đ', 'd').replace('Đ', 'D'))
    return re.sub(r'[^a-z0-9]+', '-', ''.join(c for c in s if unicodedata.category(c) != 'Mn').lower()).strip('-')
SEC = ['Tiểu sử và cuộc đời', 'Sự kiện và dấu ấn lịch sử', 'Di sản và giá trị lịch sử', 'Mối liên hệ với địa phương']
PROV = ['Hà Nội','Thăng Long','Nghệ An','Hà Tĩnh','Thanh Hóa','Quảng Nam','Quảng Ngãi','Bến Tre','Huế','Thừa Thiên','Hải Dương','Hưng Yên','Bắc Ninh','Nam Định','Ninh Bình','Hà Nam','Thái Bình','Bình Định','Quảng Bình','Long An','Vĩnh Long','Sóc Trăng','An Giang','Đồng Nai','Biên Hòa','Cà Mau','Bạc Liêu','Bình Dương','Hải Phòng','Phú Thọ','Vĩnh Yên','Sơn Tây','Hà Đông','Tây Ninh','Chợ Lớn','Sài Gòn','Gia Định','Thủ Đức','Bà Rịa','Hà Tây','Bắc Giang','Hưng Yên','Mỹ Tho','Hà Đông']
FOREIGN = ['Thomas Edison','Marie Curie','Isaac Newton','William Shakespeare','Galileo Galilei','Alexandre de Rhodes']
ROMAN = {'I':1,'V':5,'X':10}
def rom(s):
    v = 0
    for i, c in enumerate(s):
        x = ROMAN[c]; v += -x if i + 1 < len(s) and ROMAN[s[i+1]] > x else x
    return v
def field(txt, keys):
    for k in keys:
        m = re.search(r'(?:^|[-\.\s])' + k + r'\s*:\s*(.+?)(?=\s+-\s+[A-ZĐ][^:]{1,30}:|\s*\.\s+(?:Tên|Sinh|Mất|Hy sinh|Thời|Vai|Ngày|Niên|Bí)[^:]{0,25}:|$)', txt, re.S)
        if m: return m.group(1).strip(' .-')
    return ''
out = []
for r in range(1, ws.max_row + 1):
    street, basic, detail = ws.cell(r, 2).value, ws.cell(r, 3).value, ws.cell(r, 4).value
    if not street or not basic or not detail or street == 'Tên đường': continue
    street = street.strip(); basic = ' '.join(str(basic).split()); detail = ' '.join(str(detail).split())
    parts = {}
    idx = [(detail.find(s + ':'), s) for s in SEC]
    idx = [x for x in idx if x[0] >= 0]
    for i, (p, s) in enumerate(idx):
        e = idx[i+1][0] if i + 1 < len(idx) else len(detail)
        parts[s] = detail[p + len(s) + 1:e].strip()
    sinh = field(basic, ['Sinh', 'Ngày sinh', 'Năm sinh', 'Ngày tháng năm sinh'])
    mat = field(basic, ['Mất', 'Hy sinh', 'Năm mất'])
    era = field(basic, ['Thời kỳ'])
    role = field(basic, ['Vai trò'])
    name = field(basic, ['Tên chính thức', 'Tên thường dùng', 'Tên được đối chiếu', 'Tên trên bảng tên đường', 'Tên gọi', 'Tên thường gọi', 'Tên thường gặp trong tư liệu']) or street
    name = re.split(r'\.\s*Tên|;|\.$', name)[0].strip()
    if re.fullmatch(r'\d{4}\s*[-–]\s*\d{4}', sinh): sinh, mat = [x.strip() for x in re.split(r'[-–]', sinh)]
    other = field(basic, ['Tên gọi khác', 'Tên khai sinh', 'Bí danh', 'Tên hiệu'])
    first = parts.get(SEC[0], '')[:260]
    home = next((p for p in PROV if p in first), '')
    ys = [int(y) for y in re.findall(r'\b(1[0-9]{3}|[2-9]{1}[0-9]{2})\b', sinh)]
    cs = [rom(x) for x in re.findall(r'\b(XXI|XX|XIX|XVIII|XVII|XVI|XV|XIV|XIII|XII|XI|X|IX|VIII|VII|VI|IV|V|III|II|I)\b', era)]
    cent = min(cs) if cs else ((ys[0] // 100 + 1) if ys else 0)
    if re.search(r'Hùng Vương|Hai Bà Trưng|thế kỷ I\b', era + basic): cent = 1
    period = ('Cổ – trung đại (đến thế kỷ XV)' if cent <= 15 else 'Thế kỷ XVI – XVIII' if cent <= 18 else 'Thế kỷ XIX' if cent == 19 else 'Thế kỷ XX – XXI') if cent else 'Chưa xác định'
    rl = (role + ' ' + basic).lower()
    group = ('Quân sự – kháng chiến' if re.search(r'tướng|chiến sĩ|quân|lực lượng vũ trang|khởi nghĩa|cần vương|kháng', rl) else
             'Khoa học – y học – kỹ thuật' if re.search(r'khoa học|nhà toán|y học|bác sĩ|nhà phát minh|nông học|vật lý|thiên văn|danh y|ngoại khoa', rl) else
             'Văn học – nghệ thuật' if re.search(r'nhà thơ|nhà văn|họa sĩ|nhạc sĩ|nghệ sĩ|soạn kịch|sân khấu|nhà báo|văn hóa', rl) else
             'Giáo dục – tư tưởng' if re.search(r'nhà giáo|giáo dục|nho|trạng nguyên|tư tưởng|tu sĩ|linh mục|giáo sĩ', rl) else
             'Chính trị – ngoại giao' )
    n = len(out) + 1
    pid = slug(name) or f'f{n}'
    rec = dict(id=pid, street=street, name=name, other=other, born=sinh, died=mat, era=era, role=role, period=period, group=group,
               home=home, foreign=name in FOREIGN or street in FOREIGN, verified=bool(ws.cell(r, 6).value is True or str(ws.cell(r, 6).value).upper() == 'TRUE'),
               bio=parts.get(SEC[0], ''), events=parts.get(SEC[1], ''), legacy=parts.get(SEC[2], ''), local=parts.get(SEC[3], ''),
               local_direct=bool(re.search(r'^Đây là nhân vật có mối liên hệ|quê quán tại Hiệp Bình|khu vực Thủ Đức cũ', parts.get(SEC[3], ''))),
               source='File dữ liệu dự án Việt Tích (nhóm biên soạn cung cấp); cần bổ sung trích dẫn chi tiết', image='')
    if r in imgs:
        d = imgs[r]._data()
        ext = (imgs[r].format or 'png').lower().replace('jpeg', 'jpg')
        fn = f'{pid}.{ext}'; open(f'public/img/{fn}', 'wb').write(d); rec['image'] = 'img/' + fn
    out.append(rec)
ids = {}
for o in out:
    ids[o['id']] = ids.get(o['id'], 0) + 1
    if ids[o['id']] > 1: o['id'] += f"-{ids[o['id']]}"
json.dump(out, open('data/figures.json', 'w'), ensure_ascii=False, indent=1)
print(len(out), 'hồ sơ;', sum(1 for o in out if o['image']), 'có ảnh;', sum(1 for o in out if not o['verified']), 'chưa xác minh')
