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
    P = [wall(1.02, HT, WALL, (WX-WW/2, WX+WW/2, WZ, WZ+WH)), wall(0, 1.02, WALL2)]
    for sx in (-1, 1):
        for z0, z1, m in ((0, 1.02, WALL2), (1.02, HT, WALL)):
            bm = bmesh.new(); bm.faces.new([bm.verts.new((sx*W/2, y, z)) for y, z in ((0, z0), (-D, z0), (-D, z1), (0, z1))]); P.append(fin(bm, m, smooth=False))
    P += [box(W, .035, .05, (0, -.0175, 1.0), TRIM, .012), box(W, .05, .13, (0, -.025, 0), TRIM, .015)]
    for sx in (-1, 1): P += [box(.05, D, .13, (sx*(W/2-.025), -D/2, 0), TRIM, .015), box(.035, D, .05, (sx*(W/2-.0175), -D/2, 1.0), TRIM, .012)]
    # lòng cửa sổ
    for sx in (-1, 1): P.append(box(.03, .3, WH+.06, (WX+sx*(WW/2+.015), .15, WZ-.03), TRIM, 0))
    P += [box(WW+.06, .3, .03, (WX, .15, WZ+WH), TRIM, 0), box(WW+.06, .3, .03, (WX, .15, WZ-.03), TRIM, 0)]
    grp('shell', P, wn=False)
    # sàn gỗ: từng thanh một, so le
    random.seed(7); P = [box(W, D, .02, (0, -D/2, -.0275), '#D9A873', 0)]; n = 11; dy = D/n; tone = ['#F3CFA6', '#EFC799', '#F5D5B0', '#EDC394', '#F1CBA0']
    for i in range(n):
        x = -W/2 - random.random()*1.6
        while x < W/2:
            L = 1.5+random.random()*.9; a, b = max(x, -W/2), min(x+L, W/2)
            if b-a > .02: P.append(box(b-a-.005, dy-.005, .03, ((a+b)/2, -dy*(i+.5), -.03), random.choice(tone), .004, 1))
            x += L
    grp('floor', P)
    P = [cyl(1, .03, (0, 0, 0), '#FFF6EE', b=.012, seg=72), cyl(.9, .034, (0, 0, 0), '#FFC9BC', b=.006, seg=72), cyl(.8, .038, (0, 0, 0), '#FFF6EE', b=.006, seg=72)]
    for p in P: p.scale = (1.72, .92, 1)
    grp('rug', P, (-.35, -1.72, 0))
def window():
    f = .085; P = [box(WW+.2, .09, .1, (0, 0, -.1), TRIM, .02), box(WW+.36, .24, .06, (0, -.08, -.14), TRIM, .022), box(WW+.2, .09, .1, (0, 0, WH), TRIM, .02)]
    for sx in (-1, 1): P.append(box(.1, .09, WH, (sx*(WW/2+.05), 0, 0), TRIM, .02))
    P += [box(f*.62, .05, WH, (0, .06, 0), TRIM, .012), box(WW, .05, f*.62, (0, .06, WH*.60), TRIM, .012)]
    grp('window', P, (WX, 0, WZ))
    # rèm: hai cánh vén
    def cur(sx):
        bm = bmesh.new(); n, k = 66, 14; w = .52; g = []
        for j in range(k+1):
            t = j/k; z = -t*2.18; pinch = 1-.52*math.exp(-((t-.60)/.20)**2)
            g.append([bm.verts.new((sx*(w*pinch*(i/n)-.05), -.045*math.cos(i/n*math.pi*11)*(.55+.45*t)*pinch-.03, z)) for i in range(n+1)])
        for a, b in zip(g, g[1:]):
            for i in range(n): bm.faces.new((a[i], a[i+1], b[i+1], b[i]))
        o = fin(bm, '#FFF3F0'); 
        z = -.60*2.18; tie = box(.30, .1, .05, (sx*.10, -.035, z-.03), CORAL, .02)
        return [o, tie]
    x = WW/2+.30
    grp('curtainL', cur(1), (WX-x, -.265, WZ+WH+.30), wn=False); grp('curtainR', cur(-1), (WX+x, -.265, WZ+WH+.30), wn=False)
    grp('rod', [tube([(-1.24, 0, 0), (1.24, 0, 0)], .02, OAK2), ball(.045, .045, .045, (-1.26, 0, 0), OAK2), ball(.045, .045, .045, (1.26, 0, 0), OAK2)] + [box(.03, .26, .03, (sx*1.12, .13, -.015), OAK2, .008) for sx in (-1, 1)], (WX, -.265, WZ+WH+.31))
