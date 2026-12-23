# -*- coding: utf-8 -*-
"""Vẽ các mảnh giao diện bằng Blender:  blender -b -P ui.py -- OUT_DIR
board.png: tấm bảng xanh khung gỗ (nền menu, cắt 9 mảnh trong CSS) · bunting-<lễ>.png: dây trang trí ngang đầu trang."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, room
from mathutils import Vector
OUT = sys.argv[sys.argv.index('--')+1]; R = math.radians
def scene(w, h, px, spp=256):
    """khung vẽ phẳng w x h mét, nền trong, đèn cùng kiểu với căn phòng"""
    C = bpy.context; room.engine(spp); s = C.scene; s.render.film_transparent = True; s.render.resolution_x = px; s.render.resolution_y = round(px*h/w)
    wd = bpy.data.worlds.new('w'); s.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes['Background']; bg.inputs[0].default_value = (.90, .94, 1, 1); bg.inputs[1].default_value = .72
    k = room.light('AREA', (-2.4, -3.4, 3.4), (0, 0, 0), 175, (1, .965, .91), 1.6, 1.6); room.look(k, (0, 0, 0))
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.sensor_fit = 'HORIZONTAL'; c.ortho_scale = w; o = bpy.data.objects.new('cam', c); C.collection.objects.link(o); o.location = (0, -6, 0); o.rotation_euler = (R(90), 0, 0); s.camera = o
def render(name): bpy.context.scene.render.filepath = os.path.join(OUT, name+'.png'); bpy.ops.render.render(write_still=True); print('OK ui', name)
def fresh(): bpy.ops.wm.read_factory_settings(use_empty=True); room.C = bpy.context; room._M.clear()
def board():
    fresh(); w, f = 2.0, .20; room.box(w-.1, .03, w-.1, (0, .02, -w/2+.05), '#1C6450', .01)
    for s in (-1, 1): room.box(f, .15, w, (s*(w-f)/2, -.02, -w/2), '#EDBE8B', .055, 4); room.box(w-2*f+.04, .148, f, (0, -.02, s*(w-f)/2-f/2), '#E8B682', .055, 4)
    scene(w+.004, w+.004, 640); render('board')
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
    room.fir(P, 74, .068, .108, seed=5); pal = (room.RED, room.GOLD, room.CREAM, room.GREEN, room.RED, '#3FA9F5', room.GOLD, room.RED)
    for i, c in enumerate(pal):
        x = W*((i+.5)/8-.5); z = f(x)-.075; g = .052 if i % 2 == 0 else .043; room.tube([(x, -.02, z+.05), (x, -.02, z-.004)], .003, room.GOLD); room.cyl(.014, .020, (x, -.02, z-.018), room.GOLD, b=.003, seg=30); room.ball(g, g, g, (x, -.02, z-.018-g), room.M(c, .22, coat=.7), u=60, v=36)
        if i: x = W*(i/8-.5); room.ball(.0175, .0175, .021, (x, -.070, f(x)-.012), room.M(('#FFC873', '#FF6A4D', '#FFC873', '#7FE0A8')[i % 4], .4, emit=.9), u=30, v=18)
    for q in (-1, 1): room.bow(.30, room.RED, (q*W/2, -.085, z0+.006), (0, 0, 0), .92)
    room.QL[0] = 1.0; scene(W, H, 1200); render('bunting-noel')
def piggy():
    """heo đất cho đầu phiếu học phí"""
    fresh(); room.piggy(0); C = bpy.context; room.engine(256); s = C.scene; s.render.film_transparent = True; s.render.resolution_x, s.render.resolution_y = 440, 410
    for o in list(bpy.data.objects):
        if o.name == 'vase': bpy.data.objects.remove(o, do_unlink=True)
    room.lights('amb'); room.camera(440/410, cx=2.255, width=.80, el=11, yaw=-9, tz=.285, fov=24); render('piggy')
what = sys.argv[sys.argv.index('--')+2:] or ['board', 'newyear']
if 'board' in what: board()
if 'piggy' in what: piggy()
if 'newyear' in what: bunting('bunting-newyear', [room.CORAL, room.SUN, '#35C08B', room.BLUE, room.PINK, room.LILAC, room.SUN, room.CORAL, '#35C08B'])
if 'noel' in what: bunting_noel()
