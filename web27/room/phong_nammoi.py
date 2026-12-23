# -*- coding: utf-8 -*-
"""Căn phòng đêm giao thừa (27/12 đến 3/1). Tệp này được room.py nạp thẳng vào, dùng chung mọi khối dựng ở đó.

Ý: bầu trời sao tràn vào phòng. Tường xanh đêm điểm sao vàng, rèm nhung vàng, bóng bay vòm cửa sổ, quả cầu gương rắc đốm sáng
khắp tường, đồng hồ thành mặt trời toả tia, kính thiên văn ngắm pháo hoa, bánh kem cắm pháo bông."""
NIGHT, NIGHT2, PEARL, GOLDC, ROSEC = '#2E4CC4', '#2844B4', '#FFF2DC', '#FFB92B', '#FF6F61'
NYPAL = [GOLDC, PEARL, ROSEC, '#6FA0FF', GOLDC, PEARL]
def foil(r=.20): return M(GOLDC, r, coat=.8)
def spark4(x, z, k, m, y=-.0045, thin=.30):
    """ngôi sao bốn cánh mảnh, dán phẳng trên tường"""
    bm = bmesh.new(); v = [bm.verts.new((x+(k if i % 2 == 0 else k*thin*.75)*math.sin(i*math.pi/4)*(.62 if i in (2, 6) else 1), y, z+(k if i % 2 == 0 else k*thin*.75)*math.cos(i*math.pi/4))) for i in range(8)]; bm.faces.new(v[::-1])
    me = bpy.data.meshes.new('p'); bm.normal_update(); [f.normal_flip() for f in bm.faces if f.normal.y > 0]; bm.to_mesh(me); bm.free(); me.materials.append(m); o = bpy.data.objects.new('p', me); C.collection.objects.link(o); return o
def ny_walls():
    """giấy dán tường: sao bốn cánh xen chấm tròn, so le như mưa sao"""
    P = []; g = M('#FFC94A', .3); g2 = M('#FFE3A0', .3)
    for j in range(8):
        for i in range(21):
            x, z = -W/2+.24+i*.42+(.21 if j % 2 else 0), 1.24+j*.315
            if x > W/2-.10 or (abs(x-WX) < WW/2+.14 and WZ-.2 < z < WZ+WH+.14): continue
            big = (i*2+j) % 5 == 0; P.append(spark4(x, z, .078 if big else .042, g))
            if (i+j) % 2: P.append(spark4(x+.21, z+.005, .0125, g2, thin=.9))
    grp('wallstars', P, wn=False)
def burst(x, y, z, r, n, c, w=.010, seed=0, ky=.55):
    """một chùm pháo hoa dệt trong thảm: tia toả ra từ tâm, đầu tia là chấm tròn"""
    random.seed(seed); bm = bmesh.new()
    def quad(p, q, t): d = (Vector(q)-Vector(p)); d = Vector((-d.y, d.x, 0)).normalized()*t; bm.faces.new([bm.verts.new(tuple(Vector(a)+b)) for a, b in ((p, d*.4), (q, d), (q, -d), (p, -d*.4))])
    for i in range(n):
        a = 2*math.pi*i/n; L = r*(1 if i % 2 == 0 else .72)*random.uniform(.94, 1.04); ca, sa = math.cos(a), math.sin(a)*ky/.55; quad((x+ca*r*.17, y+sa*r*.17, z), (x+ca*L*.84, y+sa*L*.84, z+.0003*(i % 3)), w); k = w*1.75
        bm.faces.new([bm.verts.new((x+ca*L*.93+k*math.cos(b*math.pi/4), y+sa*L*.93+k*math.sin(b*math.pi/4), z)) for b in range(8)])
    bm.normal_update(); [f.normal_flip() for f in bm.faces if f.normal.z < 0]; me = bpy.data.meshes.new('p'); bm.to_mesh(me); bm.free(); me.materials.append(M(c, .7)); o = bpy.data.objects.new('p', me); C.collection.objects.link(o); return o