def bench():
    w, d, h = 1.96, .66, .52; P = [box(w, d, h-.06, (0, 0, .06), TRIM, .03), box(w-.1, d-.1, .07, (0, 0, 0), '#C9D2F0', .01)]
    for i in (-1, 1): P += [box(w/2-.08, .03, h-.20, (i*(w/4-.005), -d/2, .14), '#F3F5FF', .02), ball(.022, .022, .022, (i*.10, -d/2-.03, h*.62), SUN)]
    P.append(box(w-.04, d-.03, .14, (0, 0, h), '#FFB9A8', .065, 5))
    grp('bench', P, (WX, -.36, 0))
    grp('pillow', [box(.42, .16, .37, (0, 0, 0), '#FFD86B', .078, 6)], (WX-.66, -.345, h+.125), (R(-11), R(6), R(5)))
@fine(1.7)
def cat():
    O, WH_, DK = '#F9A552', '#FFF8EF', '#E27F2E'; L, A = Vector((WX+.24, -.41, .655)), (0, 0, R(-6)); MX = Matrix.Translation(L) @ Euler(A).to_matrix().to_4x4(); at = lambda x, y, z: tuple(MX @ Vector((x, y, z)))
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
    P = [box(.60, .022, .88, (0, -.013, 0), '#F0503F', .022), box(.50, .07, .60, (0, -.055, .05), PAPER, .012), box(.50, .078, .075, (0, -.057, .625), '#D43C2E', .016)]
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
    for i in range(3): P += [box(.56, .03, .235, (w/2-.40, -d/2+.065, .10+i*.262), '#EEF1FE', .02), box(.15, .025, .024, (w/2-.40, -d/2+.045, .205+i*.262), SUN, .01)]
    for y in (-1, 1): P.append(cyl(.038, h-.07, (-w/2+.13, y*(d/2-.13), 0), OAK2, r2=.052, b=.01, seg=24))
    P.append(box(.04, d-.34, .08, (-w/2+.13, 0, h-.17), OAK2, .012))
    grp('desk', P, (-.62, -.68, 0)); return h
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
    P = [lathe([(0, 0), (.058, 0), (.064, .01), (.086, .205), (.088, .21), (0, .21)], m='#E9B98C'), lathe([(.090, .205), (.094, .215), (.090, .232), (.066, .275), (.02, .288), (0, .288)], m='#FFFFFF'), cyl(.0125, .20, (.012, 0, .24), CORAL, b=.002, seg=18, rot=(0, R(9), 0))]
    P.append(lathe([(.0868, .188), (.0885, .2), (.0868, .206)], m='#FFF2DF'))
    random.seed(3)
    for i in range(20):
        a = i*2.399; zz = .018+.052*((i*7) % 11)/11; rr = .058+(.086-.064)*(zz-.01)/.195+.0005; P.append(ball(.0145, .0145, .0145, (rr*math.cos(a), rr*math.sin(a), zz), '#5B3527', u=14, v=10))
    grp('tea', P, (X+1.27, Y+.24, z)); QL[0] = 1.0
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
    for q, (x, y, a) in enumerate(((-.02, 0, 8), (.17, -.045, -14))): P += T([box(.105, .27, .026, (0, 0, 0), '#FFFFFF', .012, 4), box(.098, .26, .010, (0, 0, .024), PINK, .004), tube([(-.052, -.035, .022), (-.040, -.055, .070), (.040, -.055, .070), (.052, -.035, .022)], .017, PINK), ball(.017, .013, .013, (0, -.060, .082), SUN)], (x, y, 0), (0, 0, R(a)))
    grp('slippers', P, (.17, -1.24, .0385))
    grp('switch', [box(.085, .012, .125, (0, -.006, 0), TRIM, .006), box(.038, .012, .058, (0, -.013, .034), '#EEF1FE', .006, rot=(R(-7), 0, 0))], (.93, 0, 1.30))
def cabinet():
    w, d, h = 1.30, .56, .80; P = [box(w, d, h-.12, (0, 0, .12), TRIM, .03), box(w+.05, d+.04, .05, (0, 0, h), OAK, .02)]
    for i in range(2):
        for s in (-1, 1): P += [box(w/2-.055, .03, .285, (s*(w/4-.006), -d/2, .165+i*.315), ('#FFD9CF', '#EEF1FE')[(i+(s > 0)) % 2], .02), ball(.024, .024, .024, (s*(w/4), -d/2-.03, .31+i*.315), OAK2)]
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
    pts.append((x1, -.045, 3.40)); P.append(tube(pts, .0055, '#7C88B8', res=2)); Q = []
    for i in range(16):
        t = (i+.5)/16; f = t*n; u = f-int(f); x = x0+(x1-x0)*t; z = 3.40-.20*math.sin(math.pi*u)-.045; FAIRY.append((x, -.05, z))
        P.append(cyl(.011, .026, (x, -.05, z+.018), '#7C88B8', b=.003, seg=12)); Q.append(ball(.026, .026, .031, (x, -.05, z), '#FFF4DA', u=16, v=12))
    grp('wire', P); grp('bulbs', Q)
