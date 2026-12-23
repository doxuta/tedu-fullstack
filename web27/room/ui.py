# -*- coding: utf-8 -*-
"""Vẽ các mảnh giao diện bằng Blender:  blender -b -P ui.py -- OUT_DIR
board.png: tấm bảng xanh khung gỗ (nền menu, cắt 9 mảnh trong CSS) · bunting-<lễ>.png: dây trang trí ngang đầu trang."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, room
from mathutils import Vector
OUT = sys.argv[sys.argv.index('--')+1]; R = math.radians
def scene(w, h, px, spp=256, studio=False):
    """khung vẽ phẳng w x h mét, nền trong, đèn cùng kiểu với căn phòng"""
    C = bpy.context; room.engine(spp); s = C.scene; s.render.film_transparent = True; s.render.resolution_x = px; s.render.resolution_y = round(px*h/w)
    wd = bpy.data.worlds.new('w'); s.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes['Background']; bg.inputs[0].default_value = (.90, .94, 1, 1); bg.inputs[1].default_value = .72
    if studio:                                                                  # đồ mạ vàng cần có cảnh để phản chiếu: chân trời sáng, dưới tối, một dải sáng trên cao
        N, L = wd.node_tree.nodes, wd.node_tree.links; t, x, c = N.new('ShaderNodeTexCoord'), N.new('ShaderNodeSeparateXYZ'), N.new('ShaderNodeValToRGB'); L.new(t.outputs['Generated'], x.inputs[0]); mp = N.new('ShaderNodeMapRange'); mp.inputs[1].default_value = -1; mp.inputs[2].default_value = 1; L.new(x.outputs[2], mp.inputs[0]); L.new(mp.outputs[0], c.inputs[0]); L.new(c.outputs[0], bg.inputs[0]); e = c.color_ramp.elements
        e[0].position, e[0].color = 0, (.10, .07, .06, 1); e[1].position, e[1].color = 1, (.75, .82, 1, 1)
        for q, v in ((.40, (.20, .15, .14, 1)), (.49, (.55, .46, .40, 1)), (.55, (1.0, .95, .86, 1)), (.66, (.62, .62, .70, 1)), (.78, (1.0, 1.0, 1.0, 1))): k = e.new(q); k.color = v
        bg.inputs[1].default_value = 1.05
    k = room.light('AREA', (-2.4, -3.4, 3.4), (0, 0, 0), 175, (1, .965, .91), 1.6, 1.6); room.look(k, (0, 0, 0))
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.sensor_fit = 'HORIZONTAL'; c.ortho_scale = w; o = bpy.data.objects.new('cam', c); C.collection.objects.link(o); o.location = (0, -6, 0); o.rotation_euler = (R(90), 0, 0); s.camera = o
def render(name): bpy.context.scene.render.filepath = os.path.join(OUT, name+'.png'); bpy.ops.render.render(write_still=True); print('OK ui', name)
def fresh(): bpy.ops.wm.read_factory_settings(use_empty=True); room.C = bpy.context; room._M.clear()
def board(name='board', face='#1C6450', wood=('#EDBE8B', '#E8B682'), gold=False):
    """tấm bảng có khung gỗ, cắt 9 mảnh trong CSS; dịp lễ có thể thay màu mặt bảng và gỗ (frame-<tên>.webp)"""
    fresh(); wood = [metal(c) for c in wood] if gold else wood; w, f = 2.0, .20; room.box(w-.1, .03, w-.1, (0, .02, -w/2+.05), face, .01)
    for s in (-1, 1): room.box(f, .15, w, (s*(w-f)/2, -.02, -w/2), wood[0], .055, 4); room.box(w-2*f+.04, .148, f, (0, -.02, s*(w-f)/2-f/2), wood[1], .055, 4)
    scene(w+.004, w+.004, 640, studio=gold); render(name)
def bunting(name, pal, shape='flag', n=9, W=3.0, H=.52):
    """dây trang trí nối được liền mạch theo chiều ngang (một nhịp võng)"""
    import bmesh; fresh(); z0 = H/2-.045; sag = .13; f = lambda x: z0-sag*(1-(2*x/W)**2)
    room.tube([(W*(i/16-.5)*1.02, 0, f(W*(i/16-.5))) for i in range(17)], .0085, '#7C88B8', res=2); [room.ball(.034, .034, .034, (s*W/2, -.02, z0), '#FFC531') for s in (-1, 1)]
    for i in range(n):
        x = W*((i+.5)/n-.5); a = math.atan2(4*sag*2*x/W, W)*.9; w, h = W/n*.80, .285; bm = bmesh.new(); v = [(-w/2, 0), (w/2, 0), (w/2, -h*.62), (0, -h), (-w/2, -h*.62)]
        o = room.ext(v, .018, pal[i % len(pal)], (x, 0, f(x)+.004), (R(-3), -a+R((-1)**i*1.5), 0), b=.007); room.box(w*1.01, .024, .030, (x, .004, f(x)-.012), '#FFFFFF', .008, rot=(0, -a+R((-1)**i*1.5), 0))
    scene(W, H, 1200); render(name)
def bunting_noel(W=3.0, H=.52):
    """dây thông ngang đầu trang: cùng kiểu dây thông trên bảng, quả châu treo dưới, nơ đỏ đứng ngay chỗ nối hai nhịp"""
    fresh(); room.QL[0] = 1.7; z0 = H/2-.085; f = lambda x: z0-.075*(1-(2*x/W)**2); P = [(W*(i/24-.5)*1.10, 0, f(W*(i/24-.5)*1.10)) for i in range(25)]
    room.fir(P, 74, .068, .108, seed=5); pal = (room.RED, room.GOLD, room.CREAM, room.RED, room.GOLD, room.CREAM, room.RED, room.GOLD)
    for i, c in enumerate(pal):
        x = W*((i+.5)/8-.5); z = f(x)-.075; g = .052 if i % 2 == 0 else .043; room.tube([(x, -.02, z+.05), (x, -.02, z-.004)], .003, room.GOLD); room.cyl(.014, .020, (x, -.02, z-.018), room.GOLD, b=.003, seg=30); room.ball(g, g, g, (x, -.02, z-.018-g), room.M(c, .22, coat=.7), u=60, v=36)
        if i: x = W*(i/8-.5); room.ball(.0175, .0175, .021, (x, -.070, f(x)-.012), room.M('#FFC873', .4, emit=1.2), u=30, v=18)
    for q in (-1, 1): room.bow(.30, room.RED, (q*W/2, -.085, z0+.006), (0, 0, 0), .92)
    room.QL[0] = 1.0; scene(W, H, 1200); render('bunting-noel')
def metal(c, r=.24):
    m = room.M(c, r); m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = .92; return m
def bunting_nammoi(W=3.0, H=.52):
    """dây sao vàng đêm giao thừa: sao phồng, quả cầu gương nhỏ, hạt ngọc; bóng đèn nhỏ dọc dây"""
    import random; fresh(); room.QL[0] = 1.8; g = metal('#F2B53C'); z0 = H/2-.050; sag = .085; f = lambda x: z0-sag*(1-(2*x/W)**2); room.tube([(W*(i/24-.5)*1.02, 0, f(W*(i/24-.5)*1.02)) for i in range(25)], .0070, g, res=6)
    for i in range(12):
        x = W*((i+.5)/12-.5); L = (.115, .060, .150, .075)[i % 4]; z = f(x)-L; room.tube([(x, 0, f(x)), (x, 0, z)], .0026, g, res=5); k = i % 4
        if k == 0: room.star(.098, .050, g, (x, -.025, z-.070), (0, R((-1)**i*7), 0), b=.022, k=.52)
        elif k == 1: room.ball(.030, .030, .030, (x, 0, z-.026), room.M('#FFF2DC', .18, coat=.8), u=60, v=36)
        elif k == 2: room.ny_disco(x, 0, z-.048, .052); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects) if o.name.startswith('discorod')]; [setattr(o, 'name', 'mini%d' % i) for o in bpy.data.objects if o.name == 'disco']
        else: room.star(.060, .034, room.M('#FF7A6B', .3, coat=.6), (x, -.017, z-.045), (0, R(-9), 0), b=.014, k=.52)
        x = W*(i/12-.5); room.ball(.0150, .0150, .0180, (x, -.012, f(x)-.018), room.M('#FFD98A', .4, emit=1.6), u=30, v=18)
    room.QL[0] = 1.0; scene(W, H, 1200, studio=True); render('bunting-newyear')
def bunting_tet(W=3.0, H=.52):
    """dây hoa ngày Tết: đèn lồng nhỏ, bánh chưng, bao lì xì và chùm đào hồng xen nhau"""
    fresh(); room.QL[0] = 1.8; g = metal('#F2B53C'); z0 = H/2-.050; sag = .080; f = lambda x: z0-sag*(1-(2*x/W)**2); room.tube([(W*(i/24-.5)*1.02, 0, f(W*(i/24-.5)*1.02)) for i in range(25)], .0075, room.M('#C8281A', .5), res=6)
    def bunch(x, z, c, k, core): [room.blossom((x+a*k, -.03-.012*q, z+b*k), k*e, c[q % len(c)], (u, -1, w), q*1.3, core, .28) for q, (a, b, e, u, w) in enumerate(((0, 0, 1.0, 0, .15), (-1.25, .42, .80, -.45, .3), (1.18, .52, .84, .5, .3), (.35, -1.12, .66, .2, -.35), (-.62, -.98, .56, -.3, -.4)))]
    for i in range(12):
        x = W*((i+.5)/12-.5); k = i % 4; L = (.055, .020, .060, .020)[k]; z = f(x)-L; room.tube([(x, 0, f(x)), (x, 0, z)], .0026, g, res=5)
        if k == 0:
            r_ = .070; c_ = z-.070; room.ball(r_, r_, r_*.82, (x, -.01, c_), room.M('#E22B1C', .4, emit=.12, coat=.3), u=70, v=44)
            for a in range(8): b = 2*math.pi*a/8; room.tube([(x+r_*1.01*math.cos(b)*math.sin(R(t)), -.01+r_*1.01*math.sin(b)*math.sin(R(t)), c_+r_*.825*math.cos(R(t))) for t in range(12, 169, 13)], .0018, g, res=6)
            for q in (-1, 1): room.cyl(.027, .014, (x, -.01, c_+q*r_*.80-.007), g, b=.003, seg=44)
            for a in range(6): room.tube([(x+.006*math.cos(a), -.01, c_-r_*.84), (x+.012*math.cos(a), -.01+.004*math.sin(a), c_-r_*.84-.075)], .0030, room.M('#E22B1C', .6), res=5)
        elif k == 2: room.T(room.lixi(.098, .160), (x, -.012, z+.004), (0, R((-1)**(i//4)*5), 0))
        elif k == 1:                                                           # bánh chưng nhỏ buộc lạt
            w = .118; Q = [room.box(w, .056, w, (0, 0, -w), room.M('#4E9A3E', .6), .012)]+[room.box(.0085, .060, w+.005, (s*w*.19, 0, -w-.0025), '#E8EFBE', .001, 1) for s in (-1, 1)]+[room.box(w+.005, .060, .0085, (0, 0, -w/2+s*w*.19-.004), '#E8EFBE', .001, 1) for s in (-1, 1)]+[room.box(.040, .064, .040, (0, 0, -w/2-.020), room.M('#E22B1C', .6), .002, 1)]
            room.T(Q, (x, -.012, z-.012), (0, R((-1)**(i//4)*7), 0))
        else:
            for a, l_ in ((200, .10), (340, .10), (265, .085), (150, .07), (30, .07)): room.T([room.leaf(l_, .020, (0, 0, 0), (R(90), 0, 0), '#4FA24B', .1)], (x, -.010, z-.030), (0, R(-a+90), 0))
            bunch(x, z-.030, ('#FF8FAE', '#FF76A0', '#FFB3C8'), .050, '#F4436C')
    room.QL[0] = 1.0; scene(W, H, 1200, studio=True); render('bunting-tet')
def bunting_valentine(W=3.0, H=.52):
    """dây trái tim: tim phồng đỏ, hồng, vàng hồng; hoa hồng có lá; thư niêm phong"""
    fresh(); room.QL[0] = 1.8; g = metal('#E8A98A'); z0 = H/2-.050; sag = .080; f = lambda x: z0-sag*(1-(2*x/W)**2); room.tube([(W*(i/24-.5)*1.02, 0, f(W*(i/24-.5)*1.02)) for i in range(25)], .0070, g, res=6)
    for i in range(12):
        x = W*((i+.5)/12-.5); k = i % 4; L = (.055, .012, .060, .035)[k]; z = f(x)-L; room.tube([(x, 0, f(x)), (x, 0, z)], .0026, g, res=5); a = R((-1)**i*7)
        if k == 0: room.heart3(.078, room.M('#E3264F', .22, coat=.7), (x, -.01, z-.060), (0, a, 0), .55, 90, 60)
        elif k == 1:
            for b, l_ in ((205, .095), (335, .095), (265, .075)): room.T([room.leaf(l_, .022, (0, 0, 0), (R(90), 0, 0), '#4F9A52', .1)], (x, -.006, z-.040), (0, R(-b+90), 0))
            room.rose((x, -.020, z-.040), .066, '#C81E4A', (0, -1, .15), i, '#DB3560')
        elif k == 2:
            w, h = .150, .104; e = [room.box(w, .008, h, (0, 0, -h), '#FFF6EE', .003), room.ext([(-w/2+.002, 0), (w/2-.002, 0), (0, -h*.62)], .003, '#FFE4E6', (0, -.0065, -.002), b=0), room.heart3(.0185, room.M('#B01C45', .35, coat=.5), (0, -.012, -h*.52), (0, 0, 0), .45, 50, 34)]; room.T(e, (x, -.01, z), (0, a, 0))
        else: room.heart3(.060, room.M('#FF9DB6', .22, coat=.7) if i % 8 == 3 else g, (x, -.01, z-.046), (0, a, 0), .55, 80, 54)
    room.QL[0] = 1.0; scene(W, H, 1200, studio=True); render('bunting-valentine')
def piggy():
    """heo đất cho đầu phiếu học phí"""
    fresh(); room.piggy(0); C = bpy.context; room.engine(256); s = C.scene; s.render.film_transparent = True; s.render.resolution_x, s.render.resolution_y = 440, 410
    for o in list(bpy.data.objects):
        if o.name == 'vase': bpy.data.objects.remove(o, do_unlink=True)
    room.lights('amb'); room.camera(440/410, cx=2.255, width=.80, el=11, yaw=-9, tz=.285, fov=24); render('piggy')
what = sys.argv[sys.argv.index('--')+2:] or ['board', 'newyear']
if 'board' in what: board()
if 'frame-noel' in what: board('frame-noel', '#7E1720', ('#A66E40', '#9C6438'))
if 'piggy' in what: piggy()
if 'newyear' in what: bunting_nammoi()
if 'frame-newyear' in what: fresh(); board('frame-newyear', '#1F338F', ('#E9AE35', '#DFA22C'), True)
if 'noel' in what: bunting_noel()
if 'tet' in what: bunting_tet()
if 'frame-tet' in what: board('frame-tet', '#C62A1B', ('#E9AE35', '#DFA22C'), True)
if 'valentine' in what: bunting_valentine()
if 'frame-valentine' in what: board('frame-valentine', '#8E1739', ('#E8A98A', '#DD9A7A'), True)
