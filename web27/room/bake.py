# -*- coding: utf-8 -*-
"""Nướng ánh sáng và xuất ra tệp nhẹ cho web.

  blender -b -P bake.py -- base OUTDIR [SIZE] [SPP]             phòng gốc (chạy trước, sinh thêm OUTDIR/base.blend)
  blender -b -P bake.py -- bare OUTDIR                          chỗ bị đồ vật che: dùng để vùng dưới chân đồ không đen kịt khi đồ nhảy lên
  blender -b -P bake.py -- re amb,sun OUTDIR [SIZE] [SPP]       nướng lại vài lớp của phòng gốc, giữ nguyên lưới và UV
  blender -b -P bake.py -- fest TÊN OUTDIR [SIZE] [SPP]         đồ trang trí của một dịp lễ, dùng lại OUTDIR/base.blend
  blender -b -P bake.py -- room TÊN OUTDIR [SIZE] [SPP]         dịp lễ khoác áo mới cho cả phòng (FEST[...]['room']): nướng nguyên căn, không cần phòng gốc
  blender -b -P bake.py -- re lamp,flash OUTDIR [SIZE] [SPP] TÊN  nướng lại vài lớp của căn phòng riêng đó

Ra: <gói>.<lớp>.npy (ảnh tuyến tính), <gói>.npz + <gói>.json (lưới). Lớp: amb sun night lamp flash;
gói nào có hoa văn vẽ tay thì thêm col = màu; gói lễ có thêm occ = căn phòng tối/sáng đi bao nhiêu khi có đồ trang trí (bóng đổ, ánh hắt)."""
import sys, os, json, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from mathutils import Vector
import room
a = sys.argv[sys.argv.index('--')+1:]; FEST = a[1] if a[0] == 'fest' else ''; ROOM = a[1] if a[0] == 'room' else ''; BARE = a[0] == 'bare'; RE = a[1].split(',') if a[0] == 're' else None; a = a[2:] if FEST or RE or ROOM else a[1:]
if RE and len(a) > 3: ROOM = a[3]
OUT = a[0]; SIZE = int(a[1]) if len(a) > 1 else (1024 if FEST else 2048); SPP = int(a[2]) if len(a) > 2 else 512; PK = FEST or ROOM or 'base'
os.makedirs(OUT, exist_ok=True); R = math.radians
# mật độ điểm ảnh: đồ nhỏ, nhìn gần cần nét hơn tường; món có hoa văn vẽ tay (mèo, quả địa cầu, mũ tiệc) cần nét nhất
DENS = dict(shell=.50, floor=.62, rug=.60, window=.8, curtainL=.72, curtainR=.72, rod=.9, bench=.80, desk=.95, cabinet=1.0, shelf=.85, board=.62, cork=.72, stool=1.15, plant=1.0, pillow=1.0,
            cat=3.6, piggy=2.0, lamp=1.9, laptop=1.7, notebook=1.8, paper=1.8, tea=2.4, pencup=2.0, phone=2.0, calendar=1.35, clock=1.7, globe=1.6, slip=2.0, slipbase=1.6, cap=1.5, binders=1.2, cup=1.8, vase=1.8, backpack=1.4, pencil=1.8, boxes=1.0, bigbooks=.9, wire=1.0, bulbs=1.5, cathead=5.4, cattail=3.6, lamphead=2.0, laptoplid=1.5, coin=2.2, globeball=5.6, cactus=2.0, basket=1.1, paperball=1.2, slippers=1.5, switch=1.4, cable=1.0,
            digit0=1.0, digit1=1.0, digit2=1.0, digit3=1.0, garland=1.0, balloons=.8, gift1=1.2, gift2=1.1, hatcat=4.2, hatpig=4.2, popper=1.8, confetti=.6, house=1, gear=1, shield=1, bulb=1, glass=1)
GLOSS = dict(piggy=.42, cup=.9, tea=.35, clock=.25, globe=.2, globeball=.35, vase=.4, phone=.4, laptop=.2, stool=.12, plant=.10, lamp=.2, lamphead=.3, coin=.9, laptoplid=.2, cactus=.15, digit0=1.0, digit1=1.0, digit2=1.0, digit3=1.0, balloons=.8, popper=.4, hatcat=.2, hatpig=.2, gear=.35, shield=.3, bulb=.8, glass=.5, house=.1)
# chỉ đồ đứng yên mới được bỏ mặt khuất; món nào có cử động thì giữ đủ mặt, xoay kiểu gì cũng không lộ lỗ
FIXED = ('floor', 'rug', 'window', 'bench', 'board', 'desk', 'cabinet', 'shelf', 'rod', 'wire', 'bulbs', 'cable', 'switch', 'boxes', 'bigbooks', 'binders', 'cork', 'calendar', 'clock', 'garland') + tuple('book%d' % i for i in range(10))
if FEST or ROOM:                            # mỗi dịp lễ khai báo thêm mật độ, độ bóng, và món nào chỉ xoay trong mặt tường nên bỏ được lưng
    _c = room.FEST[FEST or ROOM]; DENS.update(_c.get('dens', {})); GLOSS.update(_c.get('gloss', {})); FIXED = FIXED + tuple(_c.get('fixed', ()))