def shelf():
    x, w, d, h = SH['x'], SH['w'], SH['d'], SH['h']; t = .05; P = [box(w, .025, h-.06, (0, d/2-.0125, .04), '#F6DDBE', .004)]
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
    for i, c in enumerate(('#5B8CFF', '#FF8A70', '#35C08B', '#FFC94A', '#A48BFF')):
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
    z = SH['z'][1]+t; P = [box(.46, .33, .27, (-.25, 0, 0), '#BFD0FF', .04), box(.46, .335, .05, (-.25, 0, .235), '#9DB2F2', .016), box(.14, .012, .05, (-.25, -.168, .12), '#FFFFFF', .008), box(.42, .33, .20, (.26, 0, 0), '#FFD9CF', .03), box(.36, .28, .13, (.25, 0, .205), '#FFF1C7', .024), box(.12, .012, .045, (.26, -.168, .075), '#FFFFFF', .008)]
    grp('boxes', P, (x, y, z)); z = SH['z'][0]+t
    P = [box(.94, .32, .10, (0, 0, 0), '#FF9FB6', .02), box(.86, .30, .075, (-.03, .01, .105), '#FFFFFF', .02), box(.90, .31, .09, (.01, 0, .185), '#8FE0BE', .02), box(.62, .27, .07, (-.10, .01, .28), '#FFE08A', .02)]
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
    N, N2 = '#4757C8', '#3543A4'; P = [lathe([(0, 0), (.120, 0), (.131, .008), (.127, .098), (0, .098)], m=N2, seg=60), box(.41, .41, .022, (0, 0, .098), N, .008, 4, rot=(0, 0, R(45))), cyl(.0175, .010, (0, 0, .120), SUN, b=.004, seg=30)]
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
@fine(1.5)
def gift(w, h, c1, c2, bow=1):
    P = [box(w, w, h*.76, (0, 0, 0), c1, .016), box(w*1.07, w*1.07, h*.24, (0, 0, h*.76), c1, .016), box(w*.18, w*1.085, h*1.004, (0, 0, 0), c2, .004), box(w*1.085, w*.18, h*1.004, (0, 0, 0), c2, .004)]
    if not bow: return P
    # nơ: hai vòng ruy băng dẹt có lỗ thật, nút thắt giữa, hai đuôi xoè
    for q in (-1, 1):
        lp = tube([(q*w*(.25+.235*math.cos(k*math.pi/5)), 0, h+w*(.135+.125*math.sin(k*math.pi/5)+.035*math.cos(k*math.pi/5))) for k in range(10)], .030*w/.25, c2, cyclic=True, res=14); lp.scale = (1, 1.75, 1); lp.rotation_euler = (0, 0, R(q*9)); P.append(lp)
        P.append(tube([(q*.02*w, -.03*w, h+.05*w), (q*.17*w, -.15*w, h+.055*w), (q*.30*w, -.30*w, h+.018*w)], .024*w/.25, c2, taper=[.8, 1.1, 1.0]))
    P.append(ball(.092*w, .125*w, .092*w, (0, 0, h+.085*w), c2)); return P
