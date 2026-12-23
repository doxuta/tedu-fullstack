# -*- coding: utf-8 -*-
"""Nướng ánh sáng và xuất ra tệp nhẹ cho web.

  blender -b -P bake.py -- base OUTDIR [SIZE] [SPP]             phòng gốc (chạy trước, sinh thêm OUTDIR/base.blend)
  blender -b -P bake.py -- bare OUTDIR                          chỗ bị đồ vật che: dùng để vùng dưới chân đồ không đen kịt khi đồ nhảy lên
  blender -b -P bake.py -- re amb,sun OUTDIR [SIZE] [SPP]       nướng lại vài lớp của phòng gốc, giữ nguyên lưới và UV
  blender -b -P bake.py -- fest TÊN OUTDIR [SIZE] [SPP]         đồ trang trí của một dịp lễ, dùng lại OUTDIR/base.blend

Ra: <gói>.<lớp>.npy (ảnh tuyến tính), <gói>.npz + <gói>.json (lưới). Lớp: amb sun night lamp flash;
gói nào có hoa văn vẽ tay thì thêm col = màu; gói lễ có thêm occ = căn phòng tối/sáng đi bao nhiêu khi có đồ trang trí (bóng đổ, ánh hắt)."""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from mathutils import Vector
import room
a = sys.argv[sys.argv.index('--')+1:]; FEST = a[1] if a[0] == 'fest' else ''; BARE = a[0] == 'bare'; RE = a[1].split(',') if a[0] == 're' else None; a = a[2:] if FEST or RE else a[1:]
OUT = a[0]; SIZE = int(a[1]) if len(a) > 1 else (1024 if FEST else 2048); SPP = int(a[2]) if len(a) > 2 else 512; PK = FEST or 'base'
os.makedirs(OUT, exist_ok=True); R = math.radians
# mật độ điểm ảnh: đồ nhỏ, nhìn gần cần nét hơn tường; món có hoa văn vẽ tay (mèo, quả địa cầu, mũ tiệc) cần nét nhất
DENS = dict(shell=.50, floor=.62, rug=.60, window=.8, curtainL=.72, curtainR=.72, rod=.9, bench=.80, desk=.95, cabinet=1.0, shelf=.85, board=.62, cork=.72, stool=1.15, plant=1.0, pillow=1.0,
            cat=3.6, piggy=2.0, lamp=1.9, laptop=1.7, notebook=1.8, paper=1.8, tea=2.4, pencup=2.0, phone=2.0, calendar=1.35, clock=1.7, globe=1.6, slip=2.0, slipbase=1.6, cap=1.5, binders=1.2, cup=1.8, vase=1.8, backpack=1.4, pencil=1.8, boxes=1.0, bigbooks=.9, wire=1.0, bulbs=1.5, cathead=5.4, cattail=3.6, lamphead=2.0, laptoplid=1.5, coin=2.2, globeball=5.6, cactus=2.0, basket=1.1, paperball=1.2, slippers=1.5, switch=1.4, cable=1.0,
            digit0=1.0, digit1=1.0, digit2=1.0, digit3=1.0, garland=1.0, balloons=.8, gift1=1.2, gift2=1.1, hatcat=4.2, hatpig=4.2, popper=1.8, confetti=.6, house=1, gear=1, shield=1, bulb=1, glass=1)
GLOSS = dict(piggy=.42, cup=.9, tea=.35, clock=.25, globe=.2, globeball=.35, vase=.4, phone=.4, laptop=.2, stool=.12, plant=.10, lamp=.2, lamphead=.3, coin=.9, laptoplid=.2, cactus=.15, digit0=1.0, digit1=1.0, digit2=1.0, digit3=1.0, balloons=.8, popper=.4, hatcat=.2, hatpig=.2, gear=.35, shield=.3, bulb=.8, glass=.5, house=.1)
# chỉ đồ đứng yên mới được bỏ mặt khuất; món nào có cử động thì giữ đủ mặt, xoay kiểu gì cũng không lộ lỗ
FIXED = ('floor', 'rug', 'window', 'bench', 'board', 'desk', 'cabinet', 'shelf', 'rod', 'wire', 'bulbs', 'cable', 'switch', 'boxes', 'bigbooks', 'binders', 'cork', 'calendar', 'clock', 'garland') + tuple('book%d' % i for i in range(10))
if FEST:                                    # mỗi dịp lễ khai báo thêm mật độ, độ bóng, và món nào chỉ xoay trong mặt tường nên bỏ được lưng
    _c = room.FEST[FEST]; DENS.update(_c.get('dens', {})); GLOSS.update(_c.get('gloss', {})); FIXED = FIXED + tuple(_c.get('fixed', ()))
dirs = [Vector((math.sin(R(y))*math.cos(R(e)), -math.cos(R(y))*math.cos(R(e)), math.sin(R(e)))) for y in range(-60, 61, 15) for e in (-4, 8, 20, 34, 48)]

