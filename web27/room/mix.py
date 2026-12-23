# -*- coding: utf-8 -*-
"""Trộn các lớp xem thử như trên web:  python3 mix.py PREFIX OUT.jpg amb=1 sun=1 night=0 lamp=0 flash=0   (muốn nhuộm màu một lớp: lamp=1,.8,.6)"""
import sys, numpy as np
from PIL import Image
pre, out = sys.argv[1:3]; c = 0
for q in sys.argv[3:]:
    k, v = q.split('='); v = np.array([float(t) for t in v.split(',')], 'f4')
    if v.any(): c = c+np.load('%s.%s.npy' % (pre, k)).astype('f4')*v
c = np.maximum(c*1.08, 0); x = c.min(-1, keepdims=True); c = c-np.where(x < .08, x-6.25*x*x, .04); p = c.max(-1, keepdims=True); s = .76; d = 1-s; n = 1-d*d/(p+d-s); t = c*n/np.maximum(p, 1e-6); g = 1-1/(.15*(p-n)+1); c = np.where(p < s, c, t*(1-g)+n*g)
c = np.where(c <= .0031308, c*12.92, 1.055*np.power(np.maximum(c, 1e-5), 1/2.4)-.055); Image.fromarray((np.clip(c, 0, 1)*255+.5).astype('u1')).save(out, quality=93)