def fest_newyear():
    gold = M('#FFC02E', .18, coat=.8); D = []
    for i, ch in enumerate('2027'): q = balloon_text(ch, .96, gold); q.location += Vector((-1.62+i*.62, (i % 2)*.03, 0)); q.rotation_euler.z = R((6, -5, 4, -6)[i]); grp('digit%d' % i, [q], (-.05, -1.31, .004), wn=False)
    # dây cờ chữ phía trên bảng: chữ do web viết, đổi theo ngôn ngữ
    P, n, x0, dx = [], 17, -1.90, .160; pal = [CORAL, SUN, '#35C08B', BLUE, PINK, LILAC]; pts = []
    for i in range(n+2): x = x0+(i-1)*dx; pts.append((x, -.055, 3.415-.085*math.sin(math.pi*i/(n+1))))
    P.append(tube(pts, .006, '#7C88B8', res=2))
    for i in range(n):
        x, _, z = pts[i+1]; w, h = .146, .205; a = R((i-(n-1)/2)*-.55)
        P.append(ext([(-w/2, 0), (w/2, 0), (w/2, -h*.64), (0, -h), (-w/2, -h*.64)], .012, pal[i % 6], (x, -.070, z+.004), (0, a, 0), b=.004)); P.append(box(w*1.03, .017, .020, (x, -.064, z-.010), '#FFFFFF', .005, rot=(0, a, 0)))
    grp('garland', P); decal('garland', n*dx, .30, (x0-dx/2, -.071, 3.13))
    global GARLAND; GARLAND = [[round((pts[i+1][0]-(x0-dx/2))/(n*dx), 4), round((pts[i+1][2]-3.13)/.30, 4)] for i in range(n)]
    # mũ tiệc cho mèo và heo
    cm = Matrix.Translation((WX+.24, -.41, .655)) @ Euler((0, 0, R(-6))).to_matrix().to_4x4()
    grp('hatcat', hat(.155, .058, CORAL, '#FFF1CE', tuple(cm @ Vector((-.262, -.118, .182+.098))), (R(6), R(-9), 0)), wn=False)
    grp('hatpig', hat(.20, .076, BLUE, '#FFFFFF', (2.24-.095, -.35-.030, .85+.432), (R(4), R(-17), 0)), wn=False)
    # bóng bay tròn buộc ở góc rèm
    P = []
    for i, (x, y, z, c, k) in enumerate(((-4.02, -.62, 2.55, CORAL, .20), (-3.72, -.74, 2.86, SUN, .19), (-4.10, -.80, 3.02, BLUE, .185), (-3.80, -.56, 2.34, '#35C08B', .165))):
        P += [ball(k, k, k*1.18, (x, y, z), M(c, .22, coat=.6)), cyl(.018, .022, (x, y, z-k*1.18-.018), c, r2=.004, b=0, seg=14), tube([(x, y, z-k*1.2), (x*.55-1.75, y*.6-.24, z-.75), (-3.92, -.52, 1.30), (-3.93, -.50, .98)], .0035, '#FFFFFF')]
    grp('balloons', P)
    grp('gift1', gift(.25, .22, LILAC, SUN), (-2.36, -.44, .655), (0, 0, R(14)))
    grp('gift2', gift(.34, .30, CORAL, '#FFFFFF', 0) + T(gift(.22, .18, '#35C08B', SUN), (.03, .01, .30), (0, 0, R(24))), (.98, -.62, 0), (0, 0, R(-12)))
    # pháo giấy trên bàn
    P = T([cyl(.012, .22, (0, 0, 0), BLUE, r2=.055, b=.003, seg=72), cyl(.0555, .012, (0, 0, .212), SUN, b=.003, seg=72)], (0, 0, .055), (0, R(68), 0)); grp('popper', P, (-1.42, -1.03, .98), (0, 0, R(-24)))
    # giấy vụn rắc trên bàn và sàn
    random.seed(27); P = []
    for i in range(96):
        desk_ = i < 34; x = random.uniform(-1.95, .75) if desk_ else random.uniform(-4.1, 4.1); y = random.uniform(-1.14, -.92) if desk_ else random.uniform(-2.35, -1.24); z = .9815 if desk_ else (.0055 if abs(x+.35) > 1.75 or y > -.85 else .0405)
        P.append(box(random.uniform(.022, .040), random.uniform(.014, .024), .0025, (x, y, z), random.choice(pal), 0, 1, (R(random.uniform(-5, 5)), R(random.uniform(-7, 7)), random.random()*6.28)))
    grp('confetti', P, wn=False)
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
FEST['newyear'] = dict(build=fest_newyear, hide=['stool', 'slippers', 'paperball'], follow=dict(hatcat='cathead', hatpig='piggy'))
def build(which=''):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global C; C = bpy.context; _M.clear(); FAIRY.clear(); BOOK.clear(); PIVOT.clear(); DECAL.clear()
    shell(); window(); bench(); cat(); plant(); board(); clock(); calendar(); cork(); on_desk(desk()); stool(); piggy(cabinet()); shelf(); backpack(); bits(); fairy(); decals()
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
    for o in [o for o in bpy.data.objects if o.name.startswith('TMP_')]: bpy.data.objects.remove(o, do_unlink=True)
    if mode == 'evening': lights('night'); light('POINT', LAMP, (0, 0, 0), 34, (1, .68, .34), .05); [light('POINT', (f[0], -.16, f[2]), (0, 0, 0), 1.5, (1, .72, .40), .03) for f in FAIRY[::2]]; return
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
        for i in range(0, 16, 2): light('POINT', (FAIRY[i][0], -.16, FAIRY[i][2]), (0, 0, 0), 1.5, (1, .72, .40), .03)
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
    build(st); engine(spp); s = C.scene; s.render.resolution_x = w; s.render.resolution_y = h; s.render.resolution_percentage = 100; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '16'; camera(w/h, **{k: float(v) for k, v in ex.items()})
    for m in modes:
        lights(m); s.render.filepath = out+'.exr'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(out+'.exr'); px = np.empty(w*h*4, np.float32); im.pixels.foreach_get(px); np.save('%s.%s.npy' % (out, m), px.reshape(h, w, 4)[::-1, :, :3].astype(np.float16)); bpy.data.images.remove(im)
    print('OK', out, modes)
