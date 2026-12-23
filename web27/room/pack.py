# -*- coding: utf-8 -*-
"""Gói dữ liệu đã nướng thành tệp cho web:  python3 pack.py BAKE_DIR OUT_DIR base [tên dịp lễ ...]"""
import sys, json, zlib, struct, os
import numpy as np, cv2
from PIL import Image
B, O = sys.argv[1], sys.argv[2]; os.makedirs(O, exist_ok=True)
SC = dict(amb=1.3, sun=3.2, night=2.4, lamp=4.0, flash=5.0); Q = dict(amb=80, sun=74, night=74, lamp=76, flash=70)      # mức sáng tối đa của mỗi lớp (đã tách màu, chỉ còn ánh sáng)
def planes(a, bits):          # sai phân từng cột rồi tách byte thấp/cao: nén tốt hơn hẳn
    a = np.diff(a, prepend=0); a = ((a << 1) ^ (a >> 63)).astype('u8') if bits > 8 else (a & 255).astype('u8'); return b''.join(((a >> (8*k)) & 255).astype('u1').tobytes() for k in range(bits//8))
def spill(x, cov):
    """chỗ trống giữa các mảnh lấy màu của mảnh gần nhất: nhìn xa hay nghiêng cũng không hiện đường chỉ ở mép"""
    if cov.all(): return x
    _, lb = cv2.distanceTransformWithLabels((~cov).astype('u1'), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); idx = np.zeros(lb.max()+1, 'i8'); f = np.flatnonzero(cov); idx[lb.ravel()[f]] = f; return x.reshape(-1, x.shape[-1])[idx[lb]]
for pk in sys.argv[3:]:
    tot = 0
    for m in SC:
        if not os.path.exists(os.path.join(B, '%s.%s.npy' % (pk, m))): continue
        x = np.load(os.path.join(B, '%s.%s.npy' % (pk, m))).astype('f4'); cov = x[..., 3] > .5; x = x[..., :3]; bf = os.path.join(B, pk+'.bare.npy')
        if m == 'amb' and os.path.exists(bf): x = np.maximum(x, cv2.resize(np.load(bf).astype('f4')[..., :3], x.shape[1::-1], interpolation=cv2.INTER_CUBIC)*.40)   # dưới chân đồ là bóng mềm, không phải lỗ đen
        sf = os.path.join(B, pk+'.solo.npy')
        if m == 'amb' and os.path.exists(sf): x = np.maximum(x, cv2.resize(np.load(sf).astype('f4')[..., :3], x.shape[1::-1], interpolation=cv2.INTER_CUBIC)*.46)   # mặt dưới và mặt sau của món có cử động
        x = spill(x, cov); x = np.clip(x/SC[m], 0, 1); e = np.where(x <= .0031308, x*12.92, 1.055*np.power(np.maximum(x, 1e-8), 1/2.4)-.055); im = (e*255+.5).astype('u1')
        im = cv2.fastNlMeansDenoisingColored(im[..., ::-1].copy(), None, 2.2 if m == 'amb' else 3, 4, 5, 13)[..., ::-1]; f = os.path.join(O, '%s-%s.webp' % (pk, m)); Image.fromarray(im).save(f, quality=Q[m], method=6); tot += os.path.getsize(f); print(pk, m, im.shape[0], os.path.getsize(f)//1024, 'KB')
    f = os.path.join(B, pk+'.col.npy')
    if os.path.exists(f):
        x = np.clip(np.load(f).astype('f4'), 0, 1); a = np.load(os.path.join(B, pk+'.amb.npy'))[..., 3].astype('f4'); x = spill(x, cv2.resize(a, x.shape[1::-1], interpolation=cv2.INTER_NEAREST) > .5); im = (np.where(x <= .0031308, x*12.92, 1.055*np.power(np.maximum(x, 1e-8), 1/2.4)-.055)*255+.5).astype('u1'); f = os.path.join(O, pk+'-col.webp'); Image.fromarray(im).save(f, quality=88, method=6); tot += os.path.getsize(f); print(pk, 'col', im.shape[0], os.path.getsize(f)//1024, 'KB')
    f = os.path.join(B, pk+'.occ.npy')
    if os.path.exists(f):
        x = cv2.medianBlur(np.load(f).astype('f4'), 3); OK = 3 if x.ndim == 3 else 2; im = (np.clip(x/OK, 0, 1)*255+.5).astype('u1'); im = cv2.fastNlMeansDenoisingColored(im[..., ::-1].copy(), None, 3, 5, 5, 13)[..., ::-1] if OK == 3 else cv2.fastNlMeansDenoising(im, None, 5, 5, 13)
        f = os.path.join(O, pk+'-occ.webp'); Image.fromarray(im).save(f, quality=82 if OK == 3 else 70, method=6); tot += os.path.getsize(f); print(pk, 'occ', os.path.getsize(f)//1024, 'KB')
    z = np.load(os.path.join(B, pk+'.npz')); V, I = z['V'].astype('i8'), z['I'].astype('i8'); d = json.load(open(os.path.join(B, pk+'.json'))); d['sc'] = SC; q = os.path.join(B, pk+'.occ.npy'); d['occ'] = 3 if os.path.exists(q) and np.load(q, mmap_mode='r').ndim == 3 else 2; d['nv'] = len(V); d['ni'] = len(I)
    raw = b''.join(planes(V[:, k], 24) for k in range(5)) + b''.join(planes(V[:, k], 8) for k in range(5, 11)) + planes(I, 24)
    h = json.dumps(d, separators=(',', ':')).encode(); c = zlib.compressobj(9, zlib.DEFLATED, -15); out = c.compress(struct.pack('<I', len(h))+h+raw)+c.flush(); open(os.path.join(O, pk+'.bin'), 'wb').write(out); print(pk, len(V), 'v', len(I)//3, 'tri', len(out)//1024, 'KB + textures', tot//1024, 'KB')
