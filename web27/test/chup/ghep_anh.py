# -*- coding: utf-8 -*-
"""Nén ảnh README sau khi chạy readme.mjs:   python3 ghep_anh.py ../../../_ui/doc/vi ../../../docs/screenshots landing=2027-landing,dark=2027-dark
Mỗi cặp là <ảnh thô>=<tên tệp>. Bốn ảnh điện thoại m1..m4 luôn được ghép thành 2027-mobile.jpg."""
import os, sys
from PIL import Image, ImageDraw
src, out, names = sys.argv[1], sys.argv[2], dict(q.split('=') for q in sys.argv[3].split(',')); os.makedirs(out, exist_ok=True)
for n, f in names.items():
    i = Image.open('%s/%s.png' % (src, n)).convert('RGB'); i.resize((1600, round(i.height*1600/i.width)), Image.LANCZOS).save('%s/%s.jpg' % (out, f), quality=87, optimize=True, progressive=True)
P = [Image.open('%s/m%d.png' % (src, k)).convert('RGB') for k in (1, 2, 3, 4)]; w = 420; h = round(P[0].height*w/P[0].width); g = 36; S = Image.new('RGB', (4*w+5*g, h+2*g), '#DCE4FF')
for k, i in enumerate(P):
    m = Image.new('L', (w*2, h*2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w*2-1, h*2-1), radius=84, fill=255); S.paste(i.resize((w, h), Image.LANCZOS), (g+k*(w+g), g), m.resize((w, h), Image.LANCZOS))
S.save('%s/2027-mobile.jpg' % out, quality=87, optimize=True, progressive=True)