dirs = [Vector((math.sin(R(y))*math.cos(R(e)), -math.cos(R(y))*math.cos(R(e)), math.sin(R(e)))) for y in range(-60, 61, 15) for e in (-4, 8, 20, 34, 48)]

MARGIN = float(os.environ.get('MARGIN', 0))      # lề giữa các mảnh UV, tính bằng điểm ảnh
save = lambda n, x: np.save(os.path.join(OUT, '%s.%s.npy' % (PK, n)), x); BL = os.path.join(OUT, (ROOM or 'base')+'.blend')
def weld(tri, uv, P, A3, A2, thick):
    """hàn vụn: mảnh UV mảnh hơn vài điểm ảnh sẽ lem màu, nên nhập nó vào mảnh lớn kề bên bằng đúng phép chiếu của mảnh đó"""
    nt = len(tri); par = list(range(nt)); ed = {}
    def f(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for t in range(nt):
        for i in range(3): a, b = int(tri[t, i]), int(tri[t, (i+1) % 3]); ed.setdefault((a, b) if a < b else (b, a), []).append((t, i, a < b))
    nb = []
    for v in ed.values():
        for x in range(len(v)-1):
            (t, i, s1), (u, j, s2) = v[x], v[x+1]; a, b = uv[t, i], uv[t, (i+1) % 3]; c, d = (uv[u, j], uv[u, (j+1) % 3]) if s1 == s2 else (uv[u, (j+1) % 3], uv[u, j])
            if abs(a-c).max() < 2e-5 and abs(b-d).max() < 2e-5: par[f(t)] = f(u)
            else: nb.append((t, u))
    g = np.array([f(t) for t in range(nt)]); ids, inv = np.unique(g, return_inverse=True); n = len(ids); k = math.sqrt(A3.sum()/max(A2.sum(), 1e-9)); ar = np.zeros(n); np.add.at(ar, inv, A2); lo = np.full((n, 2), 1e9); hi = -lo
    for c in range(3): np.minimum.at(lo, inv, uv[:, c]); np.maximum.at(hi, inv, uv[:, c])
    th = ar/np.maximum((hi-lo).max(1), 1e-9)*k; pr = [(inv[t], inv[u]) for t, u in nb if inv[t] != inv[u]]
    cp = np.arange(n); e = np.array(sorted({(min(q), max(q)) for q in pr})).reshape(-1, 2)      # mảnh nào dính liền khối nào: khối mỏng (nẹp tường, thanh gỗ) thì lấy mặt rộng nhất của chính nó làm gốc
    while len(e):
        m = np.minimum(cp[e[:, 0]], cp[e[:, 1]]); new = cp.copy(); np.minimum.at(new, e[:, 0], m); np.minimum.at(new, e[:, 1], m); new = new[new]
        if (new == cp).all(): break
        cp = new
    mx = np.zeros(n); np.maximum.at(mx, cp, th); root = np.where(th > np.minimum(thick, mx[cp]*.35), np.arange(n), -1); done = 0; fit = {}; od = np.argsort(inv, kind='stable'); st = np.searchsorted(inv[od], np.arange(n+1)); of = lambda a: od[st[a]:st[a+1]]
    adj = {}
    for t, u in nb: adj.setdefault(inv[t], set()).add(u); adj.setdefault(inv[u], set()).add(t)
    for _ in range(8):                                                          # cạnh vát có nhiều nấc: nhập dần từng nấc vào mặt lớn, tới khi hết vụn
        link = {}; new = False
        for a, b in pr:
            for x, y in ((a, b), (b, a)):
                if root[x] < 0 and root[y] >= 0: link.setdefault(x, {}); link[x][root[y]] = link[x].get(root[y], 0)+1
        if not link: break
        for a, c in link.items():
            s = of(a); best = None; sg_ = lambda w: ((w[:, 1, 0]-w[:, 0, 0])*(w[:, 2, 1]-w[:, 0, 1])-(w[:, 2, 0]-w[:, 0, 0])*(w[:, 1, 1]-w[:, 0, 1])).sum()/2
            for b in c:
                if b not in fit: m = of(b)[::max(1, len(of(b))//400)]; fit[b] = (np.linalg.lstsq(np.c_[P[m].reshape(-1, 3), np.ones(len(m)*3)], uv[m].reshape(-1, 2), rcond=None)[0], np.sign(sg_(uv[of(b)])))
                v = (np.c_[P[s].reshape(-1, 3), np.ones(len(s)*3)]@fit[b][0]).reshape(-1, 3, 2); q = sg_(v)*fit[b][1]*k*k/max(A3[s].sum(), 1e-12)
                if best is None or q > best[0]: best = (q, b, v)
            if best[0] < .30:                                                   # quá dốc so với mặt lớn, hoặc gập ngược
                if th[a] > thick*.35: continue                                  # đủ rộng thì giữ ô riêng
                b = max(c, key=c.get); u = np.array([t for t in adj[a] if root[inv[t]] == b]); X = P[u].reshape(-1, 3); Y = P[s].reshape(-1, 3); best = (0, b, uv[u].reshape(-1, 2)[((Y[:, None]-X[None])**2).sum(-1).argmin(1)].reshape(-1, 3, 2))     # sợi mảnh: gấp nó sát vào mép mặt lớn
            root[a] = best[1]; uv[s] = best[2]; done += 1; new = True
        if not new: break
    return done
def view_uv(q, small, thick=.03):
    """mảnh rất nhỏ (váy lá thông, quả châu, viên gạch, hạt cườm): chiếu thẳng theo hướng nhìn thay vì trải từng mặt.
    Mỗi mảnh chỉ còn hai ô trong tấm UV (mặt trước, mặt sau) nên tấm ảnh dành được chỗ cho những mặt lớn. Trả về tỉ lệ đã quy hết ra mét"""
    me = q.data; nv, nl, nt = len(me.vertices), len(me.loops), len(me.polygons); co = np.empty(nv*3, 'f4'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); lv = np.empty(nl, 'i4'); me.loops.foreach_get('vertex_index', lv); tri = lv.reshape(-1, 3); assert len(tri) == nt
    uv = np.empty(nl*2, 'f4'); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2).astype('f8'); P = co[tri].astype('f8'); n = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); A3 = np.linalg.norm(n, axis=1)/2
    par = np.arange(nv)                                                        # nối các đỉnh thành từng mảnh rời
    while True:
        m = np.minimum.reduce(par[tri], axis=1); new = par.copy(); [np.minimum.at(new, tri[:, k], m) for k in range(3)]; new = new[new]
        if (new == par).all(): break
        par = new
    lo = np.full((nv, 3), 1e9); hi = -lo; np.minimum.at(lo, par, co); np.maximum.at(hi, par, co); size = (hi-lo).max(1); sm = size[par[tri[:, 0]]] < small; A2 = np.abs((uv[:, 1, 0]-uv[:, 0, 0])*(uv[:, 2, 1]-uv[:, 0, 1])-(uv[:, 2, 0]-uv[:, 0, 0])*(uv[:, 1, 1]-uv[:, 0, 1]))/2
    big = ~sm
    if big.any(): u = uv[big]; w_ = weld(tri[big], u, P[big], A3[big], A2[big], thick); uv[big] = u; A2 = np.abs((uv[:, 1, 0]-uv[:, 0, 0])*(uv[:, 2, 1]-uv[:, 0, 1])-(uv[:, 2, 0]-uv[:, 0, 0])*(uv[:, 1, 1]-uv[:, 0, 1]))/2
    k = math.sqrt(A3[big].sum()/max(A2[big].sum(), 1e-9)) if big.any() else 1; uv *= k
    if sm.any():
        t = R(12); X, U, D = np.array((1, 0, 0)), np.array((0, math.sin(t), math.cos(t))), np.array((0, -math.cos(t), math.sin(t))); front = n@D >= 0; g = par[tri[:, 0]]; ids, inv = np.unique(g[sm], return_inverse=True); c = P[sm]; x, y = c@X, c@U; lx = np.full(len(ids), 1e9); ly = lx.copy(); np.minimum.at(lx, inv, x.min(1)); np.minimum.at(ly, inv, y.min(1)); f = front[sm][:, None]
        x, y = x-lx[inv][:, None], y-ly[inv][:, None]; w = size[ids]+.004; cols = max(1, int(math.sqrt(len(ids)))); ox = (np.arange(len(ids)) % cols)*small*2.2; oy = (np.arange(len(ids))//cols)*small*2.2; s_ = np.where(f, 1.0, .42)
        uv[sm] = np.stack([x*s_+np.where(f, 0, small*1.1)+ox[inv][:, None], y*s_+oy[inv][:, None]+50], -1)
    me.uv_layers[0].data.foreach_set('uv', uv.reshape(-1).astype('f4'))
def flat_uv(q):
    """thảm trải sàn: chiếu từ trên xuống, bông tuyết đan dùng chung ánh sáng với mặt thảm ngay bên dưới"""
    me = q.data; uv = me.uv_layers[0].data
    for p in me.polygons:
        for i in p.loop_indices: v = me.vertices[me.loops[i].vertex_index].co; uv[i].uv = (v.x, v.y+(0 if p.normal.z > .3 else 9))
SMALL = dict(tea=.03, cookies=.045, piggy=.05, cathead=.03, cat=.03, globe=.04, cap=.04, cup=.04, clock=.05, laptop=.02, notebook=.03, phone=.02, lamp=.04, lamphead=.03, pencup=.05, hearth=.115, garland=.17, wreath=.17, mantelfir=.17, tree=.11, candles2=.085, candles1=.05, candles3=.05, candles4=.05, candles5=.05, lantern=.045, sprig=.17, sleigh=.20, flakes=.30, winlights=.05)
if ROOM: SMALL.update(room.FEST[ROOM].get('small', {}))
RIDE = {}                                                                       # hoa văn dán trên mặt phẳng (gạch bông, chiếu hoa): không nướng riêng, dùng chung ánh sáng với mặt nằm dưới
def riders(q):
    """tách hoa văn khỏi mặt nền: mặt ngửa lớn nhất là nền, mọi mặt ngửa còn lại là hoa văn"""
    me = q.data; up = [p.index for p in me.polygons if p.normal.z > .9]; big = max(up, key=lambda i: me.polygons[i].area); mz = {me.polygons[i].material_index for i in up}; z0 = me.vertices[me.polygons[big].vertices[0]].co.z; tiny = {i for i in up if i != big and min(me.vertices[v].co.z for v in me.polygons[i].vertices) > z0+1e-5}
    if not tiny: return
    o = q.copy(); o.data = me.copy(); o.name = 'R_'+q.name[2:]; bpy.context.scene.collection.objects.link(o); o.hide_render = True
    for ob, drop in ((q, tiny), (o, set(range(len(me.polygons)))-tiny)): bm = bmesh.new(); bm.from_mesh(ob.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in drop], context='FACES'); bm.to_mesh(ob.data); bm.free()
    RIDE[q.name[2:]] = o
def ride_uv():
    for nm, o in RIDE.items():
        me = bpy.data.objects['B_'+nm].data; up = [p for p in me.polygons if p.normal.z > .9]; p = max(up, key=lambda p: p.area); d = me.uv_layers[0].data; X = np.array([[*me.vertices[me.loops[i].vertex_index].co[:2], 1] for i in p.loop_indices]); M_ = np.linalg.lstsq(X, np.array([d[i].uv[:] for i in p.loop_indices]), rcond=None)[0]
        if not o.data.uv_layers: o.data.uv_layers.new(name='bk')
        for i, l in enumerate(o.data.loops): o.data.uv_layers[0].data[i].uv = np.array([*o.data.vertices[l.vertex_index].co[:2], 1])@M_
def prepare(objs):
    """áp modifier, bỏ mặt không bao giờ thấy, trải UV chung một tấm, tam giác hoá"""
    C = bpy.context; ready = []
    for o in objs:
        C.view_layer.update(); dg = C.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.transform(o.matrix_world); nm = o.name
        bm = bmesh.new(); bm.from_mesh(me); kill = {f for f in bm.faces if nm in FIXED and max(f.normal.dot(d) for d in dirs) < .02}
        if nm in FIXED and nm != 'window': kill |= {f for f in bm.faces if all(v.co.y > -.0005 for v in f.verts)}
        if nm == 'floor': kill |= {f for f in bm.faces if f.normal.z < .3 and all(v.co.y > -room.D+.02 for v in f.verts)}
        bmesh.ops.delete(bm, geom=list(kill), context='FACES'); bm.to_mesh(me); bm.free()
        q = bpy.data.objects.new('B_'+nm, me); C.scene.collection.objects.link(q)
        if nm not in ('shell', 'confetti', 'digit0', 'digit1', 'digit2', 'digit3', 'cat', 'cathead', 'cattail', 'globeball'): md = q.modifiers.new('wn', 'WEIGHTED_NORMAL'); md.weight = 100; md.keep_sharp = True
        if not me.uv_layers: me.uv_layers.new(name='bk')
        ready.append(q)
    for o in objs: bpy.data.objects.remove(o, do_unlink=True)
    if ROOM: [riders(q) for q in ready if q.name[2:] in room.FEST[ROOM].get('flat', ())]
    for q in ready:
        bpy.ops.object.select_all(action='DESELECT'); q.select_set(True); C.view_layer.objects.active = q
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=R(66), island_margin=0, area_weight=.2, correct_aspect=True, scale_to_bounds=False)
        bpy.ops.mesh.quads_convert_to_tris(quad_method='BEAUTY', ngon_method='BEAUTY'); bpy.ops.object.mode_set(mode='OBJECT')      # chia tam giác SAU khi trải UV, để không sinh mảnh mỏng hơn một điểm ảnh
        me = q.data; nm = q.name[2:]
        if ROOM:                                                               # căn phòng riêng gộp cả đồ lễ vào một tấm: phải gọn số mảnh
            t0 = time.time(); flat_uv(q) if nm == 'rug' else view_uv(q, SMALL.get(nm, .07), .040/DENS.get(nm, 1)); t0 = time.time()-t0; t0 > 2 and print('UV chậm', nm, round(t0, 1), 's')
            for l in me.uv_layers[0].data: l.uv = l.uv*(DENS.get(nm, 1.15 if nm.startswith('book') else 1)*.1)
            if nm == 'floor':                                                  # tấm lót dưới các thanh sàn: gần như không thấy, cho ít điểm ảnh thôi
                for p in me.polygons:
                    if max(me.vertices[v].co.z for v in p.vertices) < -.006:
                        for i in p.loop_indices: me.uv_layers[0].data[i].uv = me.uv_layers[0].data[i].uv*.12+Vector((0, 300))
            continue
        uv = me.uv_layers[0].data; A3 = sum(p.area for p in me.polygons); A2 = 0
        for p in me.polygons: x, y, z = [uv[i].uv for i in p.loop_indices]; A2 += abs((y.x-x.x)*(z.y-x.y)-(z.x-x.x)*(y.y-x.y))/2
        k = math.sqrt(A3/max(A2, 1e-9))*(DENS.get(nm, 1.15 if nm.startswith('book') else 1))*.1
        for l in uv: l.uv = l.uv*k
    bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in ready]; C.view_layer.objects.active = ready[0]
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(udim_source='CLOSEST_UDIM', rotate=True, scale=True, margin_method='FRACTION', margin=(MARGIN or (7.0 if SIZE > 1500 else 9.0 if SIZE > 900 else 6.0))/SIZE, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    fill = sum(abs((uv[1].x-uv[0].x)*(uv[2].y-uv[0].y)-(uv[2].x-uv[0].x)*(uv[1].y-uv[0].y))/2 for q in ready for d in (q.data.uv_layers[0].data,) for p in q.data.polygons for uv in ([d[i].uv for i in p.loop_indices],)); print('UV phủ %.3f' % fill); ride_uv()
    assert fill > .30, 'tấm UV quá thưa: giảm lề hoặc tăng SIZE'
    return ready
def white_eye(m, src=None):
    """mắt nhìn thấy vật màu trắng, tia dội tiếp theo vẫn gặp màu thật (nên ánh hắt giữa các món đồ không đổi)"""
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0])
    if src: nt.links.new(src, mx.inputs[6])
    else: mx.inputs[6].default_value = (*m['alb'], 1)
    mx.inputs[7].default_value = (1, 1, 1, 1); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