def ny_rug():
    X, Y = -.35, -1.72; seam = [(1.0, GOLDC, .030), (.962, '#22368F', .034), (.80, PEARL, .037), (.782, '#2C47B8', .040), (0, None, .040)]; P = []
    for (q, c, z), (q1, _, _) in zip(seam, seam[1:]): P.append(lathe([(q, 0), (q, z-.006), (q-.006, z), (max(q1-.012, 0), z)], m=c, seg=130))
    for p in P: p.scale = (1.72, .92, 1)
    P += [burst(0, 0, .0405, .52, 32, '#FFC94A', .0085, 1), burst(-.86, .10, .0405, .27, 20, '#FF8A78', .0070, 2), burst(.88, -.06, .0405, .30, 22, PEARL, .0070, 3), burst(-.42, -.42, .0405, .17, 16, '#8FB6FF', .0060, 4), burst(.44, .44, .0405, .17, 16, '#FFC94A', .0060, 5)]
    for i in range(30): a = 2*math.pi*(i+.5)/30; P.append(burst(1.515*math.cos(a), .812*math.sin(a), .0345, .048, 8, '#FFC94A' if i % 2 else PEARL, .0050, i))
    grp('rug', P, (X, Y, 0))
def ny_arch():
    """vòm bóng bay ôm góc trên cửa sổ: bóng to nhỏ chen nhau như một chùm nho, không quả nào xuyên quá sâu vào quả bên"""
    way = [(-4.16, -.44, 1.86), (-4.20, -.46, 2.34), (-4.12, -.46, 2.80), (-3.80, -.44, 3.16), (-3.34, -.42, 3.34), (-2.84, -.42, 3.38), (-2.36, -.40, 3.30), (-2.02, -.38, 3.10)]; random.seed(77); B = []
    for tries in range(5200):
        t = random.random(); p, d = along(way, t); big = .55+.45*math.sin(math.pi*min(1, t*1.05)); r = random.choice((.060, .080, .108, .140, .168))*(.72+.42*big); u = d.orthogonal().normalized(); v = d.cross(u); a = random.random()*6.283; q = random.random()**.6*(.205*big+.03); c = p+(u*math.cos(a)+v*math.sin(a))*q; c.y -= .02
        if c.y+r > -.20 or c.z+r > 3.66 or c.x-r < -4.33: continue
        if all((c-b).length > .90*(r+s) for b, s in B): B.append((c, r))
        if len(B) >= 64: break
    random.seed(5); cols = [PEARL, ROSEC, '#5E8CFF', PEARL, '#FFD98F', ROSEC]; L, G = [], []
    for i, (c, r) in enumerate(sorted(B, key=lambda q: -q[1])):
        tilt = (R(random.uniform(-22, 22)), R(random.uniform(-26, 26)), 0); shiny = i % 3 == 1; (G if shiny else L).append(ball(r, r, r*1.09, tuple(c), foil(.16) if shiny else M(cols[i % 6], .24, coat=.6), rot=tilt, u=40 if r > .09 else 30, v=24 if r > .09 else 18))
    grp('arch', L, wn=False); grp('archgold', G, wn=False)
def ny_disco(x, y, z, r):
    """quả cầu gương: hơn ba trăm miếng gương phẳng thật, mỗi miếng phản chiếu một góc phòng"""
    bm = bmesh.new(); rows = 15
    for j in range(rows):
        a0, a1 = -math.pi/2+math.pi*(j+.045)/rows, -math.pi/2+math.pi*(j+.955)/rows; n = max(4, round(2*math.pi*math.cos((a0+a1)/2)/(math.pi/rows)))
        for i in range(n):
            b0, b1 = 2*math.pi*(i+.045)/n, 2*math.pi*(i+.955)/n; f = lambda a, b: bm.verts.new((r*math.cos(a)*math.cos(b), r*math.cos(a)*math.sin(b), r*math.sin(a))); bm.faces.new([f(a0, b0), f(a0, b1), f(a1, b1), f(a1, b0)])
    bm.normal_update(); [f.normal_flip() for f in bm.faces if f.normal.dot(f.calc_center_median()) < 0]; me = bpy.data.meshes.new('p'); bm.to_mesh(me); bm.free(); me.materials.append(M('#E8ECFA', .1)); o = bpy.data.objects.new('p', me); C.collection.objects.link(o)
    grp('disco', [o, ball(r*.955, r*.955, r*.955, (0, 0, 0), '#6C78A8', u=60, v=36)], (x, y, z), wn=False); piv('disco', x, y, z)
    grp('discorod', [cyl(.028, .040, (x, y, z+r*.97), foil(), b=.006, seg=36), tube([(x, y, z+r+.03), (x, y, HT)], .0050, foil(), res=6)]); DISCO[:] = [x, y, z, r]
