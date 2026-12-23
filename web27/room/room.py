# -*- coding: utf-8 -*-
"""Góc dạy học 3D của TEdu 2027 — dựng hoàn toàn bằng code trong Blender.

  blender -b -P room.py -- preview OUT.png [day|night|lamp] [W H SPP] [--set newyear]

Trục: x sang phải, y đi vào tường (tường sau ở y=0, phòng mở về phía -y), z lên trên. Đơn vị: mét.
Mỗi món đồ là một object riêng, tên object = tên dùng trong web để bắt hover và chuyển trang.
"""
import bpy, bmesh, math, sys, random, os
from mathutils import Vector, Matrix, Euler
R = math.radians
DET = .62                             # độ mịn lưới: nhỏ hơn = nhẹ hơn
QL = [1.0]                            # món đứng gần mắt, có đường cong lớn thì mịn hơn
def fine(q):
    def deco(f):
        def g(*a, **k):
            old = QL[0]; QL[0] = q
            try: return f(*a, **k)
            finally: QL[0] = old
        return g
    return deco
def sg(n, lo=8, r=1.0): return max(lo, int(round(n*DET*QL[0]*min(1, max(.34, (r/.15)**.5))/2)*2))   # vật càng nhỏ, lưới càng thưa
W, D, HT = 8.7, 4.4, 4.9            # rộng, sâu, cao
C = bpy.context

# ------------------------------------------------------------------ vật liệu
def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple((x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4) for x in c) + (1,)
_M = {}
def M(hex_, rough=.62, emit=0.0, coat=0.0, sss=0.0):
    k = (hex_, rough, emit, coat, sss)
    if k in _M: return _M[k]
    m = bpy.data.materials.new('m_%s_%d' % (hex_.lstrip('#'), len(_M))); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = lin(hex_)
    b.inputs['Roughness'].default_value = rough
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .12
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.06, .03, .02)
    if emit: b.inputs['Emission Color'].default_value = lin(hex_); b.inputs['Emission Strength'].default_value = emit
    _M[k] = m; return m
WALL, WALL2, TRIM = '#C5D1FC', '#7D99F1', '#FFFFFF'
OAK, OAK2, OAK3 = '#EDBE8B', '#D99E68', '#F6D8B4'
CORAL, SUN, PINK, MINT, TEAL, BLUE, LILAC = '#FF7A5C', '#FFC531', '#FF9FB6', '#8FE0BE', '#18B3AB', '#4A86FF', '#A48BFF'
LEAF, LEAF2, BOARD, INK, PAPER = '#46B277', '#2E9462', '#1F6A54', '#2A2F45', '#FFFDF8'
# Mỗi dịp lễ có thể khoác cho phòng một bộ áo riêng: tường, gỗ, rèm, thảm, đồ nào đứng đâu (xem SKIN_NOEL).
# Không khai báo thì mọi thứ giữ màu thường ngày.
SKIN = {}; _BASE = {k: globals()[k] for k in ('WALL', 'WALL2', 'TRIM', 'OAK', 'OAK2', 'OAK3', 'CORAL', 'MINT')}
def K(k, v=None): return SKIN.get(k, v)
def wear(sk): SKIN.clear(); SKIN.update(sk or {}); globals().update(_BASE); globals().update({k: v for k, v in SKIN.items() if k in _BASE})