def split_albedo(ready, sz):
    """Tách màu khỏi ánh sáng. Vật liệu một màu: màu đi theo từng đỉnh lưới. Vật liệu có hoa văn (mèo, quả địa cầu, mũ tiệc):
    màu nằm riêng trong tấm <gói>.col. Các lớp ánh sáng nhờ vậy chỉ còn sáng tối: cạnh luôn sắc, không lem màu,
    và web chiếu thêm được đèn thật (có bóng đổ) lên mọi món đồ."""
    new = [m for m in bpy.data.materials if m.node_tree and 'alb' not in m and m.node_tree.nodes.get('Principled BSDF')]; art = [m for m in new if m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].is_linked]
    for m in new:
        m['alb'] = [1.0, 1.0, 1.0] if m in art else list(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value)[:3]
        if m not in art: white_eye(m)
    obj = [q for q in ready if any(m in art for m in q.data.materials)]
    if obj:
        s = bpy.context.scene.cycles; old = s.samples; s.samples = 24; x = bake(obj, 'col', sz).astype('f4'); s.samples = old; a = x[..., 3:4] > .5; save('col', np.concatenate([np.where(a, x[..., :3], 1), a], -1).astype('f2'))
    for m in art: white_eye(m, m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].links[0].from_socket)
    return bool(obj)