save = lambda n, x: np.save(os.path.join(OUT, '%s.%s.npy' % (PK, n)), x); BL = os.path.join(OUT, 'base.blend')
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
    for q in ready:
        bpy.ops.object.select_all(action='DESELECT'); q.select_set(True); C.view_layer.objects.active = q
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=R(66), island_margin=0, area_weight=.2, correct_aspect=True, scale_to_bounds=False)
        bpy.ops.mesh.quads_convert_to_tris(quad_method='BEAUTY', ngon_method='BEAUTY'); bpy.ops.object.mode_set(mode='OBJECT')      # chia tam giác SAU khi trải UV, để không sinh mảnh mỏng hơn một điểm ảnh
        me = q.data; uv = me.uv_layers[0].data; A3 = sum(p.area for p in me.polygons); A2 = 0
        for p in me.polygons: x, y, z = [uv[i].uv for i in p.loop_indices]; A2 += abs((y.x-x.x)*(z.y-x.y)-(z.x-x.x)*(y.y-x.y))/2
        nm = q.name[2:]; k = math.sqrt(A3/max(A2, 1e-9))*(DENS.get(nm, 1.15 if nm.startswith('book') else 1))*.1
        for l in uv: l.uv = l.uv*k
    bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in ready]; C.view_layer.objects.active = ready[0]
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(udim_source='CLOSEST_UDIM', rotate=True, scale=True, margin_method='FRACTION', margin=(7.0 if SIZE > 1500 else 9.0 if SIZE > 900 else 6.0)/SIZE, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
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
        s = bpy.context.scene.cycles; old = s.samples; s.samples = 24; x = bake(obj, 'col', sz).astype('f4'); s.samples = old; a = x[..., 3:4] > .5; save('col', np.where(a, x[..., :3], 1).astype('f2'))
    for m in art: white_eye(m, m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].links[0].from_socket)
    return bool(obj)
def bake(ready, mode, sz):
    """một lớp ánh sáng -> mảng tuyến tính sz x sz"""
    C = bpy.context; im = bpy.data.images.new('bk_%s_%d' % (mode, sz), sz, sz, float_buffer=True, alpha=True); im.colorspace_settings.name = 'Non-Color'; ms = {m for q in ready for m in q.data.materials if m}
    for m in bpy.data.materials:
        if not m.node_tree: continue
        n = m.node_tree.nodes.get('BK') or m.node_tree.nodes.new('ShaderNodeTexImage'); n.name = 'BK'; n.image = im if m in ms else None; m.node_tree.nodes.active = n
    room.C = C; room.lights('amb' if mode == 'col' else mode); bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in ready]; C.view_layer.objects.active = ready[0]
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, use_clear=True) if mode == 'col' else bpy.ops.object.bake(type='COMBINED', use_clear=True)
    if mode == 'col': im.update()
    px = np.empty(sz*sz*4, np.float32); im.pixels.foreach_get(px); bpy.data.images.remove(im); print('BAKED', PK, mode, sz); return px.reshape(sz, sz, 4)[::-1].astype(np.float16)
def mesh_out(ready, extra):
    C = bpy.context; V, I, parts = [], [], []; S = 5.0
    for q in ready:
        ev = q.evaluated_get(C.evaluated_depsgraph_get()); me = ev.to_mesh(); me.calc_loop_triangles(); uv = me.uv_layers[0].data; cn = me.corner_normals; seen = {}; al = [[round(math.sqrt(max(0, min(1, x)))*255) for x in m['alb']] for m in me.materials]; i0 = len(I); lo = [1e9]*3; hi = [-1e9]*3
        for t in me.loop_triangles:
            for li in t.loops:
                co = me.vertices[me.loops[li].vertex_index].co; n = cn[li].vector; u = uv[li].uv
                key = (round(co.x/S*32767), round(co.z/S*32767), round(-co.y/S*32767), round(u.x*65535), round((1-u.y)*65535), round(n.x*100), round(n.z*100), round(-n.y*100), *al[t.material_index])
                if key not in seen: seen[key] = len(V); V.append(key)
                I.append(seen[key])
                for k, c in enumerate((co.x, co.z, -co.y)): lo[k] = min(lo[k], c); hi[k] = max(hi[k], c)
        nm = q.name[2:]; parts.append(dict(n=nm, i=i0, c=len(I)-i0, lo=[round(x, 4) for x in lo], hi=[round(x, 4) for x in hi], g=GLOSS.get(nm, 0))); ev.to_mesh_clear()
    np.savez(os.path.join(OUT, PK+'.npz'), V=np.array(V, np.int32), I=np.array(I, np.uint32)); json.dump(dict(scale=S, parts=parts, decal=room.DECAL, pivot=room.PIVOT, **extra), open(os.path.join(OUT, PK+'.json'), 'w')); print('MESH', PK, len(V), 'v', len(I)//3, 'tri')
def cycles():
    room.C = bpy.context; room.engine(SPP, False); s = bpy.context.scene; s.cycles.use_adaptive_sampling = False; bk = s.render.bake
    for k, v in dict(use_pass_direct=True, use_pass_indirect=True, use_pass_diffuse=True, use_pass_glossy=False, use_pass_transmission=False, use_pass_emit=True, margin=5).items(): setattr(bk, k, v)
    bk.margin_type = 'EXTEND'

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
STILL = ('shell', 'floor', 'rug', 'window', 'bench', 'board', 'desk', 'cabinet', 'shelf', 'cork')
if BARE:
    bpy.ops.wm.open_mainfile(filepath=BL); room.C = bpy.context; room.FAIRY[:] = [tuple(q) for q in json.load(open(os.path.join(OUT, 'state.json')))['fairy']]; SPP = 256; cycles()
    base = [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.name.startswith('B_')]; keep = [o for o in base if o.name[2:] in STILL]
    for o in base: o.hide_render = o not in keep
    save('bare', bake(keep, 'amb', 1280))
elif RE:
    bpy.ops.wm.open_mainfile(filepath=BL); room.C = bpy.context; room.FAIRY[:] = [tuple(q) for q in json.load(open(os.path.join(OUT, 'state.json')))['fairy']]; cycles(); ghosts(); ready = [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.name.startswith('B_')]
    for m in RE: save(m, bake(ready, m, SIZE if m == 'amb' else SIZE//2))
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
