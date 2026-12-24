# -*- coding: utf-8 -*-
"""Ghép giao diện vào tệp HTML chính.   python3 build.py [OUT.html]
Mỗi khối nằm giữa hai dấu @@ui27-…; chạy lại thì khối cũ được thay, phần còn lại của tệp giữ nguyên."""
import re, sys, os, json, base64, hashlib, glob
H = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(H, '..', 'TEdu-quan-ly-hoc-sinh.html'); OUT = sys.argv[1] if len(sys.argv) > 1 else SRC
rd = lambda f: open(os.path.join(H, f), encoding='utf-8').read()
uri = lambda f: 'data:image/webp;base64,'+base64.b64encode(open(os.path.join(H, 'ui', f), 'rb').read()).decode()
s = open(SRC, encoding='utf-8').read()

def put(name, body, before='', after=''):
    """gỡ khối cũ rồi đặt khối mới ngay trước (before) hoặc ngay sau (after) một mốc có đúng một lần trong tệp"""
    global s
    a, b = ('/* @@ui27-%s */\n', '/* @@ui27-%s-end */\n') if name == 'js' else ('<!-- @@ui27-%s -->\n', '<!-- @@ui27-%s-end -->\n')
    a, b = a % name, b % name; s = re.sub(re.escape(a)+'.*?'+re.escape(b), '', s, flags=re.S); m = before or after
    assert s.count(m) == 1, (name, m, s.count(m)); k = s.index(m)+(0 if before else len(m)); s = s[:k]+a+body+b+s[k:]

# số hiệu của bộ đồ vật, gắn vào địa chỉ tải để trình duyệt không dùng nhầm bản cũ
ver = hashlib.md5(b''.join(open(f, 'rb').read() for f in sorted(glob.glob(os.path.join(H, '..', 'assets27', '*'))))).hexdigest()[:8]
slip = re.sub(r'/\*.*?\*/', '', rd('slip27.css').replace('@@piggy', uri('piggy.webp')), flags=re.S).replace('\n', '')
put('head', '<style>\n'+re.sub('@@(board|(?:frame|logo)-\\w+)', lambda m: uri(m.group(1)+'.webp'), rd('ui27.css'))+'</style>\n'+rd('dau27.html'), before='</head>\n<body>')
put('cho', rd('cho27.html'), after='</head>\n<body>\n')
put('land', rd('landing27.html'), before='<!-- ============ APP ============ -->')
put('js', rd('room27.js').replace('@@ver', ver)+rd('i18n27.js')+'const SLIP27='+json.dumps(slip, ensure_ascii=False)+';\n'+rd('landing27.js')+rd('ui27.js'), before='(function init(){\n  if(handleParentLink())return;')
open(OUT, 'w', encoding='utf-8').write(s); print('OK', len(s.encode())//1024, 'KB ->', os.path.relpath(OUT))
