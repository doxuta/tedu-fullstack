# -*- coding: utf-8 -*-
"""Đóng gói logo cho web và app:  python3 logo_goi.py THU_MUC_ANH     (chạy sau logo.py ở cỡ 1024)

  web27/ui/logo-tat.webp, logo-bat.webp     ảnh trong menu, màn chờ (nhúng thẳng vào tệp HTML)
  assets27/mu-<dịp>.webp                    mũ lễ, chỉ tải khi tới dịp; rộng gấp rưỡi khối logo
  assets27/logo-180.png                     biểu tượng khi ghim lên màn hình chính
  docs/logo.png                             logo cho README
  app/assets/logo.png, icon.png             app Flutter: logo trong app, ảnh gốc của biểu tượng ứng dụng"""
import os, sys
from PIL import Image, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(H, '..', '..'); D = sys.argv[1]; MU = ('noel', 'newyear', 'tet', 'valentine', 'hoa')
op = lambda n: Image.open(os.path.join(D, n+'.png')).convert('RGBA')
def ghi(im, *p, **k):
    f = os.path.join(G, *p); os.makedirs(os.path.dirname(f), exist_ok=True); im.save(f, **k); print('%-34s %4dx%-4d %5.1f KB' % ('/'.join(p), *im.size, os.path.getsize(f)/1024))
sua = lambda im, w: im.resize((w, w), Image.LANCZOS)
tat, bat = op('logo-tat'), op('logo-bat'); khung = bat.getbbox(); tat, bat = tat.crop(khung), bat.crop(khung)          # sát mép khối, để cỡ khai trong CSS là cỡ thật
for n, im in (('tat', tat), ('bat', bat)): ghi(sua(im, 288), 'web27', 'ui', 'logo-%s.webp' % n, quality=88, method=6, alpha_quality=92)
def kin(im, w, day=1.045):
    """biểu tượng ứng dụng: màu viền tràn kín bốn góc, máy tự bo theo kiểu của nó"""
    S = 1024; e = sua(im, round(S*day)); o = (S-e.width)//2; nen = Image.new('RGBA', (S, S)); px = nen.load(); a, b = e.getpixel((e.width//2, round(e.height*.026))), e.getpixel((e.width//2, round(e.height*.974)))
    for y in range(S):
        t = y/(S-1); c = tuple(round(a[i]*(1-t)+b[i]*t) for i in range(3))+(255,)
        for x in range(S): px[x, y] = c
    nen.alpha_composite(e, (max(o, 0), max(o, 0)), (max(-o, 0), max(-o, 0))); return sua(nen, w).convert('RGB')
ghi(kin(bat, 180), 'assets27', 'logo-180.png', optimize=True); ghi(sua(bat, 512), 'docs', 'logo.png', optimize=True)
ghi(sua(bat, 384), 'app', 'assets', 'logo.png', optimize=True); ghi(kin(bat, 1024), 'app', 'assets', 'icon.png', optimize=True)
w = round((khung[2]-khung[0])*1.5)
for k in MU:
    m = op('mu-'+k); c = m.width//2; h = w//2; ghi(sua(m.crop((c-h, c-h, c+h, c+h)), 432), 'assets27', 'mu-%s.webp' % k, quality=86, method=6, alpha_quality=90)