@fine(1.35)
def ny_table(x, y):
    """bàn tròn mặt sứ chân vàng, trên đặt bánh kem hai tầng cắm pháo bông"""
    h = .60; P = [lathe([(0, 0), (.165, 0), (.172, .008), (.150, .020), (.040, .034), (.022, .060), (.018, .30), (.022, .54), (.060, .585), (.10, .592), (0, .592)], (x, y, 0), foil(.24), 60), lathe([(0, 0), (.282, 0), (.292, .010), (.282, .024), (0, .024)], (x, y, h-.008), PEARL, 76), lathe([(.2905, .004), (.2985, .010), (.2905, .016)], (x, y, h-.008), foil(.24), 76)]; grp('cakestand', P)
    z = h+.016; P = [lathe([(0, 0), (.200, 0), (.220, .012), (.210, .014), (0, .008)], (x, y, z), foil(.24), 64)]; z += .010
    def cake(r, hh, z0, c, drip, seed):
        random.seed(seed); n = 60; bm = bmesh.new(); ph = [random.random()*6.283 for _ in range(3)]; Q = [lathe([(0, 0), (r-.004, 0), (r, .005), (r, hh-.012), (r-.012, hh), (0, hh)], (x, y, z0), M(c, .5), 64)]; ring = []
        for q, zz in ((0, .0045), (r-.016, .0045), (r+.002, -.004), (r+.0065, -.018)): ring.append([bm.verts.new((x+q*math.cos(2*math.pi*i/n), y+q*math.sin(2*math.pi*i/n), z0+hh+zz)) for i in range(n)] if q else None)
        low = []
        for i in range(n): a = 2*math.pi*i/n; L = .016+.034*max(0, .5+.5*math.sin(a*9+ph[0]))**1.6*(.65+.35*math.sin(a*2+ph[1])); low.append((a, L))
        ring.append([bm.verts.new((x+(r+.0065)*math.cos(a), y+(r+.0065)*math.sin(a), z0+hh-.018-L)) for a, L in low]); ring.append([bm.verts.new((x+(r-.002)*math.cos(a), y+(r-.002)*math.sin(a), z0+hh-.021-L)) for a, L in low]); top = bm.verts.new((x, y, z0+hh+.0045)); ring = ring[1:]
        for i in range(n): bm.faces.new((top, ring[0][i], ring[0][(i+1) % n]))
        for a, b in zip(ring, ring[1:]):
            for i in range(n): bm.faces.new((a[i], b[i], b[(i+1) % n], a[(i+1) % n]))
        Q.append(fin(bm, M(drip, .22, coat=.5))); return Q
    P += cake(.172, .148, z, PEARL, GOLDC, 3)+cake(.114, .126, z+.152, '#FFC9BE', PEARL, 8)
    for i in range(16): a = 2*math.pi*i/16; P.append(ball(.0130, .0130, .0130, (x+.172*math.cos(a), y+.172*math.sin(a), z+.010), PEARL, u=20, v=12))
    for i in range(9): a = 2*math.pi*(i+.5)/9; P.append(T([star(.0190, .005, foil(.24), b=.0015)], (x+.1745*math.sin(a), y-.1745*math.cos(a), z+.056), (0, 0, a))[0])
    for i in range(8): a = 2*math.pi*i/8+.2; P.append(ball(.0155, .0155, .0145, (x+.147*math.cos(a), y+.147*math.sin(a), z+.165), M(ROSEC if i % 2 else '#D8324A', .25, coat=.6), u=22, v=14))
    zt = z+.152+.126+.004; P += [T([star(.058, .016, foil(.2), b=.005)], (x, y, zt+.075), (0, 0, 0))[0], tube([(x, y, zt), (x, y, zt+.060)], .0022, foil())]
    for i, (dx_, dy_, L, tx) in enumerate(((-.056, -.018, .165, -7), (.056, -.012, .150, 8), (.004, .050, .205, 1))): tip = (x+dx_+L*math.sin(R(tx)), y+dy_, zt+L*math.cos(R(tx))); P += [tube([(x+dx_, y+dy_, zt-.004), tip], .0023, '#C9D0E4', res=6), tube([(x+dx_+(tip[0]-x-dx_)*.45, y+dy_, zt+L*.45), tip], .0038, '#8D93AB', res=6)]; FLAME.append((*tip, (1.0, .92, 1.12)[i], 'sparkler'))
    grp('cake', P, wn=False)