# ------------------------------------------------------------------ khối cơ bản
def fin(bm, m, loc=(0, 0, 0), rot=(0, 0, 0), smooth=True):
    me = bpy.data.meshes.new('p'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    me.materials.append(m if not isinstance(m, str) else M(m))
    o = bpy.data.objects.new('p', me); C.collection.objects.link(o); o.location = loc; o.rotation_euler = Euler(rot); return o
def box(w, d, h, loc=(0, 0, 0), m=OAK, r=.02, seg=3, rot=(0, 0, 0)):
    """hộp bo cạnh; loc là tâm mặt đáy"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x*w, v.co.y*d, (v.co.z+.5)*h))
    r = min(r, w*.49, d*.49, h*.49)
    if r > 0: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=r, segments=1 if r < .008 else (2 if r < .05 and QL[0] < 1.3 else min(max(seg, 3), 3+int(QL[0] > 1.3))), profile=.5, affect='EDGES', clamp_overlap=True)
    return fin(bm, m, loc, rot)
def cyl(r1, h, loc=(0, 0, 0), m=OAK, r2=None, b=.015, seg=40, rot=(0, 0, 0)):
    bm = bmesh.new(); r2 = r1 if r2 is None else r2
    bmesh.ops.create_cone(bm, cap_ends=True, segments=sg(seg, 8, max(r1, r2)), radius1=r1, radius2=max(r2, 1e-4), depth=h)
    bmesh.ops.translate(bm, vec=(0, 0, h/2), verts=bm.verts[:])
    b = min(b, h*.45, min(r1, r2 if r2 > .002 else r1)*.8)
    if b > 0:
        e = [e for e in bm.edges if len(e.link_faces) == 2 and any(len(f.verts) > 4 for f in e.link_faces)]
        bmesh.ops.bevel(bm, geom=e, offset=b, segments=(5 if b > .035 else 2 if b > .012 else 1)+int(QL[0] > 1.3), profile=.5, affect='EDGES', clamp_overlap=True)
    return fin(bm, m, loc, rot)
def ball(rx, ry, rz, loc=(0, 0, 0), m=OAK, rot=(0, 0, 0), u=36, v=22):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=sg(u, 8, max(rx, ry, rz)), v_segments=sg(v, 5, max(rx, ry, rz)), radius=1)
    for q in bm.verts: q.co = Vector((q.co.x*rx, q.co.y*ry, q.co.z*rz))
    return fin(bm, m, loc, rot)
def curve(prof, k=5):
    """làm mềm đường biên: nội suy Catmull-Rom qua các điểm"""
    P = [Vector((a, b)) for a, b in prof]; out = []
    for i in range(len(P)-1):
        a, b, c, d = P[max(i-1, 0)], P[i], P[i+1], P[min(i+2, len(P)-1)]
        for j in range(k): t = j/k; v = .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t); out.append((max(v.x, 0), v.y))
    return out+[tuple(P[-1])]
def lathe(prof, loc=(0, 0, 0), m=OAK, seg=44, rot=(0, 0, 0), soft=0):
    """xoay một đường biên [(r,z)...] quanh trục z"""
    if soft: prof = curve(prof, soft)
    seg = sg(seg, 14, max(q[0] for q in prof)); bm = bmesh.new(); rings = []
    for r, z in prof:
        rings.append([bm.verts.new((r*math.cos(2*math.pi*i/seg), r*math.sin(2*math.pi*i/seg), z)) for i in range(seg)] if r > 1e-5 else [bm.verts.new((0, 0, z))])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i+1) % seg
            q = [a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)]]
            u = []; [u.append(x) for x in q if x not in u]
            if len(u) > 2: bm.faces.new(u)
    return fin(bm, m, loc, rot)
def tube(pts, r, m=OAK, loc=(0, 0, 0), rot=(0, 0, 0), res=10, cyclic=False, taper=None):
    cu = bpy.data.curves.new('c', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 0 if r < .007 else (1 if r < .018 else 2+2*int(QL[0] > 1.3)); cu.resolution_u = max(2, int(res*.5*QL[0])); cu.use_fill_caps = True
    s = cu.splines.new('NURBS'); s.points.add(len(pts)-1)
    for i, p in enumerate(pts): s.points[i].co = (*p, 1); s.points[i].radius = taper[i] if taper else 1
    s.order_u = min(4, len(pts)); s.use_endpoint_u = True; s.use_cyclic_u = cyclic
    t = bpy.data.objects.new('c', cu); C.collection.objects.link(t); dg = C.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(t.evaluated_get(dg)); bpy.data.objects.remove(t)
    for p in me.polygons: p.use_smooth = True
    me.materials.clear(); me.materials.append(M(m) if isinstance(m, str) else m)
    o = bpy.data.objects.new('p', me); C.collection.objects.link(o); o.location = loc; o.rotation_euler = Euler(rot); return o
def leaf(L, w, loc, rot, m=LEAF, bend=.35, notch=0):
    """một chiếc lá có gân giữa, cong xuống"""
    bm = bmesh.new(); n, k = 8, 3; g = []
    for i in range(n+1):
        t = i/n; half = w*math.sin(math.pi*min(1, t*.96+.02))**.8*(1-.25*t); row = []
        for j in range(-k, k+1):
            s = j/k; row.append(bm.verts.new((s*half, t*L*math.cos(bend*t), -L*math.sin(bend*t)*t*.8 + abs(s)*half*.32)))
        g.append(row)
    for a, b in zip(g, g[1:]):
        for j in range(2*k): bm.faces.new((a[j], a[j+1], b[j+1], b[j]))
    return fin(bm, m, loc, rot)
def grp(name, parts, loc=(0, 0, 0), rot=(0, 0, 0), wn=True):
    """gộp các mảnh thành một món đồ, gốc toạ độ ở chân món đồ"""
    dg = C.evaluated_depsgraph_get(); bm = bmesh.new(); mats = []
    for p in parts:
        C.view_layer.update(); me = bpy.data.meshes.new_from_object(p.evaluated_get(C.evaluated_depsgraph_get()))
        me.transform(p.matrix_world); off = []
        for mt in me.materials:
            if mt not in mats: mats.append(mt)
            off.append(mats.index(mt))
        for f in me.polygons: f.material_index = off[f.material_index] if off else 0
        bm.from_mesh(me); bpy.data.objects.remove(p, do_unlink=True)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for mt in mats: me.materials.append(mt)
    o = bpy.data.objects.new(name, me); C.collection.objects.link(o); o.location = loc; o.rotation_euler = Euler(rot)
    if wn:
        md = o.modifiers.new('wn', 'WEIGHTED_NORMAL'); md.weight = 100; md.keep_sharp = True
    return o
def T(parts, loc=(0, 0, 0), rot=(0, 0, 0), s=1):
    """dời cả cụm mảnh"""
    m = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Scale(s, 4)
    C.view_layer.update()
    for p in parts: p.matrix_world = m @ p.matrix_world
    return parts

def paint(base, layers, rough=.62, coat=0):
    """vật liệu tô màu theo vị trí: mỗi lớp là (màu, [mặt nạ...]); mặt nạ = ('e', tâm, bán kính, mềm) hoặc ('b', trục, tâm, rộng, nghiêng theo z, z thấp nhất)"""
    m = bpy.data.materials.new('paint_%d' % len(bpy.data.materials)); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .12
    P = nt.nodes.new('ShaderNodeNewGeometry').outputs['Position']; xyz = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(P, xyz.inputs[0])
    def math_(op, a, b_=None, c=None):
        n = nt.nodes.new('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, b_, c)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: nt.links.new(v, n.inputs[i])
        return n.outputs[0]
    def smooth(v, a, b_):
        n = nt.nodes.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; nt.links.new(v, n.inputs['Value'])
        for k, x in (('From Min', a), ('From Max', b_), ('To Min', 0), ('To Max', 1)): n.inputs[k].default_value = x
        return n.outputs['Result']
    def mask(q):
        if q[0] == 'e':
            v = nt.nodes.new('ShaderNodeVectorMath'); v.operation = 'SUBTRACT'; nt.links.new(P, v.inputs[0]); v.inputs[1].default_value = q[1]; d = nt.nodes.new('ShaderNodeVectorMath'); d.operation = 'DIVIDE'; nt.links.new(v.outputs[0], d.inputs[0]); d.inputs[1].default_value = q[2]
            l = nt.nodes.new('ShaderNodeVectorMath'); l.operation = 'LENGTH'; nt.links.new(d.outputs[0], l.inputs[0]); return math_('SUBTRACT', 1.0, smooth(l.outputs['Value'], 1-q[3], 1+q[3]))
        a = math_('ABSOLUTE', math_('SUBTRACT', math_('ADD', xyz.outputs['XYZ'.index(q[1])], math_('MULTIPLY', xyz.outputs[2], q[4])), q[2])); w = math_('SUBTRACT', 1.0, smooth(a, q[3]*.55, q[3])); return math_('MULTIPLY', w, smooth(xyz.outputs[2], q[5], q[5]+.05))
    rgb = nt.nodes.new('ShaderNodeRGB'); rgb.outputs[0].default_value = lin(base); cur = rgb.outputs[0]
    for col, ms in layers:
        a = None
        for q in ms: k = mask(q); a = k if a is None else math_('MAXIMUM', a, k)
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(a, mx.inputs[0]); nt.links.new(cur, mx.inputs[6]); mx.inputs[7].default_value = lin(col); cur = mx.outputs[2]
    nt.links.new(cur, b.inputs['Base Color']); return m
def melt(parts, m, voxel=.012, smooth=12, keep=.42):
    """hoà nhiều khối thành một thân liền mạch như nặn bằng tay (không còn khe, không còn lỗ)"""
    C.view_layer.update(); bm = bmesh.new()
    for p in parts:
        me = bpy.data.meshes.new_from_object(p.evaluated_get(C.evaluated_depsgraph_get())); me.transform(p.matrix_world); bm.from_mesh(me); bpy.data.objects.remove(p, do_unlink=True)
    me = bpy.data.meshes.new('melt'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('p', me); C.collection.objects.link(o)
    a = o.modifiers.new('r', 'REMESH'); a.mode = 'VOXEL'; a.voxel_size = voxel; a.use_smooth_shade = True; b = o.modifiers.new('s', 'SMOOTH'); b.factor = .8; b.iterations = smooth; d = o.modifiers.new('d', 'DECIMATE'); d.ratio = keep; C.view_layer.update()
    m2 = bpy.data.meshes.new_from_object(o.evaluated_get(C.evaluated_depsgraph_get())); bpy.data.objects.remove(o, do_unlink=True); m2.materials.clear(); m2.materials.append(m)
    for p in m2.polygons: p.use_smooth = True
    q = bpy.data.objects.new('p', m2); C.collection.objects.link(q); return q
# ------------------------------------------------------------------ căn phòng
def panel(us, vs, cell, at, cols):
    """một mảng tường chia ô: us, vs là các vạch chia, cell(i, j) cho chỉ số màu (None là chừa trống), at(u, v) cho toạ độ. Lưới liền nên ánh sáng không đứt ở chỗ đổi màu"""
    bm = bmesh.new(); g = [[bm.verts.new(at(u, v)) for v in vs] for u in us]
    for i in range(len(us)-1):
        for j in range(len(vs)-1):
            k = cell(i, j)
            if k is not None: f = bm.faces.new((g[i][j], g[i+1][j], g[i+1][j+1], g[i][j+1])); f.material_index = k
    for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
    me = bpy.data.meshes.new('p'); bm.to_mesh(me); bm.free(); [me.materials.append(M(c)) for c in cols]; o = bpy.data.objects.new('p', me); C.collection.objects.link(o); return o
def bands(a, b, pat, must=()):
    """vạch chia theo hoạ tiết lặp [(màu, bề rộng), ...]; must là các vạch bắt buộc phải có. Trả về vạch và màu của từng dải"""
    x, i, L = a, 0, [(a, 0)]
    while x < b-1e-6: x += pat[i % len(pat)][1]; i += 1; L.append((min(x, b), i % len(pat)))
    us = sorted({round(q, 5) for q, _ in L} | {round(m, 5) for m in must}); col = []
    for u, v in zip(us, us[1:]):
        m = (u+v)/2; k = 0
        for (q, c), (q2, _) in zip(L, L[1:]):
            if q-1e-6 <= m <= q2+1e-6: k = c; break
        col.append(k)
    return us, col
PIVOT = {}                          # tên mảnh -> khớp xoay (toạ độ phòng), mặc định là tâm đáy
def piv(name, *co): PIVOT[name] = [round(co[0], 4), round(co[2], 4), round(-co[1], 4)]
WX, WZ, WW, WH = -3.12, 1.12, 1.62, 1.66      # cửa sổ: tâm x, đáy z, rộng, cao
def shell():
    def wall(z0, z1, m, hole=None):
        bm = bmesh.new(); x0, x1 = -W/2, W/2
        if hole:
            a, b, c, d = hole; o = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]; i = [(a, c), (b, c), (b, d), (a, d)]
            O = [bm.verts.new((x, 0, z)) for x, z in o]; I = [bm.verts.new((x, 0, z)) for x, z in i]
            for k in range(4): bm.faces.new((O[k], O[(k+1) % 4], I[(k+1) % 4], I[k]))
        else: bm.faces.new([bm.verts.new((x, 0, z)) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))])
        o = fin(bm, m, smooth=False)
        return o
    if K('paper'):                  # tường dán giấy sọc, nửa dưới ốp gỗ có rãnh
        pw, pb = K('paper'), K('bead'); a, b, c, d = WX-WW/2, WX+WW/2, WZ, WZ+WH; vs = [1.02, c, d, HT]; P = []; back = lambda x, z: (x, 0, z)
        us, col = bands(-W/2, W/2, pw, (a, b)); P.append(panel(us, vs, lambda i, j: None if j == 1 and us[i] > a-1e-4 and us[i+1] < b+1e-4 else col[i], back, [q[0] for q in pw])); u2, c2 = bands(-W/2, W/2, pb); P.append(panel(u2, [0, 1.02], lambda i, j: c2[i], back, [q[0] for q in pb]))
        for side in (lambda u, z: (-W/2, u-D, z), lambda u, z: (W/2, -u, z)): u3, c3 = bands(0, D, pw); P.append(panel(u3, vs, lambda i, j: c3[i], side, [q[0] for q in pw])); u4, c4 = bands(0, D, pb); P.append(panel(u4, [0, 1.02], lambda i, j: c4[i], side, [q[0] for q in pb]))
    else: UP = K('wall')() if K('wall') else WALL; P = [wall(1.02, HT, UP, (WX-WW/2, WX+WW/2, WZ, WZ+WH)), wall(0, 1.02, WALL2)]
    for sx in (() if K('paper') else (-1, 1)):
        for z0, z1, m in ((0, 1.02, WALL2), (1.02, HT, UP)):
            bm = bmesh.new(); bm.faces.new([bm.verts.new((sx*W/2, y, z)) for y, z in ((0, z0), (-D, z0), (-D, z1), (0, z1))]); P.append(fin(bm, m, smooth=False))
    P += [box(W, .035, .05, (0, -.0175, 1.0), TRIM, .012), box(W, .05, .13, (0, -.025, 0), TRIM, .015)]
    for sx in (-1, 1): P += [box(.05, D, .13, (sx*(W/2-.025), -D/2, 0), TRIM, .015), box(.035, D, .05, (sx*(W/2-.0175), -D/2, 1.0), TRIM, .012)]
    # lòng cửa sổ
    for sx in (-1, 1): P.append(box(.03, .3, WH+.06, (WX+sx*(WW/2+.015), .15, WZ-.03), TRIM, 0))
    P += [box(WW+.06, .3, .03, (WX, .15, WZ+WH), TRIM, 0), box(WW+.06, .3, .03, (WX, .15, WZ-.03), TRIM, 0)]
    grp('shell', P, wn=False)
    if K('floorfn'): K('floorfn')(); K('rug')(); return
    # sàn gỗ: từng thanh một, so le
    random.seed(7); P = [box(W, D, .02, (0, -D/2, -.0275), K('floor0', '#D9A873'), 0)]; n = 11; dy = D/n; tone = K('floor', ['#F3CFA6', '#EFC799', '#F5D5B0', '#EDC394', '#F1CBA0'])
    for i in range(n):
        x = -W/2 - random.random()*1.6
        while x < W/2:
            L = 1.5+random.random()*.9; a, b = max(x, -W/2), min(x+L, W/2)
            if b-a > .02: P.append(box(b-a-.005, dy-.005, .03, ((a+b)/2, -dy*(i+.5), -.03), random.choice(tone), .004, 1))
            x += L
    grp('floor', P)
    if K('rug'): K('rug')(); return
    P = [cyl(1, .03, (0, 0, 0), '#FFF6EE', b=.012, seg=72), cyl(.9, .034, (0, 0, 0), '#FFC9BC', b=.006, seg=72), cyl(.8, .038, (0, 0, 0), '#FFF6EE', b=.006, seg=72)]
    for p in P: p.scale = (1.72, .92, 1)
    grp('rug', P, (-.35, -1.72, 0))
def window():
    f = .085; P = [box(WW+.2, .09, .1, (0, 0, -.1), TRIM, .02), box(WW+.36, .24, .06, (0, -.08, -.14), TRIM, .022), box(WW+.2, .09, .1, (0, 0, WH), TRIM, .02)]
    for sx in (-1, 1): P.append(box(.1, .09, WH, (sx*(WW/2+.05), 0, 0), TRIM, .02))
    P += [box(f*.62, .05, WH, (0, .06, 0), TRIM, .012), box(WW, .05, f*.62, (0, .06, WH*.60), TRIM, .012)]
    grp('window', P, (WX, 0, WZ))
    if K('shutters'): K('shutters')(); return
    # rèm: hai cánh vén
    def cur(sx):
        bm = bmesh.new(); n, k = 66, 14; w = .52; g = []
        for j in range(k+1):
            t = j/k; z = -t*2.18; pinch = 1-.52*math.exp(-((t-.60)/.20)**2)
            g.append([bm.verts.new((sx*(w*pinch*(i/n)-.05), -.045*math.cos(i/n*math.pi*11)*(.55+.45*t)*pinch-.03, z)) for i in range(n+1)])
        for a, b in zip(g, g[1:]):
            for i in range(n): bm.faces.new((a[i], a[i+1], b[i+1], b[i]))
        o = fin(bm, K('curtain', '#FFF3F0')) if not K('plaid') else None
        if o is None:                                    # vải kẻ ô: mỗi ô vải là một màu, sọc dọc trộn với sọc ngang như dệt thật
            bm.free(); bm = bmesh.new(); pl = K('plaid'); tile, hue = pl['tile'], pl['hue']; rows = [0.0]; per = pl['per']; cols = []
            while rows[-1] < 1-1e-6: rows += [min(1.0, rows[-1]+q[1]*per) for q in [tile[(len(rows)-1) % len(tile)]]]
            n = 4*sum(q[2] for q in tile); mats = {}; seq = [k for _ in range(4) for k, q in enumerate(tile) for _ in range(q[2])]; g = []
            for t in rows:
                z = -t*2.18; pinch = 1-.52*math.exp(-((t-.60)/.20)**2); g.append([bm.verts.new((sx*(w*pinch*(i/n)-.05), -.045*math.cos(i/n*math.pi*11)*(.55+.45*t)*pinch-.03, z)) for i in range(n+1)])
            for j in range(len(rows)-1):
                for i in range(n):
                    a_, b_ = lin(hue[tile[seq[i]][0]]), lin(hue[tile[j % len(tile)][0]]); c_ = tuple(((x+y)/2) for x, y in zip(a_, b_))[:3]; hx = '#'+''.join('%02X' % round(255*(x*12.92 if x <= .0031308 else 1.055*x**(1/2.4)-.055)) for x in c_)
                    if hx not in mats: mats[hx] = len(mats); cols.append(hx)
                    f = bm.faces.new((g[j][i], g[j][i+1], g[j+1][i+1], g[j+1][i])); f.material_index = mats[hx]
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = bpy.data.meshes.new('p'); bm.to_mesh(me); bm.free(); [me.materials.append(M(c_, .85)) for c_ in cols]
            for p in me.polygons: p.use_smooth = True
            o = bpy.data.objects.new('p', me); C.collection.objects.link(o)
        z = -.60*2.18; tie = box(.30, .1, .05, (sx*.10, -.035, z-.03), K('tie', CORAL), .02)
        return [o, tie]
    x = WW/2+.30
    grp('curtainL', cur(1), (WX-x, -.265, WZ+WH+.30), wn=False); grp('curtainR', cur(-1), (WX+x, -.265, WZ+WH+.30), wn=False)
    grp('rod', [tube([(-1.24, 0, 0), (1.24, 0, 0)], .02, OAK2), ball(.045, .045, .045, (-1.26, 0, 0), OAK2), ball(.045, .045, .045, (1.26, 0, 0), OAK2)] + [box(.03, .26, .03, (sx*1.12, .13, -.015), OAK2, .008) for sx in (-1, 1)], (WX, -.265, WZ+WH+.31))
def bench():
    w, d, h = 1.96, .66, .52; P = [box(w, d, h-.06, (0, 0, .06), TRIM, .03), box(w-.1, d-.1, .07, (0, 0, 0), K('plinth', '#C9D2F0'), .01)]
    for i in (-1, 1): P += [box(w/2-.08, .03, h-.20, (i*(w/4-.005), -d/2, .14), K('panel', '#F3F5FF'), .02), ball(.022, .022, .022, (i*.10, -d/2-.03, h*.62), SUN)]
    P.append(box(w-.04, d-.03, .14, (0, 0, h), K('cushion', '#FFB9A8'), .065, 5))
    grp('bench', P, (WX, -.36, 0))
    grp('pillow', [box(.42, .16, .37, (0, 0, 0), '#FFD86B', .078, 6)], (WX-.66, -.345, h+.125), (R(-11), R(6), R(5)))
CAT = (WX+.24, -.41, .655, -6)        # chỗ mèo nằm: x, y, z, góc xoay
@fine(1.7)
def cat():
    O, WH_, DK = '#F9A552', '#FFF8EF', '#E27F2E'; (L, A) = (Vector(K('cat', CAT)[:3]), (0, 0, R(K('cat', CAT)[3]))); MX = Matrix.Translation(L) @ Euler(A).to_matrix().to_4x4(); at = lambda x, y, z: tuple(MX @ Vector((x, y, z)))
    def limb(pts, r0, r1): return [tube(pts, r0, O, taper=[1+(r1/r0-1)*i/(len(pts)-1) for i in range(len(pts))]), ball(r1*1.04, r1*1.04, r1*1.0, pts[-1], O), ball(r0, r0, r0, pts[0], O)]
    hx, hy, hz = -.262, -.135, .182
    # thân: lưng cong, hông đầy, ngực, hai tay gập dưới cằm, một bàn chân sau
    P = [ball(.300, .205, .165, (.03, .015, .162), O), ball(.200, .195, .158, (.165, -.005, .160), O), ball(.180, .165, .140, (-.150, -.020, .142), O), ball(.120, .085, .070, (.105, -.150, .078), O)]
    P += limb([(-.13, -.10, .080), (-.23, -.17, .052), (-.350, -.215, .042)], .058, .046) + limb([(-.06, -.12, .075), (-.13, -.21, .048), (-.215, -.262, .040)], .055, .044) + limb([(.13, -.18, .060), (.06, -.225, .044), (.00, -.238, .040)], .056, .042)
    fur = paint(O, [(DK, [('b', 'X', at(x, 0, 0)[0], .017, .12, .84) for x in (-.03, .055, .14, .225)]),
                    (WH_, [('e', at(-.375, -.225, .035), (.062, .060, .060), .05), ('e', at(-.240, -.272, .033), (.058, .056, .056), .05), ('e', at(-.025, -.245, .035), (.055, .055, .055), .05)])], .78)
    b = melt(P, fur, .0125, 9, .40)
    # kẻ ngón chân: bám đúng mặt bàn chân
    toes = []
    for c_, dr in ((Vector((-.350, -.215, .042)), R(208)), (Vector((-.215, -.262, .040)), R(222))):
        for da in (-17, 17):
            q = [b.closest_point_on_mesh(c_+Vector((math.cos(dr+R(da))*math.cos(R(e)), math.sin(dr+R(da))*math.cos(R(e)), math.sin(R(e))))*.075) for e in (38, 18, -2)]; toes.append(tube([tuple(p+n*.0006) for _, p, n, _ in q], .0020, '#DDB596', taper=[.4, 1, .6]))
    T(toes, tuple(MX.to_translation()), A); b.matrix_world = MX @ b.matrix_world; grp('cat', [b]+toes, wn=False)
    # đầu: má tròn, mõm trắng, tai mềm liền khối
    P = [ball(.142, .122, .116, (hx, hy, hz), O), ball(.074, .062, .058, (hx-.064, hy-.050, hz-.034), O), ball(.074, .062, .058, (hx+.054, hy-.056, hz-.034), O), ball(.050, .036, .036, (hx-.008, hy-.092, hz-.032), O)]
    def ear(q, k, m, loc, thin): e = lathe([(0, 0), (.055*k, 0), (.052*k, .036*k), (.038*k, .084*k), (.022*k, .118*k), (.011*k, .134*k), (0, .139*k)], m=m, seg=30, soft=3); e.scale = (1, thin, 1); return T([e], loc, (R(5), R(q*19), R(q*-10)))
    for q in (-1, 1): P += ear(q, 1.0, O, (hx+q*.074, hy+.012, hz+.056), .54)
    fc = paint(O, [(DK, [('e', at(hx+k*.034, hy-.045, hz+.108), (.0095, .040, .030), .28) for k in (-1, 0, 1)]), (WH_, [('e', at(hx-.034, hy-.105, hz-.034), (.046, .050, .040), .10), ('e', at(hx+.020, hy-.108, hz-.034), (.046, .050, .040), .10), ('e', at(hx-.010, hy-.080, hz-.075), (.075, .060, .036), .16)]), ('#FF9A80', [('e', at(hx-.008+q*.094, hy-.080, hz-.020), (.024, .040, .017), .55) for q in (-1, 1)])], .78)
    b = melt(P, fc, .0088, 10, .50); b.matrix_world = MX @ b.matrix_world; Q = []
    for q in (-1, 1):
        Q += ear(q, .62, '#FFA9A6', (hx+q*.0780, hy-.0125, hz+.078), .42)
        Q.append(tube([(-.028, .003, .007), (-.015, -.005, -.006), (0, -.007, -.0095), (.015, -.005, -.006), (.028, .003, .007)], .0054, INK, (hx-.008+q*.054, hy-.1125, hz+.012), (0, 0, R(q*24)), taper=[.35, .95, 1.05, .95, .35]))
        for k in (-1, 0, 1): Q.append(tube([(0, 0, 0), (q*.045, -.010, k*.007), (q*.094, 0, k*.019-.004)], .0021, '#FFFFFF', (hx-.008+q*.050, hy-.117, hz-.034+k*.006), taper=[1, .8, .35]))
    Q += [ball(.0145, .0085, .0095, (hx-.008, hy-.1285, hz-.013), '#F0708A'), tube([(-.013, 0, -.004), (-.006, -.002, -.009), (0, -.002, -.002), (.006, -.002, -.009), (.013, 0, -.004)], .0024, '#C9566E', (hx-.008, hy-.127, hz-.030))]
    T(Q, tuple(MX.to_translation()), A); grp('cathead', [b]+Q, wn=False); piv('cathead', *at(hx+.10, hy+.06, .075))
    # đuôi ôm vòng ra trước, chóp trắng
    pts = [(.255, .10, .125), (.345, .02, .098), (.352, -.115, .076), (.255, -.225, .064), (.105, -.285, .058), (-.040, -.300, .056)]
    P = [tube(pts, .050, O, taper=[.9, 1, 1, .98, .90, .74]), ball(.0385, .0385, .0375, pts[-1], O), ball(.045, .045, .045, pts[0], O)]
    tl = paint(O, [(DK, [('e', at(.300, -.190, .068), (.022, .070, .080), .22), ('e', at(.195, -.262, .062), (.020, .070, .080), .22), ('e', at(.090, -.290, .058), (.018, .070, .080), .22)]), (WH_, [('e', at(-.062, -.302, .056), (.064, .075, .075), .06)])], .78)
    b = melt(P, tl, .0100, 6, .42); b.matrix_world = MX @ b.matrix_world; grp('cattail', [b], wn=False); piv('cattail', *at(.28, .06, .11))
@fine(1.45)
def plant():
    P = [lathe([(0, 0), (.160, 0), (.180, .012), (.189, .05), (.236, .385), (.250, .400), (.252, .428), (.240, .436), (.226, .430), (.215, .37), (0, .36)], m='#FFFFFF', seg=56), cyl(.20, .02, (0, 0, .355), '#7A5747', b=0)]
    random.seed(4)
    for i in range(15):
        a = i*2.399; t = i/14; h = .55+.95*t; tilt = 62-46*t; rr = .05*(1-t); L = .50-.12*t
        P.append(tube([(rr*math.cos(a), rr*math.sin(a), .34), (.02*math.cos(a), .02*math.sin(a), .34+h*.5), (.05*math.cos(a), .05*math.sin(a), .34+h*.74)], .010, LEAF2))
        P.append(leaf(L, .125, (.05*math.cos(a), .05*math.sin(a), .34+h*.74), (R(90-tilt), 0, a-math.pi/2), LEAF if i % 3 else LEAF2, .75))
    grp('plant', P, (-4.0, -.62, 0))
def board():
    w, h, f = 2.62, 1.42, .07; P = [box(w, .035, h, (0, -.02, 0), BOARD, .004)]
    P += [box(w+2*f, .07, f, (0, -.035, -f), OAK, .016), box(w+2*f, .07, f, (0, -.035, h), OAK, .016)]
    for s in (-1, 1): P.append(box(f, .07, h, (s*(w+f)/2, -.035, 0), OAK, .016))
    P.append(box(w*.62, .13, .03, (.1, -.10, -f-.005), OAK2, .01))
    for i, c in enumerate(('#FFFFFF', '#FFD84D', '#FF9FB6', '#8FD3FF')): P.append(cyl(.012, .085, (-.42+i*.12, -.11, -.028), c, b=.003, seg=14, rot=(0, R(90), R(i*7-8))))
    P.append(box(.19, .075, .055, (.62, -.105, -.045), '#4A5A86', .014)); P.append(box(.19, .075, .02, (.62, -.105, -.046), '#F2D9A8', .006))
    grp('board', P, (-.62, 0, 1.58))
@fine(1.45)
def clock():
    P = [cyl(.265, .07, (0, 0, 0), SUN, b=.026, seg=64, rot=(R(90), 0, 0)), cyl(.225, .012, (0, -.066, 0), '#FFFFFF', b=.004, seg=64, rot=(R(90), 0, 0))]
    for i in range(12):
        a = R(i*30); L = .034 if i % 3 == 0 else .018; P.append(box(.013 if i % 3 == 0 else .008, .004, L, (.193*math.sin(a), -.080, .193*math.cos(a)), INK if i % 3 == 0 else '#9AA3BD', .001, 1, rot=(0, a, 0)))
        P[-1].location -= Vector((0, 0, 0))
    grp('clock', P, (1.30, 0, 2.80))
def calendar():
    # lịch bloc: tấm bìa đỏ, xấp giấy dày, ghim treo
    c1, c2 = K('cal', ('#F0503F', '#D43C2E')); P = [box(.60, .022, .88, (0, -.013, 0), c1, .022), box(.50, .07, .60, (0, -.055, .05), PAPER, .012), box(.50, .078, .075, (0, -.057, .625), c2, .016)]
    P += [box(.30, .012, .10, (0, -.026, .735), SUN, .012), tube([(-.10, -.005, .87), (0, -.005, .99), (.10, -.005, .87)], .007, '#FFFFFF'), ball(.02, .02, .02, (0, -.012, .965), SUN)]
    for i in range(1, 7): P.append(box(.502, .002, .60, (0, -.088+i*.0095, .049), '#E6E1D6', 0))
    grp('calendar', P, (1.30, 0, 1.46))
def cork():
    w, h, f = 1.18, 1.10, .055; P = [box(w, .03, h, (0, -.018, 0), '#E2A971', .004)]
    P += [box(w+2*f, .06, f, (0, -.03, -f), TRIM, .014), box(w+2*f, .06, f, (0, -.03, h), TRIM, .014)]
    for s in (-1, 1): P.append(box(f, .06, h, (s*(w+f)/2, -.03, 0), TRIM, .014))
    grp('cork', P, (2.38, 0, 1.74))
def desk():
    w, d, h = 2.96, 1.02, .98; P = [box(w, d, .075, (0, 0, h-.075), OAK, .03, 4)]
    P += [box(.62, d-.12, h-.13, (w/2-.40, .01, .055), TRIM, .03)]
    for i in range(3): P += [box(.56, .03, .235, (w/2-.40, -d/2+.065, .10+i*.262), K('panel', '#EEF1FE'), .02), box(.15, .025, .024, (w/2-.40, -d/2+.045, .205+i*.262), SUN, .01)]
    for y in (-1, 1): P.append(cyl(.038, h-.07, (-w/2+.13, y*(d/2-.13), 0), OAK2, r2=.052, b=.01, seg=24))
    P.append(box(.04, d-.34, .08, (-w/2+.13, 0, h-.17), OAK2, .012))
    grp('desk', P, (-.62, -.68, 0)); return h
def tea_(X, Y, z):
    P = [lathe([(0, 0), (.058, 0), (.064, .01), (.086, .205), (.088, .21), (0, .21)], m='#E9B98C'), lathe([(.090, .205), (.094, .215), (.090, .232), (.066, .275), (.02, .288), (0, .288)], m='#FFFFFF'), cyl(.0125, .20, (.012, 0, .24), CORAL, b=.002, seg=18, rot=(0, R(9), 0))]
    P.append(lathe([(.0868, .188), (.0885, .2), (.0868, .206)], m='#FFF2DF'))
    random.seed(3)
    for i in range(20):
        a = i*2.399; zz = .018+.052*((i*7) % 11)/11; rr = .058+(.086-.064)*(zz-.01)/.195+.0005; P.append(ball(.0145, .0145, .0145, (rr*math.cos(a), rr*math.sin(a), zz), '#5B3527', u=14, v=10))
    grp('tea', P, (X+1.27, Y+.24, z))
def on_desk(z):
    X, Y = -.62, -.68
    # đèn bàn
    QL[0] = 1.5
    P = [cyl(.135, .035, (0, 0, 0), SUN, b=.015, seg=48), tube([(0, 0, .03), (-.02, .01, .26), (-.10, .03, .50)], .014, '#FFFFFF'), ball(.032, .032, .032, (-.10, .03, .50), SUN),
         tube([(-.10, .03, .50), (.04, 0, .64), (.18, -.04, .72)], .014, '#FFFFFF')]
    hd = [lathe([(.028, .104), (.050, .100), (.064, .080), (.082, .046), (.150, -.066), (.169, -.096), (.171, -.103), (.163, -.103), (.072, .046), (.05, .06), (0, .062)], m=SUN, seg=56), ball(.052, .052, .052, (0, 0, -.02), M('#FFF3CF', emit=0)), cyl(.03, .045, (0, 0, .09), '#FFFFFF', b=.01, seg=24)]
    LX, LY = X-1.20, Y+.20; grp('lamp', P, (LX, LY, z)); grp('lamphead', T(hd, (.225, -.055, .68), (R(-8), R(-24), 0)), (LX, LY, z)); piv('lamphead', LX+.18, LY-.04, z+.72); QL[0] = 1.0
    P = [tube([(0, .10, .015), (-.10, .24, .012), (-.16, .33, -.02), (-.18, .40, -.25), (-.10, .44, -.52), (-.02, .455, -.66)], .0075, '#FFFFFF'), box(.115, .018, .165, (0, .478, -.76), TRIM, .008), box(.036, .03, .05, (-.02, .458, -.71), '#E9EDFB', .008)]
    for q in (-1, 1): P.append(cyl(.006, .004, (q*.018, .470, -.645), '#8D97B8', b=0, seg=10, rot=(R(90), 0, 0)))
    grp('cable', P, (LX, LY, z))
    # máy tính xách tay
    P = [box(.66, .44, .024, (0, 0, 0), '#C9D0E4', .012), box(.58, .20, .004, (0, .075, .0225), '#8D97B8', .002), box(.17, .105, .003, (0, -.135, .0225), '#B4BCD6', .002)]
    for r in range(4): P.append(box(.555, .036, .005, (0, .150-r*.045, .0245), '#F5F7FF', .004, 1))
    grp('laptop', P, (X-.42, Y+.10, z), (0, 0, R(3)))
    P = T([box(.66, .02, .43, (0, 0, 0), '#C9D0E4', .012), box(.62, .004, .385, (0, -.0115, .024), '#1B2140', .004), cyl(.006, .003, (0, -.0125, .418), '#5B6690', b=0, seg=12, rot=(R(90), 0, 0))], (0, .215, .018), (R(-17), 0, 0))
    grp('laptoplid', P, (X-.42, Y+.10, z), (0, 0, R(3))); piv('laptoplid', X-.43, Y+.31, z+.02)
    # chậu sen đá nhỏ
    P = [lathe([(0, 0), (.045, 0), (.062, .075), (.056, .078), (.050, .06), (0, .06)], m='#FFFFFF'), cyl(.050, .006, (0, 0, .058), '#7A5747', b=0, seg=24)]
    for ring, (n, rr, t, L) in enumerate(((7, .030, 62, .052), (6, .018, 36, .048), (3, .006, 12, .040))):
        for i in range(n): a = 2*math.pi*(i+.5*ring)/n; P.append(ball(.015, .010, L/2, (rr*math.cos(a)+.018*math.sin(R(t))*math.cos(a), rr*math.sin(a)+.018*math.sin(R(t))*math.sin(a), .070+L*.40*math.cos(R(t))), ('#5CC28E', '#7FD6A6', '#A6E8C2')[ring], (0, R(t), a), u=14, v=10))
    grp('cactus', P, (X-1.28, Y-.26, z))
    # sổ điểm danh đang mở
    P = [box(.64, .44, .014, (0, 0, 0), CORAL, .012)]
    for s in (-1, 1): P.append(box(.30, .41, .026, (s*.151, 0, .010), PAPER, .010, 3, rot=(0, R(s*2.2), 0)))
    P += [tube([(.004, -.20, .034), (.012, -.27, .030), (.03, -.32, .004)], .006, SUN)]
    grp('notebook', P, (X+.36, Y-.17, z), (0, 0, R(-7)))
    P = T([cyl(.0115, .20, (0, 0, 0), BLUE, b=.003, seg=16), cyl(.0115, .03, (0, 0, .20), OAK3, r2=.002, b=0, seg=16), cyl(.012, .025, (0, 0, -.02), PINK, b=.004, seg=16)], (0, 0, .012), (R(90), 0, 0))
    grp('pencil', P, (X+.755, Y-.22, z), (0, 0, R(-24)))
    # bài kiểm tra
    P = [box(.30, .42, .004, (.03, .02, 0), '#EDF0FA', .001, 1, rot=(0, 0, R(9))), box(.30, .42, .004, (0, 0, .005), PAPER, .001, 1)]
    grp('paper', P, (X+.99, Y+.02, z+.001), (0, 0, R(-10)))
    # ly trà sữa
    QL[0] = 1.5
    if K('mug'): K('mug')(X+1.27, Y+.24, z)
    else: tea_(X, Y, z)
    QL[0] = 1.0
    # cốc bút
    P = [lathe([(0, 0), (.066, 0), (.074, .008), (.078, .155), (.070, .157), (.066, .02), (0, .02)], m=TEAL)]
    for i, (c, tx, ty, L) in enumerate(((CORAL, 9, -6, .25), (SUN, -10, 5, .27), (LILAC, 2, 12, .24), ('#FFFFFF', -4, -12, .22))):
        P += T([cyl(.0105, L, (0, 0, 0), c, b=.002, seg=14), cyl(.0105, .028, (0, 0, L), OAK3, r2=.0015, b=0, seg=14)], ((i-1.5)*.024, (i % 2-.5)*.03, .02), (R(ty), R(tx), 0))
    grp('pencup', P, (X+.02, Y+.33, z))
    # điện thoại trên giá
    P = [box(.12, .10, .012, (0, 0, 0), '#FFFFFF', .005), box(.09, .012, .11, (0, .035, .0), '#FFFFFF', .004, rot=(R(-18), 0, 0))] + T([box(.135, .013, .272, (0, 0, 0), INK, .0062), box(.121, .002, .255, (0, -.0068, .0085), '#6E8BFF', .004)], (0, .012, .018), (R(-17), 0, 0))
    grp('phone', P, (X+.72, Y+.32, z), (0, 0, R(-8)))
@fine(1.45)
def stool():
    P = [cyl(.30, .16, (0, 0, .42), CORAL, b=.07, seg=56), cyl(.27, .03, (0, 0, .40), OAK2, b=.01, seg=48)]
    for i in range(4): a = R(45+i*90); P.append(cyl(.022, .42, (.23*math.cos(a), .23*math.sin(a), 0), OAK, r2=.030, b=.006, seg=20, rot=(R(6)*math.sin(a), -R(6)*math.cos(a), 0)))
    grp('stool', P, (-.52, -1.60, .035))
def bits():
    # sọt giấy dưới bàn, hai viên giấy vo, đôi dép, ổ khoá cửa sổ, công tắc
    P = [lathe([(0, 0), (.120, 0), (.128, .01), (.165, .315), (.172, .325), (.160, .325), (.120, .03), (0, .03)], m=MINT)]; random.seed(5)
    def crump(q, x, y, z):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=q)
        for v in bm.verts: v.co *= random.uniform(.80, 1.10)
        return fin(bm, '#FFFDF8', (x, y, z), (random.random()*3, random.random()*3, 0), False)
    P += [crump(.062, -.05, .02, .28), crump(.058, .055, -.02, .30), crump(.055, .0, .06, .335)]; grp('basket', P, (-1.22, -.46, .001)); grp('paperball', [crump(.050, 0, 0, .046)], (-.93, -.78, .001))
    P = []
    for q, (x, y, a) in enumerate(((-.02, 0, 8), (.17, -.045, -14))): P += T([box(.105, .27, .026, (0, 0, 0), '#FFFFFF', .012, 4), box(.098, .26, .010, (0, 0, .024), K('slipper', PINK), .004), tube([(-.052, -.035, .022), (-.040, -.055, .070), (.040, -.055, .070), (.052, -.035, .022)], .017, K('slipper', PINK)), ball(.017, .013, .013, (0, -.060, .082), SUN)], (x, y, 0), (0, 0, R(a)))
    grp('slippers', P, (.17, -1.24, .0385))
    grp('switch', [box(.085, .012, .125, (0, -.006, 0), TRIM, .006), box(.038, .012, .058, (0, -.013, .034), '#EEF1FE', .006, rot=(R(-7), 0, 0))], (.93, 0, 1.30))
def cabinet():
    w, d, h = 1.30, .56, .80; P = [box(w, d, h-.12, (0, 0, .12), TRIM, .03), box(w+.05, d+.04, .05, (0, 0, h), OAK, .02)]
    for i in range(2):
        for s in (-1, 1): P += [box(w/2-.055, .03, .285, (s*(w/4-.006), -d/2, .165+i*.315), K('drawers', ('#FFD9CF', '#EEF1FE'))[(i+(s > 0)) % 2], .02), ball(.024, .024, .024, (s*(w/4), -d/2-.03, .31+i*.315), OAK2)]
    for sx in (-1, 1): P += [cyl(.022, .13, (sx*(w/2-.12), sy*(d/2-.10), 0), OAK2, r2=.030, b=.004, seg=18) for sy in (-1, 1)]
    grp('cabinet', P, (2.38, -.33, 0)); return h+.05
@fine(1.45)
def piggy(z):
    P = [ball(.285, .215, .205, (0, 0, .255), M(PINK, .28, coat=.6)), cyl(.082, .085, (-.245, 0, .262), M('#FF86A3', .3, coat=.5), b=.03, seg=36, rot=(0, R(-90), 0))]
    for s in (-1, 1):
        P += [ball(.013, .011, .020, (-.330, s*.030, .266), '#C44A69'), ball(.0165, .0165, .0205, (-.196, s*.138, .330), INK), ball(.005, .005, .006, (-.206, s*.149, .337), '#FFFFFF')]
        P.append(cyl(.068, .105, (-.115, s*.118, .398), M('#FF86A3', .3), r2=.024, b=.022, seg=32, rot=(R(s*-34), R(-26), 0)))
        for x in (-.135, .135): P.append(cyl(.050, .12, (x, s*.105, 0), M('#FF86A3', .3), r2=.062, b=.018, seg=28))
    P.append(tube([(.272, 0, .30), (.325, .02, .335), (.335, -.03, .372), (.300, -.02, .390), (.318, .022, .405)], .0125, '#FF86A3'))
    P.append(box(.15, .036, .012, (.02, 0, .4525), '#B84863', .005))
    for q in (-1, 1): P.append(ball(.030, .012, .018, (-.205, q*.185, .245), '#FF7E9C'))
    grp('piggy', P, (2.24, -.35, z), (0, 0, R(17)))
    grp('coin', [cyl(.066, .016, (0, .008, 0), M('#FFC93C', .25, coat=.5), b=.005, seg=40, rot=(R(90), 0, 0)), cyl(.046, .019, (0, .0095, 0), M('#FFD769', .25, coat=.5), b=.003, seg=36, rot=(R(90), 0, 0))], (2.24+.02*math.cos(R(17)), -.35+.02*math.sin(R(17)), z+.505), (0, 0, R(17)))
    P = [lathe([(0, 0), (.046, 0), (.066, .018), (.078, .062), (.066, .118), (.040, .165), (.034, .190), (.042, .215)], m='#BFD0FF', soft=4, seg=52), lathe([(.042, .215), (.036, .218), (.028, .19), (.024, .15)], m='#A9BEF7', seg=52)]
    for i, (c, a, t, L) in enumerate(((CORAL, 20, 14, .30), ('#FFFFFF', 150, 16, .26), (SUN, 265, 12, .33))):
        ax, ay = math.cos(R(a)), math.sin(R(a)); tx, ty, tz = math.sin(R(t))*ax*L, math.sin(R(t))*ay*L, .18+L; P.append(tube([(0, 0, .17), (tx*.4, ty*.4, .17+L*.5), (tx, ty, tz)], .0055, LEAF2))
        for k in range(7): b = R(k*51.4); P.append(ball(.030, .017, .011, (tx+.034*math.cos(b), ty+.034*math.sin(b), tz+.004), c, rot=(0, R(-18), b), u=14, v=10))
        P.append(ball(.019, .019, .014, (tx, ty, tz+.008), '#FFE9A8' if c != SUN else '#C98B3B', u=16, v=10))
    grp('vase', P, (WX+.60, -.105, WZ-.08))
    # giá kẹp phiếu học phí: đế gỗ, tờ phiếu cứng hơi ngả ra sau, kẹp giấy
    sx, sy = 2.80, -.36; P = [box(.26, .115, .034, (0, 0, 0), OAK2, .012), box(.20, .016, .008, (0, .004, .034), '#B77C46', .002)]; grp('slipbase', P, (sx, sy, z), (0, 0, R(-9)))
    Q = T([box(.36, .008, .50, (0, 0, 0), PAPER, .003, 1), box(.075, .024, .055, (0, 0, .468), CORAL, .008), tube([(-.022, .013, .520), (-.022, .020, .565), (.022, .020, .565), (.022, .013, .520)], .0042, '#C9D0E4')], (0, .004, .030), (R(-9), 0, 0)); grp('slip', Q, (sx, sy, z), (0, 0, R(-9))); piv('slip', sx, sy, z+.03)
BOOK = []
LAMP = (-1.60, -.545, 1.60)
SH = dict(x=3.66, w=1.10, d=.44, h=2.36)
@fine(1.45)
def backpack():
    B1, B2 = '#4F7DF3', '#3A62D0'; P = [box(.44, .25, .52, (0, 0, 0), B1, .105, 6), box(.34, .10, .25, (0, -.135, .05), B2, .045, 5), box(.345, .055, .045, (0, -.165, .225), SUN, .015), box(.445, .255, .03, (0, 0, .335), B2, .012)]
    P += [tube([(-.075, .02, .50), (-.06, .02, .585), (.06, .02, .585), (.075, .02, .50)], .015, B2), ball(.036, .012, .036, (.115, -.128, .415), CORAL), box(.05, .02, .075, (-.225, 0, .10), B2, .01)]
    for s in (-1, 1): P.append(tube([(s*.13, .12, .48), (s*.19, .20, .40), (s*.20, .19, .16), (s*.14, .12, .05)], .020, B2))
    grp('backpack', P, (1.37, -.30, 0), (R(-7), 0, R(-9)))
FAIRY = []
def fairy():
    # dây đèn: ba nhịp võng, bóng nhỏ tròn
    P, x0, x1, n = [], .86, 4.30, 3; pts = []
    for k in range(n):
        a = x0+(x1-x0)*k/n; b = x0+(x1-x0)*(k+1)/n
        for i in range(12): t = i/12; pts.append((a+(b-a)*t, -.045, 3.40-.20*math.sin(math.pi*t)))
        P.append(ball(.018, .018, .018, (a, -.03, 3.41), SUN))
    pts.append((x1, -.045, 3.40)); P.append(tube(pts, .0055, K('wire', '#7C88B8'), res=2)); Q = []
    for i in range(16):
        t = (i+.5)/16; f = t*n; u = f-int(f); x = x0+(x1-x0)*t; z = 3.40-.20*math.sin(math.pi*u)-.045; FAIRY.append((x, -.05, z))
        P.append(cyl(.011, .026, (x, -.05, z+.018), K('wire', '#7C88B8'), b=.003, seg=12)); Q.append(ball(.026, .026, .031, (x, -.05, z), '#FFF4DA', u=16, v=12))
    grp('wire', P); grp('bulbs', Q)
def shelf():
    x, w, d, h = SH['x'], SH['w'], SH['d'], SH['h']; t = .05; P = [box(w, .025, h-.06, (0, d/2-.0125, .04), K('shelfback', '#F6DDBE'), .004)]
    for s in (-1, 1): P.append(box(t, d, h, (s*(w/2-t/2), 0, 0), OAK, .016))
    SH['z'] = [.10, .66, 1.20, 1.76, h-t]
    for z in SH['z']: P.append(box(w-t, d-.01, t, (0, 0, z), OAK, .012))
    grp('shelf', P, (x, -d/2-.01, 0)); y = -d/2-.03
    # sổ lớp: tối đa 10 cuốn, màu do web tô theo màu lớp
    random.seed(11); z = SH['z'][2]+t; bx = x-w/2+t+.018; zs = [.40, .37, .42, .385, .405, .36, .415, .39, .375, .40]; ws = [.082, .092, .078, .088, .096, .080, .086, .092, .078, .086]
    for i in range(10):
        q = [box(ws[i], .29, zs[i], (0, 0, 0), '#FFFFFF', .011, 3)]; grp('book%d' % i, q, (bx+ws[i]/2, y-.015, z)); BOOK.append((bx+ws[i]/2, y-.015, z, ws[i], zs[i])); bx += ws[i]+.0045
    # bìa hồ sơ giáo án
    z = SH['z'][3]+t; bx = x-w/2+t+.03
    for i, c in enumerate(K('binders', ('#5B8CFF', '#FF8A70', '#35C08B', '#FFC94A', '#A48BFF'))):
        P = [box(.115, .31, .40, (0, 0, 0), c, .016), box(.075, .004, .15, (0, -.156, .19), '#FFFFFF', .004), cyl(.021, .006, (0, -.153, .085), '#FFFFFF', b=.001, seg=80, rot=(R(90), 0, 0))]
        if i == 4: T(P, (.052, 0, .012), (0, R(-13), 0))
        for p in P: p.location.x += i*.1215
        if not i: Q = []
        Q += P
    grp('binders', Q, (bx+.06, y, z))
    P = [lathe([(0, 0), (.075, 0), (.08, .012), (.026, .035), (.016, .09), (.05, .12), (.105, .18), (.112, .29), (.106, .29), (.09, .19), (0, .15)], m=M('#FFC93C', .22, coat=.6))]
    for s in (-1, 1): P.append(tube([(s*.10, 0, .26), (s*.17, 0, .25), (s*.155, 0, .17), (s*.075, 0, .15)], .011, M('#FFC93C', .22, coat=.6)))
    grp('cup', P, (x+w/2-.22, y, z))
    # ngăn dưới: giỏ và hộp
    z = SH['z'][1]+t; q1, q2, q3, q4 = K('boxes', ('#BFD0FF', '#9DB2F2', '#FFD9CF', '#FFF1C7')); P = [box(.46, .33, .27, (-.25, 0, 0), q1, .04), box(.46, .335, .05, (-.25, 0, .235), q2, .016), box(.14, .012, .05, (-.25, -.168, .12), '#FFFFFF', .008), box(.42, .33, .20, (.26, 0, 0), q3, .03), box(.36, .28, .13, (.25, 0, .205), q4, .024), box(.12, .012, .045, (.26, -.168, .075), '#FFFFFF', .008)]
    grp('boxes', P, (x, y, z)); z = SH['z'][0]+t
    q1, q2, q3, q4 = K('bigbooks', ('#FF9FB6', '#FFFFFF', '#8FE0BE', '#FFE08A')); P = [box(.94, .32, .10, (0, 0, 0), q1, .02), box(.86, .30, .075, (-.03, .01, .105), q2, .02), box(.90, .31, .09, (.01, 0, .185), q3, .02), box(.62, .27, .07, (-.10, .01, .28), q4, .02)]
    grp('bigbooks', P, (x, y, z))
    globe(x-.27, y, h); cap(x+.25, y, h)
def earth(c, tilt, lon0):
    """vật liệu quả địa cầu: đọc land.png theo kinh vĩ độ"""
    m = bpy.data.materials.new('earth'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .34; b.inputs['Coat Weight'].default_value = .5; b.inputs['Coat Roughness'].default_value = .12
    v = N.new('ShaderNodeVectorMath'); v.operation = 'SUBTRACT'; L(N.new('ShaderNodeNewGeometry').outputs['Position'], v.inputs[0]); v.inputs[1].default_value = c
    a = R(lon0); inv = tilt.transposed(); S_ = Matrix(((0, -1, 0), (-1, 0, 0), (0, 0, 1))); A = Matrix(((math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1))) @ S_ @ inv; xyz = N.new('ShaderNodeCombineXYZ')
    for k in range(3): d = N.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; L(v.outputs[0], d.inputs[0]); d.inputs[1].default_value = A[k]; L(d.outputs['Value'], xyz.inputs[k])
    e = N.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'land.png'), check_existing=True); e.image.colorspace_settings.name = 'Non-Color'; L(xyz.outputs[0], e.inputs[0])
    def mix(f, x, y): n = N.new('ShaderNodeMix'); n.data_type = 'RGBA'; L(f, n.inputs[0]); [L(q, n.inputs[k]) if not isinstance(q, str) else setattr(n.inputs[k], 'default_value', lin(q)) for k, q in ((6, x), (7, y))]; return n.outputs[2]
    def spot(la, lo, rx, soft):          # đốm tròn mềm quanh một toạ độ
        p = Vector((math.cos(R(la))*math.cos(R(lo)), -math.cos(R(la))*math.sin(R(lo)), math.sin(R(la)))); d = N.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; n = N.new('ShaderNodeVectorMath'); n.operation = 'NORMALIZE'; L(xyz.outputs[0], n.inputs[0]); L(n.outputs[0], d.inputs[0]); d.inputs[1].default_value = p
        q = N.new('ShaderNodeMapRange'); q.interpolation_type = 'SMOOTHSTEP'; L(d.outputs['Value'], q.inputs['Value']); q.inputs['From Min'].default_value = math.cos(R(rx+soft)); q.inputs['From Max'].default_value = math.cos(R(max(rx-soft, 0))); return q.outputs['Result']
    land = '#43C481'; col = None
    for la, lo, rx, soft in ((23, 3, 13, 6), (22, 24, 12, 6), (23, 47, 9, 5), (42, 98, 11, 6), (-25, 133, 12, 6), (33, -110, 7, 5), (31, 62, 7, 5)): col = mix(spot(la, lo, rx, soft), col or land, '#F4D58E')
    for la, lo, rx, soft in ((90, 0, 13, 3), (-90, 0, 24, 3), (74, -42, 11, 4)): col = mix(spot(la, lo, rx, soft), col, '#FFFFFF')
    sea = mix(spot(90, 0, 11, 2), '#3E95FF', '#EAF5FF'); L(mix(e.outputs[0], sea, col), b.inputs['Base Color']); return m
@fine(1.8)
def globe(x, y, z):
    c, rr, lon0 = Vector((x, y, z+.272)), .168, 106; tilt = Euler((0, R(-23.5), 0)).to_matrix()
    def on(la, lo, q=1.0): a, b = R(la), R(lo-lon0); return c+tilt @ (Vector((math.cos(a)*math.sin(b), -math.cos(a)*math.cos(b), math.sin(a)))*rr*q)
    m = earth(c, tilt, lon0)
    P = [ball(rr, rr, rr, tuple(c), m, u=60, v=38)]; v = on(15, 107, 1.0); d = (v-c).normalized(); pin = [ball(.0125, .0125, .0125, tuple(v+d*.026), '#F0402F'), tube([tuple(v), tuple(v+d*.024)], .0022, '#FFFFFF')]
    grp('globeball', P+pin, wn=False); piv('globeball', *c)
    arc_ = [tuple(c+tilt @ (Vector((math.sin(R(a)), 0, math.cos(R(a))))*(rr+.030))) for a in range(0, 181, 10)]
    P = [cyl(.108, .024, (x, y, z), OAK2, b=.010, seg=56), cyl(.074, .014, (x, y, z+.024), OAK, b=.006, seg=48), tube(arc_, .0095, SUN), cyl(.013, .064, (x, y, z+.034), SUN, b=.003, seg=24)]
    for q in (90, -90): P.append(ball(.0135, .0135, .0135, tuple(on(q, 0, 1+.030/rr)), SUN))
    grp('globe', P, wn=False)
@fine(1.7)
def cap(x, y, z):
    N, N2 = K('cap', ('#4757C8', '#3543A4')); P = [lathe([(0, 0), (.120, 0), (.131, .008), (.127, .098), (0, .098)], m=N2, seg=60), box(.41, .41, .022, (0, 0, .098), N, .008, 4, rot=(0, 0, R(45))), cyl(.0175, .010, (0, 0, .120), SUN, b=.004, seg=30)]
    P += [tube([(0, 0, .1285), (.055, -.052, .1255), (.110, -.106, .1250), (.143, -.139, .1250), (.1555, -.1515, .117), (.158, -.154, .070), (.157, -.153, .030)], .0048, SUN), cyl(.0145, .012, (.157, -.153, .018), SUN, b=.004, seg=20), cyl(.017, .050, (.157, -.153, -.030), '#FFB400', r2=.0125, b=.004, seg=20)]
    grp('cap', P, (x, y, z), (0, 0, R(-12)))
# ------------------------------------------------------------------ đồ trang trí theo dịp lễ
FEST = {}          # tên dịp -> dict(build=hàm, hide=[món tạm cất], follow={món: món mẹ})
def balloon_text(ch, size, m, depth=.10):
    """chữ/số bóng bay: phồng tròn như bơm hơi"""
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = ch; cu.size = size; cu.extrude = depth*size*.5; cu.bevel_depth = .045*size; cu.bevel_resolution = 3; cu.align_x = 'CENTER'
    f = '/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf'; cu.font = bpy.data.fonts.load(f, check_existing=True)
    t = bpy.data.objects.new('t', cu); C.collection.objects.link(t); me = bpy.data.meshes.new_from_object(t.evaluated_get(C.evaluated_depsgraph_get())); bpy.data.objects.remove(t)
    o = bpy.data.objects.new('p', me); C.collection.objects.link(o)
    a = o.modifiers.new('r', 'REMESH'); a.mode = 'VOXEL'; a.voxel_size = .024*size; b = o.modifiers.new('s', 'SMOOTH'); b.factor = .9; b.iterations = 16
    d = o.modifiers.new('d', 'DECIMATE'); d.ratio = .24; C.view_layer.update()
    m2 = bpy.data.meshes.new_from_object(o.evaluated_get(C.evaluated_depsgraph_get())); bpy.data.objects.remove(o, do_unlink=True)
    for p in m2.polygons: p.use_smooth = True
    m2.materials.clear(); m2.materials.append(m); q = bpy.data.objects.new('p', m2); C.collection.objects.link(q); q.rotation_euler = (R(90), 0, 0); C.view_layer.update()
    zs = [(q.matrix_world @ v.co).z for v in m2.vertices]; q.location.z = -min(zs); return q
@fine(1.7)
def hat(h, rad, c1, c2, at, rot):
    """mũ tiệc: nón giấy sọc, chỏm bông; at = tâm vành nón (toạ độ phòng)"""
    m = Matrix.Translation(at) @ Euler(rot).to_matrix().to_4x4(); up = (m.to_3x3() @ Vector((0, 0, 1))).normalized(); st = [tuple(Vector(at)+up*h*k) for k in (.10, .40, .70)]
    q = paint(c1, [(c2, [('e', p, (9 if abs(up.x) > 2 else rad*3, rad*3, h*.062), .10) for p in st])], .55); o = lathe([(rad*1.06, -.004), (rad*1.06, .003), (rad*.985, .012), (.007, h)], m=q, seg=56); o.matrix_world = m
    b = ball(rad*.34, rad*.34, rad*.34, (0, 0, h), '#FFFFFF'); b.matrix_world = m @ b.matrix_basis; return [o, b]
@fine(1.2)
def gift(w, h, c1, c2, bow=1):
    P = [box(w, w, h*.76, (0, 0, 0), c1, .016), box(w*1.07, w*1.07, h*.24, (0, 0, h*.76), c1, .016), box(w*.18, w*1.085, h*1.004, (0, 0, 0), c2, .004), box(w*1.085, w*.18, h*1.004, (0, 0, 0), c2, .004)]
    if not bow: return P
    # nơ: hai vòng ruy băng dẹt có lỗ thật, nút thắt giữa, hai đuôi xoè
    for q in (-1, 1):
        lp = tube([(q*w*(.25+.235*math.cos(k*math.pi/5)), 0, h+w*(.135+.125*math.sin(k*math.pi/5)+.035*math.cos(k*math.pi/5))) for k in range(10)], .030*w/.25, c2, cyclic=True, res=14); lp.scale = (1, 1.75, 1); lp.rotation_euler = (0, 0, R(q*9)); P.append(lp)
        P.append(tube([(q*.02*w, -.03*w, h+.05*w), (q*.17*w, -.15*w, h+.055*w), (q*.30*w, -.30*w, h+.018*w)], .024*w/.25, c2, taper=[.8, 1.1, 1.0]))
    P.append(ball(.092*w, .125*w, .092*w, (0, 0, h+.085*w), c2)); return P
# ---------------- Noel: cây thông cạnh chú mèo, dây thông trên bảng, vòng nguyệt quế quanh đồng hồ, tất treo dưới máng phấn
RED, GREEN, CREAM, GOLD = '#E0332B', '#12875A', '#FFF6E6', '#FFC02E'; PINE = ('#1B7D50', '#238F5D', '#2FA56D')
GLOW = []                                       # chỗ có bóng đèn của dịp lễ: web chấm quầng sáng nhấp nháy ở đó [x, y, z, màu, cỡ]
def glow(x, y, z, c, k=.17): GLOW.append((x, y, z, c, k))
def bulb_(P, x, y, z, c, k=.0155): P.append(ball(k, k, k*1.2, (x, y, z), M(c, .4, emit=.50), u=18, v=11)); glow(x, y, z, c)
def along(pts, t):
    k = min(int(t*(len(pts)-1)), len(pts)-2); u = t*(len(pts)-1)-k; a, b = Vector(pts[k]), Vector(pts[k+1]); return a.lerp(b, u), (b-a).normalized()
def fir(pts, n, rr=.056, L=.088, lobes=7, seed=1, cols=PINE):
    """dây cành thông cùng kiểu với cây thông: nhiều váy lá răng cưa lồng nhau dọc theo một đường"""
    random.seed(seed); G = [bmesh.new() for _ in cols]; S = lobes*2
    for i in range(n):
        p, d = along(pts, i/(n-1)); u = d.orthogonal().normalized(); v = d.cross(u); a0 = random.random()*6.283; k = rr*random.uniform(.90, 1.10); bm = G[i % len(cols)]; rows = []
        for t, back, dr in ((.14, .60, 0), (.60, .20, .02), (1.0, -.30, .20), (.93, -.34, .20), (.42, .02, .04)):
            rows.append([bm.verts.new(p+d*L*(back-(dr if j % 2 == 0 else 0))+(u*math.cos(a0+2*math.pi*j/S)+v*math.sin(a0+2*math.pi*j/S))*k*t*(1 if j % 2 == 0 else 1-.30*t)) for j in range(S)])
        for a, b in zip(rows, rows[1:]):
            for j in range(S): bm.faces.new((a[j], a[(j+1) % S], b[(j+1) % S], b[j]))
        bm.faces.new(rows[0]); bm.faces.new(rows[-1][::-1])
    return [fin(b, c) for b, c in zip(G, cols)]
def bow(k, c, loc, rot=(0, 0, 0), tail=1.0):
    """nơ ruy băng hướng ra trước (mặt nơ nhìn về -y)"""
    P = []
    for q in (-1, 1):
        lp = tube([(q*k*(.25+.235*math.cos(a*math.pi/5)), -k*.04*math.sin(a*math.pi/5), k*(.02+.125*math.sin(a*math.pi/5)+.035*math.cos(a*math.pi/5))) for a in range(10)], .034*k/.25*.25*4, c, cyclic=True, res=14); lp.scale = (1, 1.7, 1); P.append(lp)
        L = .50*k*tail; P.append(ext([(-.050*k, 0), (.050*k, 0), (.092*k, -L), (.004*k, -L*.84), (-.080*k, -L)], .034*k, c, (q*.045*k, -.030*k, 0), (0, R(q*-21), 0), b=.010*k))
    P.append(ball(.095*k, .11*k, .090*k, (0, -.045*k, .02*k), c, u=36, v=22)); return T(P, loc, rot)
def tier(z0, z1, rr, n, m, wave=.055, ph=0):
    """một tầng tán thông: nón mềm, viền lượn sóng, mép dày có độ xoè"""
    bm = bmesh.new(); seg = n*6; h = z1-z0; prof = [(.02, 1.0), (.16, .84), (.40, .56), (.68, .28), (.90, .09), (1.0, .0), (.985, -.045), (.90, -.035), (.45, .10), (.05, .16)]; rings = []
    for t, z in prof:
        row = []
        for i in range(seg):
            a = 2*math.pi*i/seg; w = math.cos(n*a+ph); k = max(0, (t-.35)/.65)**1.6; q = rr*t*(1+wave*w*k); row.append(bm.verts.new((q*math.cos(a), q*math.sin(a), z0+h*z-h*.10*w*k)))
        rings.append(row)
    for a, b in zip(rings, rings[1:]):
        for i in range(seg): j = (i+1) % seg; bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(rings[0]); bm.faces.new(rings[-1][::-1]); return fin(bm, m)
def star(rr, h, m, loc=(0, 0, 0), rot=(0, 0, 0), k=.44, b=None):
    pts = [((rr if i % 2 == 0 else rr*k)*math.sin(i*math.pi/5), (rr if i % 2 == 0 else rr*k)*math.cos(i*math.pi/5)) for i in range(10)]; return ext(pts, h, m, loc, rot, b=rr*.10 if b is None else b)
@fine(1.4)
def santa(at, rot, q, h, side=1):
    """mũ Noel: thân nhung đỏ ngả về một bên, viền lông xù, quả bông"""
    m = Matrix.Translation(at) @ Euler(rot).to_matrix().to_4x4(); pts = [(0, 0, -.004), (0, 0, h*.34), (side*q*.12, 0, h*.66), (side*q*.62, 0, h*.93), (side*q*1.28, -.004, h*.90), (side*q*1.72, -.008, h*.60)]
    P = [tube(pts, q, RED, taper=[1.0, .93, .72, .46, .27, .16], res=22), tube([(q*1.03*math.cos(a*math.pi/7), q*1.03*math.sin(a*math.pi/7), 0) for a in range(14)], q*.30, '#FFFFFF', cyclic=True, res=8), ball(q*.40, q*.40, q*.40, pts[-1], '#FFFFFF')]
    for o in P: o.matrix_world = m @ o.matrix_basis
    return P
@fine(1.6)
def sock(c, c2, art, loc, rot):
    """chiếc tất: thân phồng, viền lông; mũi, gót và sọc tô thẳng lên vải nên đường viền luôn sạch"""
    B = [(-.050, 0), (.050, 0), (.052, -.075), (.054, -.125), (.078, -.150), (.118, -.162), (.142, -.192), (.128, -.226), (.090, -.240), (.030, -.240), (-.020, -.236), (-.050, -.212), (-.058, -.170), (-.054, -.090)]
    n = len(B); pts = []; mx = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4(); at = lambda x, z: tuple(mx @ Vector((x, 0, z)))
    for i in range(n):
        a, b, d, e = (Vector(B[(i+k) % n]) for k in (-1, 0, 1, 2))
        for t in (0, .34, .67): v = .5*((2*b)+(-a+d)*t+(2*a-5*b+4*d-e)*t*t+(-a+3*b-3*d+e)*t*t*t); pts.append((v.x, v.y))
    L = [(c2, [('e', at(.132, -.204), (.050, .2, .050), .035), ('e', at(-.046, -.218), (.046, .2, .046), .035)])]
    if art == 'stripe': L.insert(0, (RED, [('b', 'X', 1000*at(0, z)[2]+at(0, z)[0], 13.5, 1000, -9) for z in (-.078, -.106, -.134)]))
    P = [ext(pts, .054, paint(c, L, .8), (0, -.027, 0), b=.022), box(.130, .078, .060, (0, 0, -.036), '#FFFFFF', .028, 5), tube([(-.040, 0, .018), (-.046, 0, .046), (-.034, 0, .046), (-.034, 0, .018)], .0045, c2)]
    if art == 'star': P.append(star(.027, .010, GOLD, (0, -.036, -.094), b=.002))
    elif art == 'dots': P += [ball(.0098, .0055, .0098, (x, -.0275, z), '#FFFFFF', u=26, v=16) for x, z in ((-.022, -.068), (.016, -.084), (-.022, -.108), (.020, -.126), (-.018, -.152), (.036, -.172), (.070, -.186))]
    for o in P: o.matrix_world = mx @ o.matrix_basis
    return P
def cane(H, q, loc, rot, n=15):
    """kẹo gậy: khúc đỏ khúc trắng nối nhau"""
    A = [(0, 0, H*k/8) for k in range(9)]+[(H*.15*(1-math.cos(R(a))), 0, H+H*.15*math.sin(R(a))) for a in range(20, 200, 20)]; P = []
    for i in range(n): P.append(tube([tuple(along(A, min(1, (i+u)/n))[0]) for u in (0, .34, .67, 1.0)], q, RED if i % 2 == 0 else '#FFFFFF', res=6))
    return T(P, loc, rot)
@fine(1.5)
def ginger(k, loc, rot):
    """bánh gừng hình người, viền đường trắng"""
    c = '#C98246'; P = [cyl(.030, .012, (0, 0, 0), c, b=.004, seg=60), box(.046, .056, .012, (0, -.050, 0), c, .010)]; P[0].location = (0, .010, 0)
    for q in (-1, 1): P += [tube([(q*.014, -.030, .006), (q*.050, -.018, .006)], .0125, c), tube([(q*.012, -.070, .006), (q*.026, -.108, .006)], .0135, c), ball(.0125, .0125, .0060, (q*.050, -.018, .006), c), ball(.0135, .0135, .0065, (q*.026, -.108, .006), c), ball(.0032, .0032, .0022, (q*.010, .016, .0125), INK, u=12, v=8), tube([(q*.046, -.029, .0135), (q*.050, -.018, .0165), (q*.050, -.006, .0135)], .0020, '#FFFFFF'), tube([(q*.017, -.103, .0140), (q*.026, -.100, .0175), (q*.036, -.105, .0140)], .0020, '#FFFFFF')]
    P += [tube([(-.011, .003, .0130), (0, -.002, .0135), (.011, .003, .0130)], .0020, '#FFFFFF')]+[ball(.0042, .0042, .0030, (0, y, .0125), RED if i else GREEN, u=12, v=8) for i, y in enumerate((-.036, -.052, -.068))]
    return T(P, loc, rot, k)
def deer(x, nose):
    B, B2 = '#A66A3C', '#6E4425'; P = [ball(.054, .024, .030, (0, 0, .078), B), tube([(.036, 0, .084), (.056, 0, .112), (.066, 0, .134)], .0150, B, taper=[1.2, .95, .9]), ball(.029, .016, .0175, (.080, 0, .139), B), ball(.0095, .0095, .0095, (.110, 0, .139), M(nose, .4, emit=1.3) if nose == '#FF2A1A' else nose, u=14, v=10), ball(.014, .010, .014, (-.056, 0, .092), CREAM)]
    for q in (-1, 1): P += [tube([(.034, q*.012, .062), (.062, q*.012, .044), (.090, q*.012, .056)], .0068, B2, taper=[1.3, 1, .9]), tube([(-.036, q*.012, .062), (-.066, q*.012, .040), (-.098, q*.012, .038)], .0068, B2, taper=[1.5, 1, .9]), tube([(.064, q*.008, .150), (.052, q*.020, .176), (.060, q*.026, .204)], .0046, B2), tube([(.054, q*.019, .174), (.036, q*.024, .186)], .0040, B2)]
    return T(P, (x, 0, 0))
@fine(1.45)
def poinsettia(at):
    """chậu hoa trạng nguyên: hoa của mùa Noel, tên lại đúng nghề dạy học. Đứng thay chỗ chậu lá thường ngày"""
    P = [lathe([(0, 0), (.160, 0), (.180, .012), (.189, .05), (.236, .385), (.250, .400), (.252, .428), (.240, .436), (.226, .430), (.215, .37), (0, .36)], m='#FFFFFF', seg=56), lathe([(.2155, .235), (.2215, .240), (.2330, .318), (.2290, .324)], m=GOLD, seg=56), cyl(.20, .02, (0, 0, .355), '#7A5747', b=0)]; random.seed(21)
    for x, y, z, k in ((.02, .03, .88, 1.0), (-.19, -.04, .74, .88), (.20, -.03, .75, .90), (.03, -.20, .70, .92)):
        a0 = random.random()*6.28; P.append(tube([(x*.2, y*.2, .35), (x*.7, y*.7, (.35+z)/2), (x, y, z)], .011, '#5E8F4E'))
        for i in range(5): a = a0+i*1.2566+.4; P.append(leaf(.215*k, .080*k, (x, y, z-.050), (R(4), 0, a), ('#1B7D50', '#238F5D')[i % 2], .55))
        for q, (n, L, w, up, c) in enumerate(((7, .190, .066, 20, '#D92A24'), (6, .130, .054, 40, '#F0463A'))):
            for i in range(n): P.append(leaf(L*k, w*k, (x, y, z+.006*q), (R(up), 0, a0+i*6.2832/n+q*.5), c, .45))
        for i in range(5): a = a0+i*1.2566; P.append(ball(.0125, .0125, .0125, (x+.019*math.cos(a), y+.019*math.sin(a), z+.024), '#FFD23F', u=24, v=14))
    grp('flower', P, at)
# ---------------- Noel ấm cúng: phòng khoác áo đỏ rượu, lò sưởi thay tủ thấp, nến khắp phòng, mèo nằm sưởi lưng
FLAME, FIRE, STEAM, DISCO, FIZZ = [], [], [], [], []   # (quả cầu gương [x, y, z, r], bọt nước ngọt)
# chỗ web vẽ lửa nến [x, y, z đỉnh bấc, cỡ, tên món], lửa lò [x, y, z, rộng, cao], hơi nóng [x, y, z]
WAX, WINE, HOLLY, BRASS, WALNUT = '#FFF0D6', '#B3222B', '#1E6A4E', '#F2B33A', '#8A5230'
def brass(): return M(BRASS, .24, coat=.6)
@fine(1.35)
def candle(at, r, h, c=WAX, hold='', k=1.0, who='candle'):
    """cây nến: thân sáp hơi trũng ở miệng, vài giọt chảy, bấc cháy sém. Lửa và quầng sáng do web vẽ"""
    x, y, z = at; P = []; z0 = 0
    if hold == 'dish':                                                          # đế đồng có quai
        P += [lathe([(0, 0), (r*1.95, 0), (r*2.30, .010), (r*2.36, .020), (r*2.18, .020), (r*1.80, .009), (r*1.24, .009), (r*1.24, .030), (r*1.10, .032), (r*1.06, .010), (0, .010)], (x, y, z), brass(), 56), tube([(x+r*2.2, y, z+.014), (x+r*3.0, y, z+.010), (x+r*3.25, y, z+.030), (x+r*2.7, y, z+.042), (x+r*2.15, y, z+.022)], .0042, brass())]; z0 = .010
    elif hold == 'stick':                                                       # chân nến cao
        P += [lathe([(0, 0), (.046, 0), (.050, .006), (.040, .014), (.016, .022), (.011, .040), (.018, .052), (.010, .064), (.009, .096), (.017, .106), (.030, .114), (.031, .121), (r*1.2, .121), (r*1.2, .142), (r*1.04, .142), (r*1.04, .118), (0, .118)], (x, y, z), brass(), 52)]; z0 = .118
    elif hold == 'jar':                                                         # cốc thuỷ tinh đỏ, ánh nến hắt qua thành cốc
        P += [lathe([(0, 0), (r*1.20, 0), (r*1.36, .010), (r*1.42, h+.030), (r*1.36, h+.034), (r*1.30, h+.030), (r*1.24, h*.80), (0, h*.80)], (x, y, z), M('#D92B2B', .12, emit=.30, coat=.9), 56)]; z0 = .008
    b = z+z0; e = .034 if h > .06 else h*.45                                   # đoạn sáp trên cùng trong hơn, ăn ánh lửa nên tự hửng lên
    P += [lathe([(0, 0), (r*.985, 0), (r, .004), (r, h-e)], (x, y, b), M(c, .5), 52), lathe([(r, h-e), (r, h-e*.5)], (x, y, b), M(c, .5, emit=.10), 52), lathe([(r, h-e*.5), (r*.995, h-.010), (r*.95, h-.002), (r*.84, h), (r*.66, h-.007), (r*.30, h-.011), (0, h-.0115)], (x, y, b), M(c, .45, emit=.17), 52)]
    random.seed(int(x*977+y*331)); 
    for i in range(3):
        a = random.uniform(-2.7, -.4); L = random.uniform(.22, .48)*h; rr = r*1.0; P.append(tube([(x+rr*.90*math.cos(a), y+rr*.90*math.sin(a), b+h-.003), (x+rr*1.02*math.cos(a), y+rr*1.02*math.sin(a), b+h-.014), (x+rr*1.01*math.cos(a), y+rr*1.01*math.sin(a), b+h-L)], r*.12, M(c, .5, emit=.06), taper=[.9, 1.0, 1.35]))
    P.append(tube([(x, y, b+h-.013), (x+.0008, y, b+h+.006), (x+.0030, y, b+h+.0135)], .0021, '#2A1A14')); FLAME.append((x+.0022, y, b+h+.010, k, who)); return P
def brickwork(x0, x1, z0, z1, y, bw=.098, bh=.047, gap=.008, dep=.020, seed=3, pal=('#B4543A', '#A44731', '#C2664A', '#9A3F2C', '#BA5C42')):
    """một mảng gạch xây so le, mặt hướng ra trước"""
    random.seed(seed); P = [box(x1-x0, .012, z1-z0, ((x0+x1)/2, y+.012, z0), '#E2CDB2', 0)]; n = max(1, round((z1-z0+gap)/(bh+gap))); hh = (z1-z0-gap*(n-1))/n
    for j in range(n):
        x = x0-(bw*.5+gap*.5 if j % 2 else 0)
        while x < x1-1e-4:
            a, b = max(x, x0), min(x+bw, x1)
            if b-a > .018: P.append(box(b-a, dep, hh, ((a+b)/2, y+.004+random.uniform(-.002, .002), z0+j*(hh+gap)), random.choice(pal), .0045, 1))
            x += bw+gap
    return P
@fine(1.3)
def hearth():
    """lò sưởi nhỏ đứng đúng chỗ tủ thấp. Mặt lò cao bằng mặt tủ nên heo đất và phiếu học phí vẫn nguyên chỗ cũ"""
    X, Y, w, d, h, ow, oh = 2.37, -.33, 1.32, .56, .745, .74, .50; jw = (w-ow)/2; f = -d/2; C1, C2 = '#FFF3E0', '#F3E2C6'; P = []
    for s in (-1, 1): P += [box(jw, d, h, (s*(ow/2+jw/2), 0, 0), C1, .012), box(jw+.022, .075, .095, (s*(ow/2+jw/2), f-.010, 0), C1, .014), box(jw-.12, .020, h-.27, (s*(ow/2+jw/2+.028), f-.004, .145), C2, .010), box(jw-.075, .012, h-.225, (s*(ow/2+jw/2+.028), f-.001, .1225), C1, .006)]
    P += [box(ow+.02, d, h-oh, (0, 0, oh), C1, .004)]
    # vành gạch quanh miệng lò: hai bên xây so le, phía trên là hàng gạch đứng hơi xoè
    for s in (-1, 1): P += brickwork(min(s*ow/2, s*(ow/2+.072)), max(s*ow/2, s*(ow/2+.072)), .0, oh, f-.012, .072, .047, seed=5+s)
    n = 13; random.seed(8)
    for i in range(n): t = (i-(n-1)/2)/((n-1)/2); P.append(box(.056, .024, .092, (t*(ow/2+.040), f-.010, oh-.002), random.choice(('#B4543A', '#A44731', '#C2664A', '#9A3F2C')), .005, 1, rot=(0, R(t*7), 0)))
    P += [box(w+.05, d+.05, .034, (0, -.012, h), C1, .012), box(w+.10, d+.10, .020, (0, -.022, h+.032), C2, .008), box(w+.14, d+.14, .055, (0, -.030, h+.050), WALNUT, .016, 4)]          # gờ và mặt lò gỗ
    # lòng lò ám khói
    P += [box(.03, d-.03, oh, (-ow/2+.012, .010, 0), '#5C3325', 0), box(.03, d-.03, oh, (ow/2-.012, .010, 0), '#5C3325', 0), box(ow, .03, oh, (0, d/2-.045, 0), '#4A2A20', 0), box(ow, d-.03, .02, (0, .010, oh-.018), '#3A2119', 0), box(ow, d-.02, .022, (0, .008, 0), '#6B4434', 0)]
    random.seed(4)
    for j in range(7):                                                          # mạch gạch vách trong
        for i in range(6):
            x = -ow/2+.03+(i+(.5 if j % 2 else 0))*.118; 
            if x < ow/2-.10: P.append(box(.108, .012, .058, (x+.054, d/2-.062, .022+j*.068), random.choice(('#6A3B2A', '#5A3023', '#74432F')), .004, 1))
    P.append(box(w+.10, .20, .045, (0, f-.115, 0), '#C9B59B', .012))            # bệ đá trước lò
    # củi, than hồng, giá sắt
    IR = M('#2B2523', .45); ember = M('#7E4711', .8, emit=.5)
    for s in (-1, 1): P += [box(.022, .32, .020, (s*.19, .02, .062), IR, .004), box(.022, .022, .045, (s*.19, -.12, .022), IR, .003), box(.022, .022, .045, (s*.19, .15, .022), IR, .003), lathe([(0, 0), (.020, 0), (.014, .02), (.011, .10), (.020, .115), (.022, .135), (.012, .152), (0, .156)], (s*.19, -.150, .030), brass(), 40)]
    P.append(melt([ball(random.uniform(.045, .075), random.uniform(.04, .06), random.uniform(.016, .026), (random.uniform(-.23, .23), random.uniform(-.06, .10), .036), ember) for _ in range(16)], ember, .014, 4, .5))
    for a, y, z, L, rr, tilt, yaw in ((-.02, .085, .118, .50, .046, 90, 4), (.03, -.045, .112, .46, .042, 90, -6), (0, .020, .178, .44, .040, 84, 9), (-.05, .055, .215, .30, .030, 64, 24)):
        Q = [cyl(rr, L, (0, 0, -L/2), '#5B3622', b=.006, seg=40), cyl(rr*.90, L+.004, (0, 0, -L/2-.002), '#D09A62', b=.002, seg=40), cyl(rr*.46, L+.006, (0, 0, -L/2-.003), '#B57C45', b=.001, seg=30)]; P += T(Q, (a, y, z), (0, R(tilt), R(yaw)))
    grp('hearth', P, (X, Y, 0)); FIRE.append((X, Y-.035, .060, .50, .43)); return h+.105
def noel_rug():
    """thảm len: nền đỏ, viền kem, bông tuyết đan"""
    X, Y = -.35, -1.72; seam = [(1.0, '#F6E6CB', .030), (.955, WINE, .034), (.80, '#F6E6CB', .037), (.775, HOLLY, .040), (.70, '#F6E6CB', .043), (.675, WINE, .046), (0, None, .046)]; P = []
    for (q, c, z), (q1, _, _) in zip(seam, seam[1:]): P.append(lathe([(q, 0), (q, z-.006), (q-.006, z), (max(q1-.012, 0), z)], m=c, seg=130))      # từng vành một, không chồng lên nhau
    for p in P: p.scale = (1.72, .92, 1)
    def flake(x, y, k, z):
        bm = bmesh.new()
        for i in range(6):
            a = R(i*60); c, d = math.cos(a), math.sin(a); st = lambda u0, v0, u1, v1, t, h=0: bm.faces.new([bm.verts.new((x+p*c-q*d, y+p*d+q*c, z+h)) for p, q in ((u0-(v1-v0)*t, v0+(u1-u0)*t), (u0+(v1-v0)*t, v0-(u1-u0)*t), (u1+(v1-v0)*t, v1-(u1-u0)*t), (u1-(v1-v0)*t, v1+(u1-u0)*t))][::-1])
            st(0, 0, 0, k, .065, .0006*(i % 3)); [st(0, k*.52, s_*k*.26, k*.80, .13) for s_ in (-1, 1)]
        me = bpy.data.meshes.new('p'); bm.normal_update(); [f.normal_flip() for f in bm.faces if f.normal.z < 0]; bm.to_mesh(me); bm.free(); me.materials.append(M('#F6E6CB')); o = bpy.data.objects.new('p', me); C.collection.objects.link(o); return [o]
    for i in range(16): a = 2*math.pi*(i+.5)/16; P += flake(1.51*math.cos(a), .808*math.sin(a), .080, .0385)
    for i in range(7): a = 2*math.pi*i/7+.3; P += flake(.72*math.cos(a), .385*math.sin(a), .125, .0470)
    P += flake(0, 0, .20, .0470)
    # tấm thảm nhỏ của mèo trước lò sưởi
    cx, cy = K('cat', CAT)[0]+.05, K('cat', CAT)[1]+.02
    for q, q1, c, hh in ((1.0, .89, WINE, .022), (.90, .83, '#F6E6CB', .026), (.84, 0, WINE, .029)): o = lathe([(q, 0), (q, hh-.007), (q-.010, hh), (q1, hh)], (cx-X, cy-Y, 0), c, 90); o.scale = (.62, .355, 1); P.append(o)
    grp('rug', P, (X, Y, 0))
@fine(1.6)
def cocoa(x, y, z):
    """cốc ca cao nóng: men đỏ, hoa tuyết, kẹo dẻo nổi, kẹo gậy khuấy"""
    P = [lathe([(0, 0), (.058, 0), (.068, .006), (.072, .020), (.074, .125), (.0765, .132), (.0745, .136), (.069, .130), (.066, .030), (0, .026)], m=M(RED, .22, coat=.8), seg=64), cyl(.0685, .004, (0, 0, .108), '#6B3A22', b=0, seg=56), lathe([(.0738, .040), (.0752, .044), (.0757, .052), (.0752, .056)], m='#FFFFFF', seg=64)]
    P.append(tube([(.070, 0, .108), (.108, 0, .112), (.122, 0, .076), (.106, 0, .040), (.071, 0, .034)], .0095, M(RED, .22, coat=.8), taper=[1.1, 1, 1, 1, 1.1]))
    for a, q, k in ((20, .026, 1), (140, .030, .92), (255, .028, 1.05), (310, .046, .8), (80, .048, .8)): P.append(box(.026*k, .026*k, .020*k, (q*math.cos(R(a)), q*math.sin(R(a)), .106), '#FFF8EE', .008, 4, rot=(R(a % 13), R(a % 17-8), R(a))))
    for i in range(8): a = R(i*45+10); P.append(ball(.0062, .0062, .0062, (.0755*math.cos(a), .0755*math.sin(a), .086), '#FFFFFF', u=20, v=12))
    P += cane(.150, .0062, (.030, .018, .040), (R(-6), R(17), R(20)), 11); P = T(P, (0, 0, 0), (0, 0, R(-28))); grp('tea', P, (x, y, z)); STEAM.append((x, y, z+.135))
@fine(1.4)
def lantern(at, k=1.0, who='lantern'):
    """đèn lồng sắt: bốn cột, mái chóp, quai treo, trong thắp một cây nến"""
    x, y, z = at; m = M('#7C1A20', .34, coat=.5); g = brass(); w, h = .098*k, .250*k; P = [box(w*2.30, w*2.30, .022*k, (x, y, z), m, .006), box(w*2.02, w*2.02, .012*k, (x, y, z+.021*k), m, .003), box(w*2.22, w*2.22, .018*k, (x, y, z+h+.030*k), m, .005)]
    for a in (-1, 1):
        for b in (-1, 1): P += [box(.015*k, .015*k, h, (x+a*w, y+b*w, z+.032*k), m, .003), ball(.0085*k, .0085*k, .0085*k, (x+a*w*1.05, y+b*w*1.05, z+.040*k+h), g, u=20, v=12)]
        P += [box(.007*k, w*2, .007*k, (x+a*w, y, z+.032*k+h*.62), m, 0, 1), box(w*2, .007*k, .007*k, (x, y+a*w, z+.032*k+h*.62), m, 0, 1), box(.007*k, .007*k, h*.99, (x+a*w, y, z+.032*k), m, 0, 1)]
    P += [lathe([(w*1.36, 0), (w*1.40, .006*k), (w*.95, .040*k), (w*.46, .075*k), (w*.40, .098*k), (w*.44, .102*k), (0, .112*k)], (x, y, z+h+.046*k), m, 4, rot=(0, 0, R(45))), tube([(x+.034*k*math.cos(R(t)), y, z+h+.180*k+.034*k*math.sin(R(t))) for t in range(0, 360, 30)], .0050*k, g, cyclic=True, res=8)]
    P += candle((x, y, z+.034*k), .034*k, .115*k, WAX, k=1.05*k, who=who); return P
@fine(1.35)
def logbasket(at):
    """giỏ củi đan cạnh lò"""
    P = [lathe([(0, 0), (.150, 0), (.160, .010), (.184, .215), (.176, .216), (.150, .03), (0, .03)], m='#B98248', seg=30)]
    for i in range(6): z = .022+i*.036; q = .1575+.026*(z/.21); P.append(tube([(q*math.cos(2*math.pi*k/12), q*math.sin(2*math.pi*k/12), z) for k in range(12)], .0135, ('#C9935A', '#A8713C')[i % 2], cyclic=True, res=4))
    P.append(tube([(.186*math.cos(2*math.pi*k/12), .186*math.sin(2*math.pi*k/12), .220) for k in range(12)], .0135, '#8E5A2E', cyclic=True, res=5))
    for s in (-1, 1): P.append(tube([(s*.186, -.05, .215), (s*.225, -.03, .275), (s*.225, .03, .275), (s*.186, .05, .215)], .0095, '#8E5A2E', res=6))
    for lx, ly, lz, rr, tx, ty in ((-.070, .02, .06, .046, 8, -7), (.062, .045, .07, .043, -6, 9), (.015, -.070, .05, .047, 11, 4), (-.095, -.055, .04, .036, 7, -16), (.110, -.045, .05, .037, 6, 15)):
        P += T([cyl(rr, .33, (0, 0, 0), '#6B4229', b=.004, seg=26), cyl(rr*.90, .003, (0, 0, .3285), '#DDAE76', b=0, seg=24), cyl(rr*.48, .003, (0, 0, .3300), '#C08A52', b=0, seg=18)], (lx, ly, lz), (R(tx), R(ty), 0))
    grp('logs', P, at)
def plaid_pillow(w, d, h, loc, rot, n=28):
    """gối kẻ ô: mặt trước chia lưới, mỗi ô vải một màu; viền và lưng may vải trơn"""
    pl = K('plaid'); hue = pl['hue']; seq = [q[0] for q in pl['tile'] for _ in range(q[2])]; tot = len(seq); bm = bmesh.new(); cols, mats = [WINE], {}
    def at(u, v, q): e = max(0, (1-abs(2*u-1)**3.2)*(1-abs(2*v-1)**3.2))**.52; return ((u-.5)*w*(1-.05*(2*v-1)**2), q*d*.5*e, (v-.5)*h*(1-.05*(2*u-1)**2))
    G = [[bm.verts.new(at(i/n, j/n, -1)) for j in range(n+1)] for i in range(n+1)]
    for i in range(n):
        for j in range(n):
            q = tuple((x+y)/2 for x, y in zip(lin(hue[seq[int(i*1.02+3) % tot]]), lin(hue[seq[int(j*1.02+9) % tot]])))[:3]; hx = '#'+''.join('%02X' % round(255*(x*12.92 if x <= .0031308 else 1.055*x**(1/2.4)-.055)) for x in q)
            if hx not in mats: mats[hx] = len(cols); cols.append(hx)
            f = bm.faces.new((G[i][j], G[i+1][j], G[i+1][j+1], G[i][j+1])); f.material_index = mats[hx]
    m = 7; B = [[(G[i*n//m][j*n//m] if i in (0, m) or j in (0, m) else bm.verts.new(at(i/m, j/m, 1))) for j in range(m+1)] for i in range(m+1)]
    for i in range(m):
        for j in range(m):
            ring = []                                                          # mép dùng chung đỉnh với mặt trước để không hở đường may
            for (a0, b0), (a1, b1) in (((i, j), (i, j+1)), ((i, j+1), (i+1, j+1)), ((i+1, j+1), (i+1, j)), ((i+1, j), (i, j))):
                ring.append(B[a0][b0])
                if a0 == a1 and a0 in (0, m): ring += [G[a0*n//m][k] for k in (range(b0*n//m+1, b1*n//m) if b1 > b0 else range(b0*n//m-1, b1*n//m, -1))]
                if b0 == b1 and b0 in (0, m): ring += [G[k][b0*n//m] for k in (range(a0*n//m+1, a1*n//m) if a1 > a0 else range(a0*n//m-1, a1*n//m, -1))]
            bm.faces.new(ring)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = bpy.data.meshes.new('p'); bm.to_mesh(me); bm.free(); [me.materials.append(M(c, .85)) for c in cols]
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new('p', me); C.collection.objects.link(o); o.location = loc; o.rotation_euler = Euler(rot); return o
def noel_lights(mode):
    """ánh sáng của đêm Noel: nến và đèn cây đi cùng lớp đèn bàn, lửa lò sưởi là một lớp riêng để web cho bập bùng"""
    if mode == 'lamp':
        for x, y, z, k, who in FLAME: light('POINT', (x, y, z+.030), (0, 0, 0), 1.9*k*(.26 if 'jar' in who else .72 if who == 'candles2' else 1), (1, .55, .20), .022)
        X, Y, Z, q = K('tree')
        for a, zz, e in ((-60, .60, 4.2), (-118, .68, 4.2), (-90, .95, 4.6), (-40, 1.08, 2.8), (-140, 1.14, 2.8), (-90, 1.36, 1.5)): light('POINT', (X+math.cos(R(a))*.62*q*(1.7-zz)*.62, Y+math.sin(R(a))*.62*q*(1.7-zz)*.62-.06, Z+zz*q), (0, 0, 0), e, (1, .66, .30), .05)
    elif mode == 'flash':
        for o in [o for o in bpy.data.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
        x, y, z, w, h = FIRE[0]; light('AREA', (x, y-.05, z+.21), (R(90), 0, 0), 24, (1, .37, .080), w*.86, h*.70); light('POINT', (x, y+.03, z+.20), (0, 0, 0), .9, (1, .33, .06), .10)
        light('POINT', (x-.10, y-.82, .60), (0, 0, 0), 12, (1, .42, .12), .24); light('POINT', (x-.50, y-.72, 1.42), (0, 0, 0), 9, (1, .44, .14), .32)
def fest_noel():
    warm = '#FFC873'; pal = (RED, GOLD, CREAM, GOLD); X, Y, Z, TS = K('tree'); XT, YT, ZT = X, Y, Z
    # cây thông trên bệ cửa sổ, ngay cạnh chú mèo
    X = Y = Z = 0; P = [lathe([(0, 0), (.120, 0), (.128, .008), (.158, .165), (.164, .172), (.164, .196), (.150, .200), (.138, .180), (0, .175)], m=RED, seg=52), lathe([(.1435, .072), (.1480, .076), (.1530, .108), (.1490, .112)], m=GOLD, seg=52), cyl(.040, .16, (0, 0, .15), '#8A5A34', b=.004, seg=26)]
    n0 = len(GLOW); TI = ((.235, .60, .400, 11, 0), (.43, .80, .335, 10, 1.7), (.625, .98, .268, 9, .6), (.81, 1.14, .200, 8, 2.2), (.98, 1.30, .128, 7, .9))
    for i, (a, b, q, n, ph) in enumerate(TI): P.append(tier(a, b, q, n, PINE[min(2, i//2)], ph=ph))
    random.seed(12)
    for i, (a, b, q, n, ph) in enumerate(TI):
        for k in range(n):                                                     # tuyết đọng ở đầu mỗi cánh tán, quả châu treo ở chỗ lõm
            t = (2*math.pi*k-ph)/n; w = q*1.045; P.append(ball(.037-.004*i, .037-.004*i, .019, (w*math.cos(t), w*math.sin(t), a-(b-a)*.082+.013), '#FFFFFF', (0, R(24), t), u=42, v=22))
            t += math.pi/n; w = q*.955
            if math.sin(t) < .45:
                c = pal[(k+i) % 4] if k % 2 == 0 else warm; x, y, z = w*math.cos(t), w*math.sin(t), a+(b-a)*.055
                if k % 2 == 0: g = .031-.0025*i; P += [ball(g, g, g, (x, y, z-g), M(c, .22, coat=.7), u=26, v=16), cyl(.0075, .010, (x, y, z-.004), GOLD, b=.001, seg=12)]
                else: bulb_(P, x, y, z-.006, c)
    GLOW[n0:] = [(gx*TS+XT, gy*TS+YT, gz*TS+ZT, gc, gk) for gx, gy, gz, gc, gk in GLOW[n0:]]; P = T(P, (0, 0, 0), (0, 0, 0), TS); X, Y, Z = XT, YT, ZT; tz = Z+1.345*TS
    grp('tree', P, (X, Y, Z)); gold = M('#FFC02E', .22, emit=.35, coat=.8); grp('treestar', [star(.112, .044, gold, (0, -.022, 0), b=.014)], (X, Y, tz), (0, R(7), 0)); piv('treestar', X, Y, tz-.05); glow(X, Y-.05, tz, '#FFD98A', .70)
    # dây thông trên bảng, dưới treo những quả châu mang chữ (chữ do web viết, đổi theo ngôn ngữ)
    n, dx = 18, .1505; x0 = -.62-(n-1)/2*dx; pts = [(x0+i*dx, -.055, 3.362-.076*math.sin(math.pi*i/(n-1))) for i in range(n)]; path = [(x0-.142, -.095, 3.02), (x0-.156, -.085, 3.20), (x0-.128, -.060, 3.345)]+pts+[(pts[-1][0]+.128, -.060, 3.345), (pts[-1][0]+.156, -.085, 3.20), (pts[-1][0]+.142, -.095, 3.02)]
    P = fir([(a, b-.004, c+.022) for a, b, c in path], 68, .058, .098, 6, seed=5); random.seed(8)
    for i, (x, y, z) in enumerate(pts):
        P += [cyl(.0705, .034, (x, -.066, z-.092), M((RED, GREEN)[i % 2], .30, coat=.6), b=.014, seg=70, rot=(R(90), 0, 0)), cyl(.013, .020, (x, -.082, z-.026), GOLD, b=.003, seg=12)]
        if i < n-1: bulb_(P, x+dx/2, -.112, (z+pts[i+1][2])/2+.026+random.uniform(-.012, .016), (warm, '#FF6A4D', warm, '#7FE0A8')[i % 4], .0145)
    for q, bx in ((-1, x0-.186), (1, pts[-1][0]+.186)): P += bow(.205, RED, (bx, -.128, 3.322), (0, R(q*-8), 0), 1.25)
    grp('garland', P); decal('garland', n*dx, .30, (x0-dx/2, -.1015, 3.05))
    global GARLAND; GARLAND = [[round((x-(x0-dx/2))/(n*dx), 4), round((z-3.05)/.30, 4)] for x, _, z in pts]
    # vòng nguyệt quế ôm quanh đồng hồ
    cx, cz, q = 1.30, 2.80, .312; ring = [(cx+q*math.cos(2*math.pi*i/36), -.050, cz+q*math.sin(2*math.pi*i/36)) for i in range(37)]; P = fir(ring[:-1]+ring[:1], 40, .060, .096, 6, seed=9); random.seed(3)
    for k in range(9):
        a = R(k*40+14)
        for j in range(3): b = a+R((j-1)*4.4); w = q+(.014 if j == 1 else -.012); P.append(ball(.0145, .0145, .0145, (cx+w*math.cos(b), -.098, cz+w*math.sin(b)), M(RED, .25, coat=.6), u=22, v=13))
        if k % 2 == 0: a += R(20); bulb_(P, cx+q*math.cos(a), -.100, cz+q*math.sin(a), warm, .0130)
    a = R(-128); P += bow(.21, RED, (cx+q*math.cos(a), -.112, cz+q*math.sin(a)), (0, R(-20), 0), 1.05); grp('wreath', P)
    # ba chiếc tất treo dưới mặt lò sưởi, dây thông vắt ngang mép lò
    for i, (x, c, c2, art) in enumerate(((1.795, RED, '#FFFFFF', 'star'), (2.330, CREAM, GREEN, 'stripe'), (2.865, GREEN, GOLD, 'dots'))): grp('sock%d' % i, sock(c, c2, art, (x+.02, -.722, .742), (0, R((-3, 2, -2)[i]), 0))+[ball(.011, .011, .011, (x-.018, -.732, .792), GOLD, u=30, v=18)], wn=False); piv('sock%d' % i, x-.018, -.722, .790)
    ed = [(1.640+i*1.460/28, -.716, .800-.030*abs(math.sin(math.pi*2*i/28))) for i in range(29)]; P = fir(ed, 40, .047, .078, 6, seed=15); random.seed(5)
    for i in range(9): x, y, z = along(ed, (i+.5)/9)[0]; bulb_(P, x, y-.046, z+.006, warm, .0125)
    for i in range(8):
        x, y, z = along(ed, (i+1)/9)[0]; P += [ball(.0125, .0125, .0125, (x+dx_, y-.048, z+dz_), M(RED, .25, coat=.6), u=20, v=12) for dx_, dz_ in ((-.013, .004), (.013, .008), (.001, -.013))]
    for x, k in ((1.640, .165), (2.370, .145), (3.100, .165)): P += bow(k, RED, (x, -.775, .800 if x != 2.370 else .796), (0, 0, 0), .80)
    grp('mantelfir', P)
    # mũ Noel: mèo, heo đất, đèn bàn
    q_ = K('cat', CAT); cm = Matrix.Translation(q_[:3]) @ Euler((0, 0, R(q_[3]))).to_matrix().to_4x4()
    grp('hatcat', santa(tuple(cm @ Vector((-.262, -.118, .182+.090))), (R(6), R(-7), 0), .072, .170, 1)); grp('hatpig', santa((2.24-.100, -.35-.030, .85+.424), (R(4), R(-15), 0), .094, .215, 1)); grp('hatlamp', santa((-1.6375, -.521, 1.752), (R(-8), R(-24), 0), .058, .150, -1))
    # hộp quà: một hộp trên bệ, một chồng trên sàn, một chồng cạnh bàn
    grp('gift1', gift(.25, .22, GREEN, GOLD), (-2.36, -.44, .655), (0, 0, R(14))); grp('gift3', gift(.42, .32, RED, CREAM, 0)+T(gift(.27, .22, CREAM, RED), (-.03, .01, .32), (0, 0, R(22))), (-3.22, -1.02, 0), (0, 0, R(9))); grp('gift2', gift(.34, .30, GREEN, GOLD, 0)+T(gift(.22, .18, CREAM, RED), (.03, .01, .30), (0, 0, R(24))), (.98, -.62, 0), (0, 0, R(-12))); grp('gift4', gift(.21, .16, GREEN, RED), (-2.74, -1.12, 0), (0, 0, R(-20)))
    # trên bàn và trên lịch: kẹo gậy trong cốc bút, đĩa bánh gừng, nhành ô rô
    grp('cane', cane(.215, .0112, (-.568, -.375, 1.000), (R(-9), R(14), R(-12)))); DX, DY, DZ = .655, -1.030, .98
    P = [lathe([(0, 0), (.072, 0), (.112, .012), (.118, .017), (.112, .018), (.074, .008), (0, .007)], m='#FFFFFF', seg=60), lathe([(.1105, .0165), (.1195, .0185), (.1105, .0200)], m=RED, seg=60)]+ginger(1.0, (-.022, .040, .0085), (0, 0, R(24)))+[star(.036, .011, '#D9954F', (.058, .040, .0085), (R(90), 0, R(12)), b=.004), star(.024, .003, '#FFFFFF', (.058, .040, .0200), (R(90), 0, R(12)), b=.001)]; grp('cookies', P, (DX, DY, DZ))
    def holly(x, y, z, k=1.0, a0=0):
        P = []
        for a, L in ((a0+28, .088), (a0+152, .088), (a0+90, .066)):
            t = []; nn = 18
            for i in range(nn+1): u = i/nn; w = .031*math.sin(math.pi*min(1, u*.92+.04))**.62*(.56+.44*abs(math.cos(math.pi*3*u))**2.0); t.append((u*L, w))
            P += T([ext([(px*k, pz*k) for px, pz in t]+[(px*k, -pz*k) for px, pz in reversed(t[1:-1])], .009*k, GREEN if a != a0+90 else '#1E9C69', b=.003*k)], (0, 0, 0), (0, R(-a), 0))
        return T(P+[ball(.0135*k, .0135*k, .0135*k, (dx_*k, -.012*k, dz_*k), M(RED, .25, coat=.6), u=34, v=20) for dx_, dz_ in ((-.012, .004), (.013, .006), (0, -.014))], (x, y, z))
    grp('holly', holly(1.075, -.040, 2.300, 1.35, -38)); grp('sprig', fir([(-.655, -1.075, 1.004), (-.70, -1.060, 1.010), (-.77, -1.045, 1.010), (-.87, -1.062, 1.000)], 11, .034, .062, seed=4)+[tube([(-.63, -1.085, .998), (-.70, -1.060, 1.006)], .006, '#8A5A34')]+[ball(.0145, .0145, .0145, (-.668+i*.026, -1.080+(i % 2)*.022, 1.030), M(RED, .25, coat=.6), u=34, v=20) for i in range(3)])
    # bông tuyết giấy học trò cắt, treo ở thanh rèm
    P = []
    for x, L, k in ((-2.98, .62, .098), (-2.74, .36, .078), (-2.50, .78, .088)):
        z = WZ+WH+.29-L; Q = [box(k*.115, .007, k, (0, 0, 0), '#FFFFFF', 0, 1)]
        for a, w in ((.50, .36), (.74, .24)): Q += [T([box(k*.085, .007, k*w, (0, 0, 0), '#FFFFFF', 0, 1)], (0, 0, k*a), (0, R(d*52), 0)) [0] for d in (-1, 1)]
        for i in range(6):
            for o in Q: c = o.copy(); C.collection.objects.link(c); c.matrix_world = Matrix.Translation((x, -.335, z)) @ Euler((0, R(i*60+8), 0)).to_matrix().to_4x4() @ o.matrix_world; P.append(c)
        for o in Q: bpy.data.objects.remove(o, do_unlink=True)
        P += [cyl(k*.20, .008, (x, -.331, z), '#FFFFFF', b=.001, seg=24, rot=(R(90), 0, 0)), tube([(x, -.335, z+k), (x, -.300, WZ+WH+.31)], .0016, '#E8EEFF')]
    grp('flakes', P, wn=False)
    # tuyết đọng ngoài bậu cửa
    random.seed(6); P = [ball(random.uniform(.15, .23), .085, random.uniform(.050, .092), (WX-WW/2+.06+i*(WW-.12)/8, .175, WZ+.004), '#FFFFFF') for i in range(9)]; grp('sillsnow', [melt(P, M('#FFFFFF', .85), .018, 10, .20)], wn=False)
    poinsettia((-3.86, -1.00, 0))
    # nến: trên mặt lò, cụm nến trên bàn, cốc nến ở bệ cửa sổ, một cây trên nóc kệ; đèn lồng cạnh chồng quà
    zt = .850; grp('candles1', candle((1.700, -.440, zt), .0285, .205, WAX, 'stick', 1.12, 'candles1')+candle((1.805, -.225, zt), .0385, .245, RED, 'dish', 1.18, 'candles1'), wn=False); grp('candles5', candle((3.035, -.400, zt), .0360, .165, WAX, 'dish', 1.12, 'candles5'), wn=False)
    DX, DY, DZ = -1.735, -.975, .98; P = [cyl(.212, .020, (DX, DY, DZ), '#7A4C2C', b=.004, seg=64), cyl(.201, .0215, (DX, DY, DZ), '#D9A468', b=.002, seg=64), cyl(.142, .0222, (DX, DY, DZ), '#C68F54', b=.001, seg=56)]
    P += candle((DX-.070, DY+.050, DZ+.022), .056, .250, WAX, k=1.32, who='candles2')+candle((DX+.074, DY+.030, DZ+.022), .052, .165, RED, k=1.22, who='candles2')+candle((DX-.004, DY-.098, DZ+.022), .049, .098, WAX, k=1.15, who='candles2')
    P += fir([(DX-.196, DY-.065, DZ+.038), (DX-.142, DY-.148, DZ+.040), (DX-.035, DY-.190, DZ+.038), (DX+.082, DY-.170, DZ+.040), (DX+.178, DY-.095, DZ+.038)], 19, .034, .062, seed=23)+[ball(.0155, .0155, .0155, (DX+x, DY+y, DZ+.056), M(RED, .25, coat=.6), u=20, v=12) for x, y in ((-.136, -.152), (-.110, -.172), (.074, -.188), (.104, -.174), (.140, -.128))]; grp('candles2', P, wn=False)
    P = []
    for x, y, h, k in ((-3.030, -.120, .100, 1.12), (-2.800, -.135, .150, 1.18), (-2.570, -.115, .085, 1.08)): P += candle((x, y, 1.040), .041, h, WAX, 'jar', k, 'candles3jar')
    grp('candles3', P, wn=False); grp('candles4', candle((3.610, -.250, 2.360), .038, .165, WAX, 'dish', 1.12, 'candles4')+candle((3.705, -.165, 2.360), .034, .105, RED, 'dish', 1.02, 'candles4'), wn=False)
    grp('lantern', lantern((-2.325, -1.060, .001), 1.18), wn=False); logbasket((1.255, -.345, 0))
    grp('plaidpillow', [plaid_pillow(.42, .16, .31, (0, 0, .150), (0, 0, 0))], (-3.00, -.180, .655), (R(-10), 0, R(4)))
    # chăn len vắt mép bệ và cuốn sách đang đọc dở
    P = [box(.50, .40, .034, (0, 0, 0), '#F4E3C6', .014, 4), box(.485, .39, .030, (.006, .004, .032), WINE, .013, 4), box(.47, .38, .030, (-.004, 0, .060), '#F4E3C6', .013, 4)]; grp('blanket', P, (-2.80, -.465, .655), (0, 0, R(-5)))
    P = T([box(.235, .165, .010, (0, 0, 0), HOLLY, .004), box(.112, .152, .020, (-.058, 0, .007), PAPER, .006, 3, rot=(0, R(-4), 0)), box(.112, .152, .020, (.058, 0, .007), PAPER, .006, 3, rot=(0, R(4), 0)), box(.012, .175, .003, (.004, -.012, .029), RED, 0, 1)], (0, 0, 0)); grp('novel', P, (-2.79, -.475, .748), (0, 0, R(14)))
    # dây đèn vàng võng trên khung cửa sổ
    P = []; pts = [(-3.86+i*1.48/32, -.062, 2.905-.060*abs(math.sin(math.pi*3*i/32))) for i in range(33)]; P.append(tube(pts, .0042, '#2C5A45', res=2))
    for i in range(12): x, y, z = along(pts, (i+.5)/12)[0]; P.append(cyl(.008, .016, (x, y-.006, z-.020), '#2C5A45', b=.002, seg=12)); bulb_(P, x, y-.008, z-.030, warm, .0145)
    grp('winlights', P)
    # xe trượt của ông già Noel, thỉnh thoảng bay ngang cửa sổ
    QL[0] = .75; P = deer(.40, '#FF2A1A')+deer(.215, '#3A2415')+deer(.03, '#3A2415'); V = [(-.150, .030), (.105, .030), (.130, .060), (.128, .125), (.112, .125), (.085, .085), (.010, .080), (-.070, .092), (-.110, .150), (-.158, .160), (-.172, .100)]
    Q = [ext(V, .095, M(RED, .35, emit=.12), (0, -.0475, 0), b=.010), tube([(-.175, -.040, .008), (.02, -.040, -.002), (.140, -.040, .010), (.172, -.040, .052), (.150, -.040, .078)], .0075, GOLD), tube([(-.175, .040, .008), (.02, .040, -.002), (.140, .040, .010), (.172, .040, .052), (.150, .040, .078)], .0075, GOLD), ball(.062, .044, .064, (-.092, 0, .185), '#8A5A34'), ball(.050, .040, .056, (.012, 0, .135), M(RED, .5, emit=.12)), ball(.0275, .026, .027, (.018, 0, .205), '#F3C3A0'), ball(.026, .025, .030, (.030, 0, .188), '#FFFFFF'), tube([(.014, 0, .222), (.004, 0, .252), (-.024, 0, .262)], .024, M(RED, .5, emit=.12), taper=[1, .6, .2]), ball(.0095, .0095, .0095, (-.030, 0, .262), '#FFFFFF'), tube([(.040, -.028, .150), (.085, -.030, .148)], .0125, RED), tube([(.085, -.020, .150), (.24, -.020, .128), (.52, -.018, .118)], .0024, GOLD)]
    grp('sleigh', T(P, (.02, 0, 0))+T(Q, (-.235, 0, 0)), (WX-.13, .400, WZ+1.02), (0, R(-6), 0), wn=False); QL[0] = 1.0
def ext(pts, h, m, loc=(0, 0, 0), rot=(0, 0, 0), b=.02):
    """đùn một đa giác phẳng (x, z) dày h theo y, bo cạnh"""
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, 0, z)) for x, z in pts]); q = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, h, 0), verts=[v for v in q['geom'] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len(e.link_faces) == 2 and any(len(k.verts) == len(pts) for k in e.link_faces)], offset=b, segments=3, profile=.5, affect='EDGES', clamp_overlap=True); return fin(bm, m, loc, rot)
def fest_icons():
    # vài món chỉ dùng làm biểu tượng menu: ngôi nhà, bánh răng, khiên, bóng đèn, kính lúp
    y, z = -2.6, 1.2
    P = [box(.56, .44, .40, (0, 0, 0), '#FFF6EA', .03), box(.155, .03, .25, (-.09, -.225, .0), '#4A86FF', .016), ball(.015, .015, .015, (-.045, -.245, .125), SUN), box(.15, .03, .13, (.145, -.222, .15), '#BFE0FF', .012), box(.17, .02, .022, (.145, -.232, .206), TRIM, .004), box(.022, .02, .15, (.145, -.232, .14), TRIM, .004), box(.12, .12, .20, (.17, .06, .50), '#FFD9CF', .016), box(.70, .56, .035, (0, 0, -.03), '#8FD9A8', .016)]
    for s_ in (-1, 1): P.append(box(.44, .54, .060, (s_*.165, 0, .455), CORAL, .024, rot=(0, R(s_*35), 0)))
    grp('house', P, (-1.2, y, z), (0, 0, R(-18)))
    n, P = 8, []; pts = []
    for i in range(n):
        for da, rr in ((-.30, .235), (-.17, .315), (.17, .315), (.30, .235)): a = (i+da)*2*math.pi/n; pts.append((rr*math.sin(a), rr*math.cos(a)))
    P = [ext(pts, .15, '#8C7BFF', (0, -.075, .32), b=.026), cyl(.125, .18, (0, .09, .32), '#C9C0FF', b=.018, seg=48, rot=(R(90), 0, 0)), cyl(.066, .19, (0, .096, .32), '#4B3FA8', b=.006, seg=40, rot=(R(90), 0, 0))]
    grp('gear', P, (-.3, y, z), (0, 0, R(-22)))
    sh = [(-.25, .50), (-.13, .545), (0, .60), (.13, .545), (.25, .50), (.245, .28), (.17, .12), (0, 0), (-.17, .12), (-.245, .28)]; P = [ext(sh, .12, '#35C08B', (0, -.05, 0), b=.030), ext([(x*.74, .30+(q-.30)*.74) for x, q in sh], .05, '#FFFFFF', (0, -.075, 0), b=.014), tube([(-.095, -.10, .305), (-.025, -.10, .235), (-.025, -.10, .235), (.11, -.10, .385)], .024, '#17A673')]
    grp('shield', P, (.6, y, z), (0, 0, R(-20)))
    P = [lathe([(0, .62), (.09, .605), (.165, .54), (.195, .45), (.18, .355), (.125, .265), (.092, .205), (.088, .18), (0, .18)][::-1], m=M('#FFD24A', .25, coat=.5)), cyl(.088, .045, (0, 0, .135), '#C9D0E4', b=.012, seg=36), cyl(.084, .045, (0, 0, .09), '#AEB7D2', b=.012, seg=36), cyl(.074, .045, (0, 0, .045), '#C9D0E4', b=.012, seg=36), cyl(.038, .03, (0, 0, .018), '#4A5378', b=.01, seg=24)]
    for i in range(7): a = R(-105+35*i); P.append(box(.030, .030, .085, (.285*math.sin(a), 0, .44+.285*math.cos(a)), SUN, .013, rot=(0, a, 0)))
    grp('bulb', P, (1.5, y, z), (0, 0, R(-10)))
    P = [cyl(.20, .07, (0, .035, .40), '#4A86FF', b=.022, seg=56, rot=(R(90), 0, 0)), cyl(.150, .085, (0, .043, .40), '#DDEBFF', b=.012, seg=56, rot=(R(90), 0, 0)), cyl(.036, .24, (.135, 0, .27), CORAL, r2=.042, b=.014, seg=28, rot=(0, R(137), 0))]
    grp('glass', P, (2.4, y, z), (0, 0, R(-14)))
GARLAND = []
FEST['icons'] = dict(build=fest_icons, hide=[])
SKIN_NOEL = dict(WALL='#A8262D', TRIM='#FFF4E4', OAK='#C98F58', OAK2='#A2663A', OAK3='#EBCB9F', CORAL='#CF2F2C', MINT='#2F7D5E',
    paper=[('#A23338', .170), ('#932A30', .170)], bead=[('#F6E6CD', .118), ('#DCC4A0', .011)], floor0='#7E4E2C', floor=['#A9703F', '#9E6637', '#B47A47', '#98612F', '#AB733F'], rug=noel_rug,
    plaid=dict(per=.215, tile=[('g', .27, 5), ('r', .19, 4), ('c', .040, 1), ('r', .15, 3), ('y', .035, 1), ('r', .315, 6)], hue=dict(r='#C0272D', g='#174F3B', c='#FFF1D6', y='#E9B24A')), tie=GOLD, plinth='#E3CDAA', panel='#F8EAD2', cushion='#2A6B51',
    cat=(1.445, -1.005, .030, 5), tree=(-3.66, -.40, .655, 1.20), cal=(HOLLY, '#15503A'), shelfback='#D9B081', boxes=('#C8353A', '#A3242B', '#F2DFC0', '#2F7D5E'), bigbooks=('#B3222B', '#F6E6CB', '#2A6B51', '#D9A441'), wire='#2C5A45', mug=cocoa, stand=hearth, lights=noel_lights, fairylight=(.26, 1.5), binders=('#2A6B51', '#C8353A', '#E9B24A', '#F2DFC0', '#8E2028'), slipper='#CF2F2C', cap=('#2C5546', '#214236'))
FEST['noel'] = dict(build=fest_noel, skin=SKIN_NOEL, room=True, hide=['plant', 'pillow', 'backpack', 'cactus', 'vase'], follow=dict(hatcat='cathead', hatpig='piggy', hatlamp='lamphead', wreath='clock', treestar='tree', cane='pencup', holly='calendar'), ghost=['sleigh'], fixed=['wreath', 'holly', 'flakes', 'hearth', 'mantelfir', 'winlights'],
    dens=dict(flower=1.35, tree=1.5, treestar=1.8, garland=1.15, wreath=1.4, sock0=3.6, sock1=3.6, sock2=3.6, hatcat=2.4, hatpig=2.2, hatlamp=2.2, gift1=1.2, gift2=1.1, gift3=1.05, gift4=1.2, cane=1.6, cookies=2.4, holly=1.9, sprig=1.6, flakes=.9, sillsnow=.8, sleigh=1.5, hearth=1.0, mantelfir=1.1, candles1=1.9, candles2=1.7, candles3=2.0, candles4=1.7, candles5=1.8, lantern=1.6, logs=1.1, plaidpillow=1.3, blanket=1.0, novel=1.4, winlights=1.2, curtainL=.85, curtainR=.85, shell=.46, floor=.55),
    gloss=dict(candles1=.22, candles2=.10, candles3=.45, candles4=.20, candles5=.20, lantern=.30, hearth=.08, tea=.40, flower=.12, tree=.10, treestar=.9, garland=.22, wreath=.14, cookies=.18, cane=.35, gift1=.16, gift2=.16, gift3=.16, gift4=.16, sleigh=.2))
# mỗi dịp lễ có phòng riêng nằm trong một tệp phong_<tên>.py, nạp thẳng vào đây nên dùng được mọi khối dựng ở trên
for _f in sorted(q for q in os.listdir(os.path.dirname(os.path.abspath(__file__))) if q.startswith('phong_') and q.endswith('.py')):
    _p = os.path.join(os.path.dirname(os.path.abspath(__file__)), _f); exec(compile(open(_p, encoding='utf-8').read(), _p, 'exec'), globals())
def build(which=''):
    which = which or 'base'
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global C; C = bpy.context; _M.clear(); FAIRY.clear(); BOOK.clear(); PIVOT.clear(); DECAL.clear()
    [q.clear() for q in (GLOW, FLAME, FIRE, STEAM, DISCO, FIZZ)]; wear(FEST[which].get('skin') if which else None)
    shell(); window(); bench(); cat(); plant(); board(); clock(); calendar(); cork(); on_desk(desk()); stool(); piggy(K('stand', cabinet)()); shelf(); backpack(); bits(); fairy(); decals()
    if which: FEST[which]['build'](); [bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True) for n in FEST[which]['hide'] if n in bpy.data.objects]

DECAL = {}
def decal(name, w, h, local, flat=False, loc=(0, 0, 0), rot=(0, 0, 0), inner=None):
    """khung chữ nhật để web vẽ số liệu thật lên mặt món đồ; local = góc trái dưới"""
    m = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4()
    if inner: m = m @ Matrix.Translation(inner[0]) @ Euler(inner[1]).to_matrix().to_4x4()
    o = m @ Vector(local); u = (m @ (Vector(local)+Vector((w, 0, 0))))-o; v = (m @ (Vector(local)+(Vector((0, h, 0)) if flat else Vector((0, 0, h)))))-o
    DECAL[name] = [[round(q[0], 5), round(q[2], 5), round(-q[1], 5)] for q in (o, u, v)]
def decals():
    X, Y, z = -.62, -.68, .98
    decal('board', 2.62, 1.42, (-1.31, -.0375, 0), loc=(-.62, 0, 1.58))
    decal('calendar', .50, .575, (-.25, -.090, .05), loc=(1.30, 0, 1.46))
    decal('clock', .45, .45, (-.225, -.078, -.225), loc=(1.30, 0, 2.80))
    decal('cork', 1.18, 1.10, (-.59, -.033, 0), loc=(2.38, 0, 1.74))
    decal('laptoplid', .62, .385, (-.31, -.0135, .024), loc=(X-.42, Y+.10, z), rot=(0, 0, R(3)), inner=((0, .215, .018), (R(-17), 0, 0)))
    decal('laptop', .555, .175, (-.2775, -.0, .0295), True, loc=(X-.42, Y+.10, z), rot=(0, 0, R(3)))
    decal('notebook', .60, .40, (-.30, -.20, .036), True, loc=(X+.36, Y-.17, z), rot=(0, 0, R(-7)))
    decal('slip', .34, .455, (-.17, -.0046, .010), loc=(2.80, -.36, .85), rot=(0, 0, R(-9)), inner=((0, .004, .030), (R(-9), 0, 0)))
    decal('paper', .30, .42, (-.15, -.21, .009), True, loc=(X+.99, Y+.02, z+.001), rot=(0, 0, R(-10)))
    decal('phone', .121, .255, (-.0605, -.0078, .0085), loc=(X+.72, Y+.32, z), rot=(0, 0, R(-8)), inner=((0, .012, .018), (R(-17), 0, 0)))
    for i, (x, y, z, w, h) in enumerate(BOOK): decal('book%d' % i, w, h, (-w/2, -.145, 0), loc=(x, y, z))

# ------------------------------------------------------------------ ánh sáng: mỗi nguồn nướng riêng, web tự trộn
def light(kind, loc, rot, energy, color=(1, 1, 1), size=1, sy=None, angle=.03):
    l = bpy.data.lights.new('L', kind); l.energy = energy; l.color = color
    if kind == 'AREA':
        l.size = size
        if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    if kind == 'SUN': l.angle = angle
    if kind in ('POINT', 'SPOT'): l.shadow_soft_size = size
    o = bpy.data.objects.new('L', l); C.collection.objects.link(o); o.location = loc; o.rotation_euler = Euler(rot); return o
def look(o, at): o.rotation_euler = (Vector(at)-o.location).to_track_quat('-Z', 'Y').to_euler()
def gobo():
    """khung cửa sổ phía sau người xem: nắng xiên qua đó in hình ô cửa và bóng lá lên tường"""
    w, h, big, t, z = 1.30, 2.10, 9.0, .06, .02; P = [box(big, z, big, (-w/2-big/2, 0, -big/2), '#222222', 0), box(big, z, big, (w/2+big/2, 0, -big/2), '#222222', 0), box(w+.1, z, big, (0, 0, h/2), '#222222', 0), box(w+.1, z, big, (0, 0, -h/2-big), '#222222', 0)]
    P += [box(t, z, h, (0, 0, -h/2), '#222222', 0)] + [box(w, z, t, (0, 0, -h/2+h*k/3-t/2), '#222222', 0) for k in (1, 2)]
    random.seed(9)
    for i in range(16): P.append(leaf(random.uniform(.20, .34), .070, (random.uniform(.10, .72), .04, random.uniform(.35, 1.12)), (R(random.uniform(60, 120)), R(random.uniform(-60, 60)), R(random.uniform(-30, 30))), '#222222', .4))
    o = grp('TMP_gobo', P, SUNC, (0, R(15), 0), wn=False); o.visible_camera = False; return o
SUND = (.60, .62, -.43); SUNC = (2.02-.60*4.2/.62, -4.2, 2.08+.43*4.2/.62)
def lights(mode):
    """dựng đèn cho một lớp; áo của dịp lễ có thể thêm nguồn sáng riêng (nến, lò sưởi)"""
    light_mode(mode)
    if K('lights'): K('lights')(mode)
def light_mode(mode):
    for o in [o for o in bpy.data.objects if o.name.startswith('TMP_')]: bpy.data.objects.remove(o, do_unlink=True)
    if mode == 'evening': light_mode('night'); light('POINT', LAMP, (0, 0, 0), 34, (1, .68, .34), .05); [light('POINT', (f[0], -.16, f[2]), (0, 0, 0), 1.5, (1, .72, .40), .03) for f in FAIRY[::2]]; return
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
    w = bpy.data.worlds.new('w'); C.scene.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']
    def world(c, s): bg.inputs[0].default_value = (*c, 1); bg.inputs[1].default_value = s
    if mode in ('day', 'amb'):
        world((.88, .93, 1), .74); k = light('AREA', (-3.6, -6.4, 5.8), (0, 0, 0), 330, (1, .965, .91), 3.6, 3.0); look(k, (.3, -.5, 1.1))
    if mode in ('day', 'sun'):
        if mode == 'sun': world((0, 0, 0), 0)
        a = light('SUN', (0, 0, 6), (0, 0, 0), 3.6, (1, .86, .62), angle=R(.55)); a.rotation_euler = Vector(SUND).to_track_quat('-Z', 'Y').to_euler(); gobo()
        light('AREA', (WX, .45, WZ+WH/2), (R(-90), 0, 0), 60, (.84, .92, 1), WW, WH)
    if mode == 'night':
        world((.20, .27, .62), .20); light('AREA', (WX, .45, WZ+WH/2), (R(-90), 0, 0), 60, (.45, .60, 1), WW, WH)
        k = light('AREA', (3.4, -6.5, 5.5), (0, 0, 0), 46, (.46, .52, 1), 4, 3); look(k, (0, -.5, 1))
    elif mode == 'lamp':
        world((0, 0, 0), 0); light('POINT', LAMP, (0, 0, 0), 34, (1, .68, .34), .05)
        dp, en = K('fairylight', (.16, 1.5))
        for i in range(0, 16, 2): light('POINT', (FAIRY[i][0], -dp, FAIRY[i][2]), (0, 0, 0), en, (1, .72, .40), .03)
    elif mode == 'flash':
        world((0, 0, 0), 0); light('AREA', (WX, .30, WZ+WH/2), (R(-90), 0, 0), 120, (1, 1, 1), WW, WH)
def camera(aspect, cx=0, width=W-.55, el=9.5, yaw=0, tz=1.62, fov=21):
    d = width/2/math.tan(R(fov)/2); c = bpy.data.cameras.new('c'); c.sensor_fit = 'HORIZONTAL'; c.angle = R(fov); o = bpy.data.objects.new('cam', c); C.collection.objects.link(o)
    o.location = (cx+d*math.sin(R(yaw))*math.cos(R(el)), -d*math.cos(R(yaw))*math.cos(R(el)), tz+d*math.sin(R(el))); look(o, (cx, -.25, tz)); C.scene.camera = o; return o
def engine(spp, denoise=True):
    s = C.scene; s.render.engine = 'CYCLES'; p = C.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
    for d in p.devices: d.use = d.type == 'METAL'
    s.cycles.device = 'GPU'; s.cycles.samples = spp; s.cycles.use_denoising = denoise; s.cycles.max_bounces = 8; s.cycles.diffuse_bounces = 5; s.cycles.use_adaptive_sampling = True
    s.view_settings.view_transform = 'Khronos PBR Neutral'; s.view_settings.look = 'None'; s.view_settings.exposure = 0

if __name__ == '__main__' and '--' in sys.argv and sys.argv[sys.argv.index('--')+1] == 'preview':
    # xem thử đúng như web sẽ trộn: preview OUT_PREFIX lớp1,lớp2 W H SPP [width= tz= el= cx= yaw= set=]  -> OUT_PREFIX.<lớp>.npy (tuyến tính)
    import numpy as np
    a = sys.argv[sys.argv.index('--')+2:]; out, modes = a[0], a[1].split(','); w, h, spp = int(a[2]), int(a[3]), int(a[4]); ex = dict(q.split('=') for q in a[5:] if '=' in q); st = ex.pop('set', '')
    build(st); [setattr(bpy.data.objects[n], 'hide_render', True) for n in (FEST[st].get('alt', {}) if st else {}) if n in bpy.data.objects]; engine(spp); s = C.scene; s.render.resolution_x = w; s.render.resolution_y = h; s.render.resolution_percentage = 100; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '16'; camera(w/h, **{k: float(v) for k, v in ex.items()})
    for m in modes:
        lights(m); s.render.filepath = out+'.exr'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(out+'.exr'); px = np.empty(w*h*4, np.float32); im.pixels.foreach_get(px); np.save('%s.%s.npy' % (out, m), px.reshape(h, w, 4)[::-1, :, :3].astype(np.float16)); bpy.data.images.remove(im)
    print('OK', out, modes)
