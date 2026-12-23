# -*- coding: utf-8 -*-
"""Ghép giao diện 2027 vào tệp HTML chính.   python3 build.py [OUT.html]
Mỗi lần chạy sẽ thay phần cũ giữa các dấu @@ui27, phần còn lại của tệp giữ nguyên."""
import re, sys, os, json, base64, hashlib, glob
H = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(H, '..', 'TEdu-quan-ly-hoc-sinh.html'); OUT = sys.argv[1] if len(sys.argv) > 1 else SRC
rd = lambda f: open(os.path.join(H, f), encoding='utf-8').read()
s = open(SRC, encoding='utf-8').read()
uri = lambda f: 'data:image/webp;base64,'+base64.b64encode(open(os.path.join(H, 'ui', f), 'rb').read()).decode()
ver = hashlib.md5(b''.join(open(f, 'rb').read() for f in sorted(glob.glob(os.path.join(H, '..', 'assets27', '*'))))).hexdigest()[:8]
slip = rd('slip27.css').replace('@@piggy', uri('piggy.webp'))
# 1. gỡ bản ghép trước (nếu có)
for a, b in (('<!-- @@ui27-head -->', '<!-- @@ui27-head-end -->\n'), ('/* @@ui27-js */', '/* @@ui27-js-end */\n'), ('<!-- @@ui27-land -->', '<!-- @@ui27-land-end -->\n')):
    s = re.sub(re.escape(a)+'.*?'+re.escape(b), '', s, flags=re.S)
s = s.replace('<style id="css26">', '<style>', 1).replace('</style><!-- @@css26-end --><style>\n', '', 1).replace('</style><!-- @@css26b --><style id="css26b">\n', '', 1).replace('</style><!-- @@css26b-end --><style>\n', '', 1)
# 2. tách CSS nền cũ (từ đầu tới trước theme lễ) để tắt được riêng
i = s.index('<style>'); cut = s.index('body.th-tet{--btnpri', i); assert s[cut-1] == '\n'
s = s[:i]+'<style id="css26">'+s[i+7:cut]+'</style><!-- @@css26-end --><style>\n'+s[cut:]
# phần CSS của trợ lý AI cũ nằm lẫn giữa các theme: tách ra để tắt cùng css26
a = s.index('\n.ai-card{', i)+1; b = s.index('@media(max-width:720px)', a); d = 0
for q in range(b, len(s)):
    d += (s[q] == '{')-(s[q] == '}')
    if s[q] == '}' and d == 0: break
s = s[:a]+'</style><!-- @@css26b --><style id="css26b">\n'+s[a:q+1]+'</style><!-- @@css26b-end --><style>\n'+s[q+1:]
boot = """<!-- @@ui27-head -->
<script>(function(){var m=/[?&]ui=(2026|2027)\\b/.exec(location.search),p='';try{p=localStorage.getItem('tedu_ui')||'';}catch(e){}
var on=m?m[1]==='2027':(p!=='2026');window.__UI27=on;if(on)document.documentElement.classList.add('ui27');
if(on){var l=document.createElement('link');l.id='ft27';l.rel='stylesheet';l.href='https://fonts.googleapis.com/css2?family=Google+Sans+Flex:opsz,wght,ROND@6..144,400..760,0..100&family=Playpen+Sans:wght@500..700&display=swap';document.head.appendChild(l);document.title='TEdu – Sổ tay cho người dạy thêm';var k=document.querySelector('link[rel=icon]');if(k)k.href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='17' fill='%23FFC531'/%3E%3Cpath d='M16.5 16h31v9.4H36.8V49h-9.6V25.4H16.5z' fill='%231A4A3A'/%3E%3C/svg%3E";}})();</script>
<style id="css27" media="not all">
"""+rd('ui27.css').replace('@@board', uri('board.webp'))+"""</style>
<script>if(window.__UI27){document.getElementById('css27').media='all';document.getElementById('css26').media=document.getElementById('css26b').media='not all';}</script>
<!-- @@ui27-head-end -->
"""
k = s.index('</head>'); s = s[:k]+boot+s[k:]
# 3. phần chạy: đặt ngay trước khối khởi động, sau khi mọi hàm cũ đã khai báo
k = s.index('(function init(){\n  if(handleParentLink())return;'); s = s[:k]+'/* @@ui27-js */\n'+rd('room27.js').replace('@@ver', ver)+rd('i18n27.js')+'const SLIP27='+json.dumps(re.sub(r'/\*.*?\*/', '', slip, flags=re.S).replace('\n', ''), ensure_ascii=False)+';\n'+rd('landing27.js')+rd('ui27.js')+'/* @@ui27-js-end */\n'+s[k:]
if os.path.exists(os.path.join(H, 'landing27.html')):
    k = s.index('<!-- ============ APP ============ -->'); s = s[:k]+'<!-- @@ui27-land -->\n'+rd('landing27.html')+'<!-- @@ui27-land-end -->\n'+s[k:]
open(OUT, 'w', encoding='utf-8').write(s); print('OK', len(s.encode())//1024, 'KB ->', os.path.relpath(OUT))