def bake(ready, mode, sz):
    """một lớp ánh sáng -> mảng tuyến tính sz x sz. Món có nhiều bản đặt cùng một chỗ (con số cuối của năm) thì lần lượt từng bản đứng ra"""
    alt = room.FEST[ROOM].get('alt', {}) if ROOM else {}; ob = {o.name[2:]: o for o in ready}; al = [ob[n] for n in alt if n in ob]; ready = [o for o in ready if o not in al]
    C = bpy.context; im = bpy.data.images.new('bk_%s_%d' % (mode, sz), sz, sz, float_buffer=True, alpha=True); im.colorspace_settings.name = 'Non-Color'; ms = {m for q in ready for m in q.data.materials if m}
    for m in bpy.data.materials:
        if not m.node_tree: continue
        n = m.node_tree.nodes.get('BK') or m.node_tree.nodes.new('ShaderNodeTexImage'); n.name = 'BK'; n.image = im if m in ms else None; m.node_tree.nodes.active = n
    room.C = C; room.lights('amb' if mode == 'col' else mode); bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in ready]; C.view_layer.objects.active = ready[0]
    go = lambda clear: bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, use_clear=clear) if mode == 'col' else bpy.ops.object.bake(type='COMBINED', use_clear=clear)
    old = [(o, o.hide_render) for o in al]; [setattr(o, 'hide_render', True) for o in al]
    if ready: go(True)
    for k, o in enumerate(al):                                                  # bản thay thế: cất bản chính, chỉ nướng nó
        main = bpy.data.objects.get('B_'+alt[o.name[2:]]); h = main.hide_render; main.hide_render = True; o.hide_render = False; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); C.view_layer.objects.active = o; go(not ready and k == 0); o.hide_render = True; main.hide_render = h
    [setattr(o, 'hide_render', h) for o, h in old]
    if mode == 'col': im.update()
    px = np.empty(sz*sz*4, np.float32); im.pixels.foreach_get(px); bpy.data.images.remove(im); print('BAKED', PK, mode, sz); return px.reshape(sz, sz, 4)[::-1].astype(np.float16)