@fine(1.6)
def ny_soda(x, y, z):
    """hai ly nước táo sủi bọt chạm nhau"""
    P = []
    for s, a in ((-1, 7), (1, -9)): Q = [lathe([(0, 0), (.036, 0), (.038, .004), (.010, .010), (.0055, .020), (.0055, .085), (.014, .100), (.030, .130), (.0345, .165)], m=M('#DCE6FF', .1, coat=.8), seg=48), lathe([(.0300, .130), (.0349, .165), (.0352, .222), (.0346, .226), (0, .226)], m=M('#FFC44F', .12, coat=.8), seg=48), lathe([(.0350, .224), (.0344, .262), (.0326, .264), (.0320, .230), (0, .228)], m=M('#EAF0FF', .1, coat=.8), seg=48)]; P += T(Q, (s*.052, (s > 0)*-.012, 0), (0, R(a), 0)); FIZZ.append((x+s*.040, y-.01, z+.225))
    P += [ball(.0155, .0155, .019, (.050, -.030, .262), M('#E2334B', .25, coat=.6), u=30, v=18), lathe([(0, 0), (.010, .002), (.0150, -.004), (0, .005)], (.050, -.030, .278), '#3BB273', 18)]; grp('tea', P, (x, y, z))
@fine(1.4)
def ny_scope(x, y):
    """kính thiên văn bằng đồng trên giá ba chân gỗ, ngước ra cửa sổ"""
    zp = 1.10; P = [lathe([(0, 0), (.040, 0), (.044, .010), (.040, .055), (.022, .068), (0, .070)], (x, y, zp-.115), foil(.26), 44)]
    for a in (15, 135, 255): b = R(a); P += [tube([(x+.024*math.cos(b), y+.024*math.sin(b), zp-.085), (x+.150*math.cos(b), y+.150*math.sin(b), .55), (x+.275*math.cos(b), y+.275*math.sin(b), .004)], .0150, '#8A5A34', res=12, taper=[1.15, 1, .85]), ball(.019, .019, .012, (x+.275*math.cos(b), y+.275*math.sin(b), .012), foil(), u=26, v=16), ball(.021, .021, .021, (x+.150*math.cos(b), y+.150*math.sin(b), .55), foil(), u=26, v=16)]
    P.append(tube([(x+.135*math.cos(R(t)), y+.135*math.sin(R(t)), .60) for t in range(0, 360, 30)], .0055, foil(), cyclic=True, res=6)); grp('scopeleg', P)
    N = M('#22368F', .30, coat=.6); Q = [lathe([(0, 0), (.056, 0), (.060, .006), (.060, .030), (.055, .034)], (0, 0, .330), foil(.18), 56), lathe([(.052, 0), (.052, .330)], (0, 0, .010), N, 56), lathe([(.0555, 0), (.0585, .004), (.0585, .020), (.0555, .024), (.0525, .024), (.0525, 0)], (0, 0, .150), foil(.18), 56), lathe([(.053, 0), (.042, -.018), (.042, -.200), (.045, -.204), (.045, -.216), (.034, -.222), (.034, -.280), (.0285, -.286), (.0285, -.330), (.036, -.338), (.036, -.352), (0, -.352)], (0, 0, .012), foil(.18), 56), cyl(.046, .003, (0, 0, .3635), '#BFD4FF', b=0, seg=44), cyl(.0125, .185, (0, .078, .02), foil(.2), b=.003, seg=30), box(.012, .030, .014, (0, .063, .06), foil(), .002), box(.012, .030, .014, (0, .063, .16), foil(), .002)]
    grp('scope', T(Q, (0, 0, 0), (R(34), R(40), 0)), (x, y, zp), wn=False); piv('scope', x, y, zp)
def ny_lights(mode):
    if mode == 'lamp':
        for x, y, z, k, who in FLAME: light('POINT', (x, y-.02, z+.03), (0, 0, 0), 2.6*k, (1, .78, .46), .03)
        k = light('AREA', (-.55, -2.85, .55), (0, 0, 0), 26, (1, .80, .52), 2.2, .7); look(k, (-.55, -1.2, .55))          # đèn sàn rọi bốn con số
        light('POINT', (-3.05, -.62, 2.52), (0, 0, 0), 5.5, (1, .80, .56), .10); light('POINT', (1.45, -1.0, 1.55), (0, 0, 0), 7, (1, .82, .60), .16)
