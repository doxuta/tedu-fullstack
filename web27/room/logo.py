# -*- coding: utf-8 -*-
"""Logo TEdu "Đèn sách", dựng trong Blender:

  blender -b -P logo.py -- OUT_DIR [cỡ] [mẫu] [tat,bat,noel,newyear,tet,valentine]

Chữ T là ngọn đèn bàn mọc lên từ cuốn sách mở, đặt trong một hốc nhỏ màu xanh đêm.
  logo-tat.png, logo-bat.png    cùng góc máy, cùng khối; web chồng hai ảnh lên nhau rồi cho đèn sáng
  mu-<dịp>.png                  món đội ở góc khối, nền trong, đặt theo cùng khung hình
Bản nét phẳng cho cỡ nhỏ, in một màu và biểu tượng tab nằm ở logo.svg, cùng tỉ lệ."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, room
from mathutils import Vector
A = sys.argv[sys.argv.index('--')+1:]; OUT = A[0]; PX = int(A[1]) if len(A) > 1 else 1024; SPP = int(A[2]) if len(A) > 2 else 256
WHAT = A[3].split(',') if len(A) > 3 else ['tat', 'bat']
R = math.radians; M, box, cyl, ball, lathe, tube, ext = (getattr(room, k) for k in ('M', 'box', 'cyl', 'ball', 'lathe', 'tube', 'ext'))
KHUNG, KHUNG_MU = 2.04, 3.06                # bề ngang khung hình: khối logo rộng 2; ảnh mũ rộng gấp rưỡi để chóp mũ không bị cắt
DEM, DEM2, VANG, SON = '#3650CF', '#2A40B4', '#FFC82E', '#F4553D'

def bez(p, n=14): return [tuple((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d for a, b, c, d in p) for t in [i/n for i in range(n+1)]]
def squircle(a=1.0, e=4.6, n=168):
    """đường biên bo mềm kiểu biểu tượng điện thoại, các điểm cách đều nhau"""
    P = [(math.copysign(abs(math.cos(t))**(2/e), math.cos(t))*a, math.copysign(abs(math.sin(t))**(2/e), math.sin(t))*a) for t in [2*math.pi*i/4000 for i in range(4001)]]
    L = [0]; [L.append(L[-1]+math.dist(p, q)) for p, q in zip(P, P[1:])]; out = []; j = 0
    for i in range(n):
        s = L[-1]*i/n
        while L[j+1] < s: j += 1
        k = (s-L[j])/(L[j+1]-L[j]); out.append((P[j][0]+(P[j+1][0]-P[j][0])*k, P[j][1]+(P[j+1][1]-P[j][1])*k))
    return out
def hoc(bat, vien=False):
    """khối logo: vỏ ngoài bo tròn, giữa khoét một hốc sâu, thành hốc lượn vào vách sau"""
    C0 = squircle(); n = len(C0); N = []
    for i in range(n):
        a, b = C0[i-1], C0[(i+1) % n]; t = (b[0]-a[0], b[1]-a[1]); l = math.hypot(*t); N.append((-t[1]/l, t[0]/l))        # pháp tuyến hướng vào trong
    q = lambda k: [math.pi/2*i/k for i in range(1, k+1)]
    ring = [(0, .34), (0, -.19)]+[(.105*(1-math.cos(a)), -.19-.11*math.sin(a)) for a in q(7)]+[(.118, -.300)]             # vỏ ngoài và mặt trước
    vo = len(ring)-1; ring += [(.118+.044*math.sin(a), -.256-.044*math.cos(a)) for a in q(6)]                              # mép trong
    ring += [(.172, -.04), (.186, .10)]+[(.186+.19*(1-math.cos(a)), .10+.19*math.sin(a)) for a in q(10)]
    if vien: ring = ring[:vo+4]                                                 # chỉ lấy phần viền trước, để hứng bóng của mũ
    bm = bmesh.new(); G = [[bm.verts.new((x+nx*d, y, z+nz*d)) for (x, z), (nx, nz) in zip(C0, N)] for d, y in ring]
    for k, (a, b) in enumerate(zip(G, G[1:])):
        for i in range(n): f = bm.faces.new((a[i], a[(i+1) % n], b[(i+1) % n], b[i])); f.material_index = 0 if k < vo else 1
    if not vien: bm.faces.new(G[0][::-1]).material_index = 0
    o = room.fin(bm, M(DEM, .46, coat=.25)); w = vach(bat); o.data.materials.append(w); m = o.modifiers.new('wn', 'WEIGHTED_NORMAL'); m.keep_sharp = True
    if not vien:                                                                # vách sau là một tấm phẳng riêng, không chung đỉnh với thành hốc nên không hiện vệt
        b2 = bmesh.new(); k, y = 1-ring[-1][0]+.03, ring[-1][1]-.0004; b2.faces.new([b2.verts.new((a*k, y, b*k)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); room.fin(b2, w, smooth=False)
    return o
def vach(bat):
    """vách trong của hốc. Đèn bật thì vùng dưới chao hửng sáng: vàng ấm sát vành chao, xuống dưới ngả xanh, tắt hẳn sau lưng cuốn sách"""
    m = bpy.data.materials.new('vach'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Base Color'].default_value = room.lin(DEM2); b.inputs['Roughness'].default_value = .62
    if not bat: return m
    def math_(op, a, c=None, d=None, clamp=False):
        k = N.new('ShaderNodeMath'); k.operation = op; k.use_clamp = clamp
        for i, v in enumerate((a, c, d)):
            if v is None: continue
            if isinstance(v, (int, float)): k.inputs[i].default_value = v
            else: L.new(v, k.inputs[i])
        return k.outputs[0]
    g = N.new('ShaderNodeNewGeometry'); x = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'], x.inputs[0]); z0, z1, w0, w1 = CHAO[0]+.02, -.40, CHAO[2]*.94, .90
    t = math_('DIVIDE', math_('SUBTRACT', z0, x.outputs[2]), z0-z1); w = math_('MULTIPLY_ADD', t, w1-w0, w0); u = math_('DIVIDE', math_('ABSOLUTE', x.outputs[0]), w)
    def smooth(v, a, c):                                                        # 0 ở a, 1 ở c
        k = N.new('ShaderNodeMapRange'); k.interpolation_type = 'SMOOTHSTEP'; L.new(v, k.inputs[0]); k.inputs[1].default_value = min(a, c); k.inputs[2].default_value = max(a, c); k.inputs[3].default_value, k.inputs[4].default_value = (0, 1) if a < c else (1, 0); return k.outputs[0]
    r = N.new('ShaderNodeValToRGB'); L.new(t, r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[0].color = 0, room.lin('#FFF1BC'); e[1].position, e[1].color = 1, room.lin('#4B67EE')
    for p_, c_ in ((.09, '#E9E6EA'), (.24, '#B4C2FF'), (.60, '#7890FF')): k = e.new(p_); k.color = room.lin(c_)
    s_ = math_('MULTIPLY', math_('MULTIPLY', smooth(u, 1.0, .86), smooth(t, -.02, .02)), smooth(t, 1.30, .85)); s_ = math_('MULTIPLY', s_, math_('SUBTRACT', 1.0, math_('MULTIPLY', t, .45)))
    L.new(r.outputs[0], b.inputs['Emission Color']); L.new(s_, b.inputs['Emission Strength']); return m
CHAO = (.232, .590, .700, .505)              # chân vành, đỉnh, bán kính vành, bán kính đỉnh
def chao(bat):
    """chao đèn: nét ngang của chữ T"""
    z0, z1, r0, r1 = CHAO
    P = [(0, z1)]+[(r1-.050+.056*math.sin(a), z1-.050+.050*math.cos(a)) for a in [R(i*11) for i in range(8)]]+[(r0-.004, z0+.030), (r0, z0), (r0-.030, z0), (r1-.036, z1-.055), (0, z1-.055)]
    o = lathe(P, m=thep(bat), seg=150); o.scale = (1, .42, 1)
    v = lathe([(r0-.03, z0-.022)]+[(r0+.006+.024*math.cos(a), z0+.005+(.027)*math.sin(a)) for a in [math.pi*(-.5+i/14) for i in range(15)]]+[(r0-.03, z0+.032)], m=M('#FFE7A0', .40, emit=1.25 if bat else 0, coat=.3), seg=150); v.scale = (1, .42, 1)
    return [o, v]
def thep(bat, than=False):
    """sơn vàng của đèn. Bật lên thì chao hồng lên từ trong, sáng nhất ở vành"""
    m = M(VANG, .40, coat=.35)
    if not bat: return m
    m = m.copy(); N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Emission Color'].default_value = room.lin('#FFBE1E')
    if than: b.inputs['Emission Strength'].default_value = .26; return m
    g, x, k = N.new('ShaderNodeNewGeometry'), N.new('ShaderNodeSeparateXYZ'), N.new('ShaderNodeMapRange'); L.new(g.outputs['Position'], x.inputs[0]); L.new(x.outputs[2], k.inputs[0])
    k.inputs[1].default_value, k.inputs[2].default_value, k.inputs[3].default_value, k.inputs[4].default_value = CHAO[0], CHAO[1], .50, .06; L.new(k.outputs[0], b.inputs['Emission Strength']); return m
def sach():
    """cuốn sổ mở: bìa đỏ, hai xấp giấy cong, dải ruy băng vàng"""
    tilt, y, up = R(15), -.33, .085; P = []
    for s in (-1, 1):
        top = bez(((.004, .13, .42, .700), (-.560, -.395, -.392, -.455))); bot = bez(((.700, .42, .15, .004), (-.592, -.535, -.555, -.705)))
        P.append(ext([(s*a, b) for a, b in (top+bot)][::s], .40, M('#FFFDF6', .70), (0, 0, 0), b=.016))
        t2 = bez(((.004, .15, .43, .742), (-.692, -.545, -.522, -.572))); b2 = bez(((.750, .43, .15, .004), (-.640, -.590, -.610, -.765)))
        P.append(ext([(s*a, b) for a, b in (t2+b2)][::s], .44, M(SON, .46, coat=.3), (0, -.02, 0), b=.014))
        for f in (.33, .66): P.append(tube([(s*a[0], -.0005, a[1]*(1-f)+b[1]*f) for a, b in list(zip(top, bot[::-1]))[1:-1]], .0028, '#CDD5E8', res=6))       # mép giấy nhiều lớp
        for i, (a, b) in enumerate(((.20, .56), (.17, .60), (.21, .50))):                                     # dòng kẻ trên giấy
            pts = [(s*(a+(b-a)*k/8), .085+i*.105, 0) for k in range(9)]; zz = lambda x: min(top, key=lambda q: abs(q[0]-abs(x)))[1]
            P.append(tube([(p[0], p[1], zz(p[0])+.002) for p in pts], .0062, '#C9D3EC', res=6))
    P.append(ext([(-.030, .02), (.030, .02), (.034, -.17), (.002, -.135), (-.030, -.17)], .014, M(VANG, .5), (.10, -.030, -.690), (0, R(-5), 0), b=.004))
    room.T(P, (0, y, up), (tilt, 0, 0)); return P
def dung(bat):
    """thân đèn cùng màu với chao, nên hai nét ghép lại đọc ra ngay chữ T. Thân cũng là cây bút chì, ngòi chấm đúng khe sách"""
    hoc(bat); chao(bat); V = (0, -.17); q = .108                                # thân đèn đứng ngay trên khe sách
    cyl(q, .62, (*V, -.335), thep(bat, True), b=.004, seg=80); lathe([(0, -.150), (.012, -.148), (q*.36, -.098)], (*V, -.335), M('#22306F', .45, coat=.3), 60); lathe([(q*.36, -.098), (q, .001), (0, .001)], (*V, -.335), M('#FBE3BC', .60, emit=.22 if bat else 0), 80); so = sach()
    if bat:
        k = room.light('AREA', (0, -.12, .195), (0, 0, 0), 11, (1, .93, .72), 1.05, .34); k.data.shape = 'ELLIPSE'
        cl = bpy.data.collections.new('nhan-sang'); [cl.objects.link(o) for o in so]; k.light_linking.receiver_collection = cl      # đèn chỉ rọi cuốn sách; thân đèn giữ nguyên màu vàng để chữ T không bị chìm vào quầng sáng
def mu(k):
    """món đội ở góc trên bên trái của khối, cùng kiểu với món trong căn phòng của dịp đó.
    Khối logo chỉ hứng bóng, không hiện ra; món đội đứng hẳn phía trước để góc khối khuất trọn trong mũ"""
    o = hoc(False, True); o.is_shadow_catcher = True; X, Z, a = -.70, .77, R(-30)
    if k == 'noel': room.T(room.santa((0, 0, 0), (0, 0, 0), .300, .60, -1), (X+.10, -.66, Z+.02), (R(5), R(-27), 0), 1)
    elif k == 'newyear':                                                        # nón giấy vàng sọc kem, vành lông trắng
        at, rot = (X+.05, -.66, Z+.02), (R(5), a, 0); room.hat(.58, .270, '#FFBE22', '#FFF6E0', at, rot); room.T([tube([(.290*math.cos(i*math.pi/9), .290*math.sin(i*math.pi/9), 0) for i in range(18)], .072, '#FFFFFF', cyclic=True, res=10)], at, rot)
    elif k == 'valentine': room.heart3(.345, M('#E3264F', .34, coat=.5), (X+.02, -.42, Z-.03), (0, R(-19), 0), .62, 80, 50); room.heart3(.200, M('#FF8FAB', .34, coat=.5), (X+.44, -.44, Z+.19), (0, R(17), 0), .62, 70, 44)
    else:
        P = []; hoa = k != 'tet'; L = [(0, 0, .235, 0, .10, 0), (-.30, -.17, .175, -.55, -.15, 1), (.31, .13, .185, .5, .35, 2), (.05, .285, .140, .05, .7, 3), (-.235, .200, .130, -.6, .5, 1), (.18, -.235, .120, .35, -.5, 2)]
        for i, (x, z, q, u, w, c) in enumerate(L):
            at = (X+x+.03, -.40-.05*(i == 0), Z+z)
            P.append(room.rose(at, q*.92, ('#E3264F', '#FF8FAB', '#FFE4EA', '#FF8FAB')[c], (u, -1, w), i*1.1, ('#EE4468', '#FFABC0', '#FFF3F5', '#FFABC0')[c]) if hoa else room.blossom(at, q, ('#FFD21F', '#FFC60C', '#FFE04A', '#FFD21F')[c], (u, -1, w), i*.7, '#F0801E', .30))
        for q in P: d = q.modifiers.new('s', 'SUBSURF'); d.levels = d.render_levels = 2; [setattr(f, 'use_smooth', True) for f in q.data.polygons]      # cánh hoa bo mềm
        for x, z, l, r_ in ((-.34, .02, .34, 62), (.36, -.06, .34, -58), (-.05, .34, .32, 4), (.02, -.30, .28, 178), (-.30, -.30, .26, 128), (.34, .34, .26, -38)): P.append(room.leaf(l, l*.26, (X+x*.62+.03, -.335, Z+z*.62), (R(88), R(-r_), 0), '#3F9D5A', .25))
        if not hoa: room.T([box(.24, .022, .38, (0, 0, -.38), '#E3301F', .02, 3), box(.242, .024, .085, (0, 0, -.085), '#C4200F', .012, 2), cyl(.045, .012, (0, -.012, -.110), M('#FFCB45', .3, coat=.5), b=.003, seg=40, rot=(R(90), 0, 0)), tube([(0, 0, 0), (.01, 0, .10), (0, 0, .20)], .010, '#FFCB45', res=8)], (X-.20, -.375, Z-.42), (0, R(6), 0))
def canh(khung):
    C = bpy.context; s = C.scene; room.engine(SPP); s.render.film_transparent = True; s.render.resolution_x = s.render.resolution_y = round(PX*khung/KHUNG); s.render.resolution_percentage = 100; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.color_depth = '8'
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.86, .91, 1, 1); bg.inputs[1].default_value = .74
    k = room.light('AREA', (-2.6, -4.6, 4.2), (0, 0, 0), 290, (1, .97, .92), 2.0, 2.0); room.look(k, (0, 0, 0))
    d = 9.0; c = bpy.data.cameras.new('c'); c.sensor_fit = 'HORIZONTAL'; c.angle = 2*math.atan(khung/2/(d-.30)); o = bpy.data.objects.new('cam', c); C.collection.objects.link(o); o.location = (0, -d, 0); o.rotation_euler = (R(90), 0, 0); s.camera = o
for k in WHAT:
    bpy.ops.wm.read_factory_settings(use_empty=True); room.C = bpy.context; room._M.clear(); room.QL[0] = 2.0
    la = k in ('tat', 'bat'); name = ('logo-' if la else 'mu-')+k; dung(k == 'bat') if la else mu(k); canh(KHUNG if la else KHUNG_MU); bpy.context.scene.render.filepath = os.path.join(OUT, name+'.png'); bpy.ops.render.render(write_still=True); print('OK logo', name)