def mesh_out(ready, extra):
    C = bpy.context; V, I, parts = [], [], []; S = 5.0
    for q in [x for y in ready for x in ([y, RIDE[y.name[2:]]] if y.name[2:] in RIDE else [y])]:
        ev = q.evaluated_get(C.evaluated_depsgraph_get()); me = ev.to_mesh(); me.calc_loop_triangles(); uv = me.uv_layers[0].data; cn = me.corner_normals; seen = {}; ride = q.name.startswith('R_'); al = [[round(math.sqrt(max(0, min(1, x)))*255) for x in m['alb']] for m in q.data.materials]; i0 = len(I); lo = [1e9]*3; hi = [-1e9]*3
        for t in me.loop_triangles:
            for li in t.loops:
                co = me.vertices[me.loops[li].vertex_index].co; n = cn[li].vector; u = uv[li].uv
                key = (round(co.x/S*32767), round(co.z/S*32767), round(-co.y/S*32767), round(u.x*65535), round((1-u.y)*65535), round(n.x*100), round(n.z*100), round(-n.y*100), *al[t.material_index])
                if key not in seen: seen[key] = len(V); V.append(key)
                I.append(seen[key])
                for k, c in enumerate((co.x, co.z, -co.y)): lo[k] = min(lo[k], c); hi[k] = max(hi[k], c)
        nm = q.name[2:]
        if ride: parts[-1]['c'] = len(I)-parts[-1]['i']; ev.to_mesh_clear(); continue
        parts.append(dict(n=nm, i=i0, c=len(I)-i0, lo=[round(x, 4) for x in lo], hi=[round(x, 4) for x in hi], g=GLOSS.get(nm, 0))); ev.to_mesh_clear()
    np.savez(os.path.join(OUT, PK+'.npz'), V=np.array(V, np.int32), I=np.array(I, np.uint32)); json.dump(dict(scale=S, parts=parts, decal=room.DECAL, pivot=room.PIVOT, **extra), open(os.path.join(OUT, PK+'.json'), 'w')); print('MESH', PK, len(V), 'v', len(I)//3, 'tri')
def cycles():
    room.C = bpy.context; room.engine(SPP, False); s = bpy.context.scene; s.cycles.use_adaptive_sampling = False; bk = s.render.bake
    for k, v in dict(use_pass_direct=True, use_pass_indirect=True, use_pass_diffuse=True, use_pass_glossy=False, use_pass_transmission=False, use_pass_emit=True, margin=0).items(): setattr(bk, k, v)      # không nới lề ở đây: Blender nới từng món một, món sau sẽ lem lên món trước; pack.py lấp chỗ trống sau
    if ROOM: s.cycles.sample_clamp_indirect = 2.5; s.cycles.sample_clamp_direct = 12; s.cycles.diffuse_bounces = 4; s.cycles.max_bounces = 6      # nhiều ngọn nến nhỏ: chặn đốm sáng lẻ

MOVE_NOT = FIXED + ('shell', 'curtainL', 'curtainR', 'confetti')
def solo(ready, sz):
    """ánh sáng phòng khi món đồ được nhấc lên khỏi chỗ đặt: dùng để mặt dưới, mặt sau không đen thui"""
    mv = [o for o in ready if o.name[2:] not in MOVE_NOT]; allm = [o for o in bpy.context.scene.objects if o.type == 'MESH']; old = [(o, o.hide_render, o.visible_shadow, o.visible_diffuse) for o in allm]
    for o in allm: o.hide_render = o not in mv; o.visible_shadow = o.visible_diffuse = False
    x = bake(mv, 'amb', sz)
    for o, h, a, b in old: o.hide_render = h; o.visible_shadow = a; o.visible_diffuse = b
    return x
def ghosts():
    # kệ có chỗ cho 10 cuốn sổ nhưng thường chỉ 4-6 lớp: các cuốn cuối không đổ bóng, để ngăn kệ trống không bị tối
    for o in bpy.context.scene.objects:
        if o.name in ('B_book6', 'B_book7', 'B_book8', 'B_book9', 'B_book5'): o.visible_shadow = o.visible_diffuse = False
STILL = ('shell', 'floor', 'rug', 'window', 'bench', 'board', 'desk', 'cabinet', 'hearth', 'shelf', 'cork')
def under(ready):
    """chỗ bị đồ vật che: chỉ giữ những món không bao giờ nhúc nhích"""
    keep = [o for o in ready if o.name[2:] in STILL]; old = [(o, o.hide_render) for o in ready]
    for o in ready: o.hide_render = o not in keep
    x = bake(keep, 'amb', 1280)
    for o, h in old: o.hide_render = h
    return x
def wear():
    """mở lại căn phòng riêng của một dịp lễ: nhớ lại áo và các ngọn lửa"""
    st = json.load(open(os.path.join(OUT, ROOM+'.state.json'))); room.wear(room.FEST[ROOM].get('skin')); room.FAIRY[:] = [tuple(q) for q in st['fairy']]; room.FLAME[:] = [tuple(q) for q in st['flame']]; room.FIRE[:] = [tuple(q) for q in st['fire']]; room.GLOW[:] = [tuple(q) for q in st.get('glow', [])]
if BARE:
    bpy.ops.wm.open_mainfile(filepath=BL); room.C = bpy.context; room.FAIRY[:] = [tuple(q) for q in json.load(open(os.path.join(OUT, 'state.json')))['fairy']]; SPP = 256; cycles()
    base = [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.name.startswith('B_')]; keep = [o for o in base if o.name[2:] in STILL]
    for o in base: o.hide_render = o not in keep
    save('bare', bake(keep, 'amb', 1280))
elif RE:
    bpy.ops.wm.open_mainfile(filepath=BL); room.C = bpy.context
    if ROOM: wear()
    else: room.FAIRY[:] = [tuple(q) for q in json.load(open(os.path.join(OUT, 'state.json')))['fairy']]
    cycles(); ghosts(); ready = [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.name.startswith('B_')]
    for m in RE: save(m, bake(ready, m, SIZE if m == 'amb' else SIZE//2))
elif ROOM:
    cfg = room.FEST[ROOM]; LAYERS = cfg.get('layers', ('lamp', 'flash', 'night', 'amb')); room.build(ROOM); room.C = bpy.context; ready = prepare([o for o in bpy.context.scene.objects if o.type == 'MESH']); cycles(); COL = split_albedo(ready, 2048 if SIZE > 1500 else SIZE); ghosts(); web = lambda x, y, z: [round(x, 4), round(z, 4), round(-y, 4)]
    json.dump(dict(fairy=room.FAIRY, flame=room.FLAME, fire=room.FIRE, glow=room.GLOW), open(os.path.join(OUT, ROOM+'.state.json'), 'w')); json.dump(dict(fairy=room.FAIRY, lamp=room.LAMP), open(os.path.join(OUT, 'state.json'), 'w'))
    for o in ready:
        if o.name[2:] in cfg.get('ghost', ()): o.visible_shadow = o.visible_diffuse = False
    bpy.ops.wm.save_as_mainfile(filepath=BL)
    mesh_out(ready, dict(col=COL, room=0 if cfg.get('plain') else 1, hide=[], follow=cfg.get('follow', {}), garland=room.GARLAND, fairy=[web(*q) for q in room.FAIRY], lamp=web(*room.LAMP), glow=[web(x, y, z)+[round(v, 3) for v in room.lin(c)[:3]]+[k] for x, y, z, c, k in room.GLOW], flame=[web(x, y, z)+[round(k, 3), who] for x, y, z, k, who in room.FLAME], fire=[web(x, y, z)+[w, h] for x, y, z, w, h in room.FIRE], steam=[web(*q) for q in room.STEAM], fizz=[web(*q) for q in room.FIZZ], disco=(web(*room.DISCO[:3])+[room.DISCO[3]] if room.DISCO else None), alt=cfg.get('alt', {}), layers=[m for m in ('amb', 'sun', 'night', 'lamp', 'flash') if m in LAYERS and not (m == 'flash' and cfg.get('plain'))]))
    for m in LAYERS: bpy.context.scene.cycles.samples = SPP if m == 'amb' else SPP*3; save(m, bake(ready, m, SIZE if m == 'amb' else SIZE//2))      # nến nhỏ và nhiều nên cần nhiều tia hơn
    bpy.context.scene.cycles.samples = 96; save('solo', solo(ready, 1280)); save('bare', under(ready))
elif not FEST:
    room.build(); room.C = bpy.context; ready = prepare([o for o in bpy.context.scene.objects if o.type == 'MESH']); cycles(); COL = split_albedo(ready, 2048 if SIZE > 1500 else SIZE)
    json.dump(dict(fairy=room.FAIRY, lamp=room.LAMP), open(os.path.join(OUT, 'state.json'), 'w')); ghosts(); bpy.ops.wm.save_as_mainfile(filepath=BL)
    for m in ('amb', 'sun', 'night', 'lamp', 'flash'): save(m, bake(ready, m, SIZE if m == 'amb' else SIZE//2))
    save('solo', solo(ready, 1280))
    mesh_out(ready, dict(col=COL, fairy=[[round(x, 4), round(z, 4), round(-y, 4)] for x, y, z in room.FAIRY], lamp=[room.LAMP[0], room.LAMP[2], -room.LAMP[1]]))
else:
    bpy.ops.wm.open_mainfile(filepath=BL); room.C = bpy.context; room.FAIRY[:] = [tuple(q) for q in json.load(open(os.path.join(OUT, 'state.json')))['fairy']]; room._M.clear(); room.DECAL.clear(); room.PIVOT.clear()
    base = [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.name.startswith('B_')]; cfg = room.FEST[FEST]; cycles(); ghosts(); half = 1024
    if FEST == 'icons':                                    # biểu tượng: chỉ cần ánh sáng phòng, không ảnh hưởng căn phòng
        cfg['build'](); ready = prepare([o for o in bpy.context.scene.objects if o.type == 'MESH' and not o.name.startswith('B_')]); COL = split_albedo(ready, SIZE); [setattr(o, 'hide_render', o.name not in ('B_shell', 'B_floor')) for o in base]
        save('amb', bake(ready, 'amb', SIZE)); mesh_out(ready, dict(col=COL, hide=[], follow={}, icon=1)); print('DONE', PK); sys.exit()
    bf = os.path.join(OUT, 'before.npy'); st = os.path.getmtime(BL)                                   # căn phòng lúc chưa có đồ lễ: dịp nào cũng như nhau, nướng một lần rồi nhớ
    before = np.load(bf).astype('f4') if os.path.exists(bf) and os.path.getmtime(bf) > st else bake(base, 'amb', half).astype('f4'); np.save(bf, before.astype('f2')); cfg['build'](); ready = prepare([o for o in bpy.context.scene.objects if o.type == 'MESH' and not o.name.startswith('B_')]); COL = split_albedo(ready, SIZE)
    for o in base:
        if o.name[2:] in cfg['hide']: o.hide_render = True
    for o in ready:
        if o.name[2:] in cfg.get('ghost', ()): o.visible_shadow = o.visible_diffuse = False                 # món bay lượn ngoài cửa sổ: không để lại bóng ở chỗ đứng yên
    keep = [o for o in base if not o.hide_render]; after = bake(keep, 'amb', half).astype('f4')
    save('occ', np.where(before[..., :3] > .004, after[..., :3]/np.maximum(before[..., :3], .004), 1).clip(0, 3).astype('f2'))      # theo từng màu, sáng lên tới 3 lần: xoá được cả bóng của món vừa cất đi
    for m in ('amb', 'sun', 'night', 'lamp', 'flash'): save(m, bake(ready, m, SIZE if m == 'amb' else SIZE//2))
    save('solo', solo(ready, 512))
    mesh_out(ready, dict(col=COL, hide=cfg['hide'], follow=cfg.get('follow', {}), garland=room.GARLAND, glow=[[round(x, 4), round(z, 4), round(-y, 4)]+[round(v, 3) for v in room.lin(c)[:3]]+[k] for x, y, z, c, k in room.GLOW]))
print('DONE', PK)