def fest_newyear():
    ny_walls(); ny_arch(); ny_disco(1.815, -.98, 3.045, .180); ny_table(1.385, -.86); ny_scope(-3.43, -1.06)
    # bốn con số bóng bay: con số cuối có thêm bản cho 2028, 2029 để năm sau app tự đổi
    for i, ch in enumerate(('2', '0', '2', '7', '8', '9')):
        k = min(i, 3); q = balloon_text(ch, .96, foil(.18)); q.location += Vector((-1.62+k*.62, (k % 2)*.03, 0)); q.rotation_euler.z = R((6, -5, 4, -6)[k]); grp('digit3'+ch if i > 3 else 'digit%d' % i, [q], (-.05, -1.30, .115), wn=False)
    # dây cờ chữ phía trên bảng: chữ do web viết, đổi theo ngôn ngữ
    P, n, x0, dx = [], 17, -1.90, .160; pts = [(x0+(i-1)*dx, -.055, 3.415-.085*math.sin(math.pi*i/(n+1))) for i in range(n+2)]; P.append(tube(pts, .0065, foil(), res=4))
    for i in range(n):
        x, _, z = pts[i+1]; w, h = .146, .205; a = R((i-(n-1)/2)*-.55); c = (GOLDC, PEARL)[i % 2]
        P.append(ext([(-w/2, 0), (w/2, 0), (w/2, -h*.64), (0, -h), (-w/2, -h*.64)], .012, c, (x, -.070, z+.004), (0, a, 0), b=.004)); P.append(box(w*1.03, .017, .020, (x, -.064, z-.010), (PEARL, GOLDC)[i % 2], .005, rot=(0, a, 0)))
    grp('garland', P); decal('garland', n*dx, .30, (x0-dx/2, -.071, 3.13)); global GARLAND; GARLAND = [[round((pts[i+1][0]-(x0-dx/2))/(n*dx), 4), round((pts[i+1][2]-3.13)/.30, 4)] for i in range(n)]
    # đồng hồ thành mặt trời: hai mươi tám tia vàng dài ngắn xen nhau
    cx, cz, P = 1.30, 2.80, []
    for i in range(28): a = 2*math.pi*i/28; r0, r1 = .255, .395 if i % 2 == 0 else .345; P.append(T([ext([(-.0068, r0), (.0068, r0), (.0022, r1), (-.0022, r1)], .012, foil(.22), b=.002)], (cx, -.022, cz), (0, a, 0))[0]); P += [ball(.0110, .0090, .0110, (cx+(r1+.006)*math.sin(a), -.016, cz+(r1+.006)*math.cos(a)), foil(.22), u=20, v=12)] if i % 2 == 0 else []
    grp('rays', P)
    # trăng khuyết và sao treo trước cửa sổ
    P = []; arc = list(range(52, 309, 16)); moon = [(.072*math.cos(R(t)), 0, .072*math.sin(R(t))) for t in arc]      # trăng là một quả chuối phồng, nhọn hai đầu
    for x, L, k in ((-2.70, .56, 0), (-2.96, .84, .050), (-2.46, .92, .058)):
        z = WZ+WH+.29-L; P += [T([tube(moon, .034, foil(.2), res=12, taper=[max(.04, math.sin(math.pi*i/(len(arc)-1))**.75) for i in range(len(arc))])], (x, -.340, z), (0, R(-18), 0))[0] if not k else star(k, .018, foil(.2), (x, -.340, z), (0, R(9), 0), b=.005), tube([(x, -.332, z+(k or .085)*.92), (x, -.300, WZ+WH+.31)], .0018, '#FFE9B8')]
    grp('flakes', P, wn=False)
    # mũ tiệc cho mèo và heo
    cm = Matrix.Translation((WX+.24, -.41, .655)) @ Euler((0, 0, R(-6))).to_matrix().to_4x4(); grp('hatcat', hat(.155, .058, '#2C47B8', GOLDC, tuple(cm @ Vector((-.262, -.118, .182+.098))), (R(6), R(-9), 0)), wn=False); grp('hatpig', hat(.20, .076, ROSEC, PEARL, (2.24-.095, -.35-.030, .85+.432), (R(4), R(-17), 0)), wn=False)
    # quà, gối sao, pháo giấy, giấy vụn
    grp('gift1', gift(.25, .22, '#2C47B8', GOLDC), (-2.36, -.44, .655), (0, 0, R(14))); grp('gift3', gift(.40, .30, '#2C47B8', GOLDC, 0)+T(gift(.26, .20, ROSEC, PEARL), (-.02, .01, .30), (0, 0, R(22))), (-2.83, -1.10, 0), (0, 0, R(9))); grp('gift4', gift(.21, .16, GOLDC, '#FFFFFF'), (-2.36, -1.24, 0), (0, 0, R(-20)))
    grp('starpillow', [star(.225, .12, M(GOLDC, .8), (0, 0, .165), b=.056, k=.60)], (-3.90, -.235, .655), (R(-14), 0, R(9)), wn=False)
    P = T([cyl(.012, .22, (0, 0, 0), '#2C47B8', r2=.055, b=.003, seg=72), cyl(.0555, .012, (0, 0, .212), foil(), b=.003, seg=72)], (0, 0, .055), (0, R(68), 0)); grp('popper', P, (-1.42, -1.03, .98), (0, 0, R(-24)))
    random.seed(27); P = []
    for i in range(110):
        desk_ = i < 30; x = random.uniform(-1.95, .60) if desk_ else random.uniform(-4.1, 4.1); y = random.uniform(-1.14, -.94) if desk_ else random.uniform(-2.35, -1.24); z = .9815 if desk_ else (.0055 if abs(x+.35) > 1.75 or y > -.85 else .0445); c = random.choice(NYPAL)
        if i % 4 == 0: k = random.uniform(.016, .024); P.append(ext([((k if j % 2 == 0 else k*.46)*math.sin(j*math.pi/5), (k if j % 2 == 0 else k*.46)*math.cos(j*math.pi/5)) for j in range(10)], .002, foil(), (x, y, z), (R(-90), 0, random.random()*6.28), b=0))
        else: P.append(box(random.uniform(.022, .040), random.uniform(.014, .024), .0025, (x, y, z), c, 0, 1, (R(random.uniform(-5, 5)), R(random.uniform(-7, 7)), random.random()*6.28)))
    grp('confetti', P, wn=False)
SKIN_NEWYEAR = dict(WALL=NIGHT, TRIM='#FFF3DF', OAK='#B77F4C', OAK2='#8F5D34', OAK3='#EBCB9F', CORAL=ROSEC, MINT='#5E8CFF',
    paper=[(NIGHT, .210), (NIGHT2, .210)], bead=[('#22388F', .152), ('#E9B23C', .010)], floor0='#5E3B24', floor=['#8F5F39', '#845633', '#9A683F', '#7D5130', '#92623B'], rug=ny_rug, curtain='#F0B23A', tie='#2C47B8',
    plinth='#E3CDAA', panel='#FBEBD0', cushion=ROSEC, cal=('#2C47B8', '#22388F'), shelfback='#A8713F', boxes=('#2C47B8', ROSEC, PEARL, GOLDC), bigbooks=('#2C47B8', PEARL, ROSEC, GOLDC), wire='#D9A441', mug=ny_soda, lights=ny_lights, fairylight=(.26, 1.6), binders=('#2C47B8', ROSEC, GOLDC, PEARL, '#5E8CFF'), slipper='#2C47B8', drawers=('#FFF1D8', '#F4DFB6'), cap=('#22388F', '#1B2D78'))
FEST['newyear'] = dict(build=fest_newyear, skin=SKIN_NEWYEAR, room=True, hide=['plant', 'pillow', 'stool', 'slippers', 'paperball', 'backpack', 'cactus', 'basket'], follow=dict(hatcat='cathead', hatpig='piggy', rays='clock', archgold='arch', cakestand='cake', scopeleg='scope'), alt=dict(digit38='digit3', digit39='digit3'), fixed=['wallstars', 'rays', 'discorod', 'flakes'],
    dens=dict(wallstars=.25, arch=1.0, archgold=1.0, disco=1.6, discorod=.5, cake=2.2, cakestand=1.2, scope=1.5, scopeleg=1.0, rays=1.2, flakes=1.2, starpillow=1.1, gift1=1.2, gift3=1.05, gift4=1.2, hatcat=3.4, hatpig=3.4, digit0=1.15, digit1=1.15, digit2=1.15, digit3=1.15, digit38=1.15, digit39=1.15, garland=1.1, confetti=.5, popper=1.7, tea=2.6, curtainL=.85, curtainR=.85, shell=.46, floor=.55),
    gloss=dict(wallstars=.55, arch=.62, archgold=1.0, disco=1.0, discorod=.8, cake=.22, cakestand=.45, scope=.55, scopeleg=.25, rays=.8, flakes=.9, gift1=.20, gift3=.20, gift4=.35, hatcat=.2, hatpig=.2, digit38=1.0, digit39=1.0, popper=.4, tea=.6, curtainL=.05, curtainR=.05))
