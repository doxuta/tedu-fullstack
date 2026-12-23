# -*- coding: utf-8 -*-
"""Căn phòng Valentine (13 và 14/2). room.py nạp thẳng tệp này vào, dùng chung mọi khối dựng ở đó.

Ý: một buổi chiều hoàng hôn hồng. Tường hồng đào sọc chìm, rèm nhung đỏ mận, thảm hình trái tim, chùm bóng tim bay lên từ hộp quà,
gấu bông ngồi cạnh mèo, bình hồng lớn, thư tay niêm phong sáp, nến đã thắp; ngoài cửa sổ một khinh khí cầu trái tim trôi qua trời chiều."""
HONG, HONG2, MAN, TIM, VAI, VANGH = '#EF7F9D', '#E8708F', '#B01C45', '#E3264F', '#FFF1EA', '#F2B96A'
def vangh(r=.24): return M(VANGH, r, coat=.7)
def heart_pts(k, n=26):
    """đường viền trái tim, đỉnh nhọn ở dưới, gốc toạ độ ở giữa"""
    return [(k*.0625*16*math.sin(t)**3, k*.0625*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t)+1.5)) for t in [2*math.pi*(i+.5)/n for i in range(n)]]
def heart3(k, m, loc=(0, 0, 0), rot=(0, 0, 0), deep=.52, u=44, v=28):
    """trái tim phồng như bóng bay: nặn từ một quả cầu"""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=sg(u, 14, k), v_segments=sg(v, 10, k), radius=1)
    for q in bm.verts:
        x, y, z = q.co; a = abs(x); w = max(0, min(1, (z+1)/1.25)); w = w*w*(3-2*w); q.co = Vector((k*x*(.46+.72*w), k*y*deep*(.55+.45*w), k*(z*.86+.82*a**1.15*(.22+.78*w)*(1-.30*a)-.24)))
    return fin(bm, m, loc, rot)
def rose(at, k, c, up=(0, -.35, 1), a0=0, c2=None):
    """một bông hồng: bốn vòng cánh cuộn vào nhau, chung một đỉnh ở đáy"""
    q = Vector(up).to_track_quat('Z', 'Y'); v0 = Vector(at); bm = bmesh.new(); ce = bm.verts.new(v0); P = lambda r, a, z: bm.verts.new(v0+q @ Vector((r*math.cos(a), r*math.sin(a), z)))
    for j, (rt, h, n, cur) in enumerate(((.26, 1.02, 3, -.06), (.50, .98, 4, .02), (.80, .84, 5, .10), (1.06, .58, 6, .20))):
        for i in range(n):
            a = a0+j*.7+2*math.pi*i/n; sp = math.pi/n*1.42; g = []
            for t, zz, rr in ((.42, .34, .66), (.80, .78, .94), (1.0, .96, 1.0+cur)): g.append([P(k*rt*rr*(1-.05*abs(s)), a+s*sp*(.62+.38*t), k*h*zz*(1-.20*abs(s)**2)) for s in (-1, -.35, .35, 1)])
            for b in range(3): f = bm.faces.new((ce, g[0][b+1], g[0][b])); f.material_index = 0 if j < 3 else 1
            for x, y in zip(g, g[1:]):
                for b in range(3): f = bm.faces.new((x[b], x[b+1], y[b+1], y[b])); f.material_index = 0 if j < 3 else 1
    t = P(0, 0, k*.98); r1 = [P(k*.15, a0+i*2.094, k*.90) for i in range(3)]
    for i in range(3): bm.faces.new((r1[i], r1[(i+1) % 3], t))
    me = bpy.data.meshes.new('p'); bm.normal_update(); bm.to_mesh(me); bm.free(); me.materials.append(M(c, .7, emit=.05)); me.materials.append(M(c2 or c, .7, emit=.05)); o = bpy.data.objects.new('p', me); C.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    return o
def val_rug():
    """thảm len: viền kem, lòng đỏ mận, một vòng trái tim đan"""
    X, Y = -.35, -1.72; seam = [(1.0, VAI, .030), (.962, TIM, .034), (.80, VAI, .037), (.780, MAN, .040), (0, None, .040)]; P = []
    for (q, c, z), (q1, _, _) in zip(seam, seam[1:]): P.append(lathe([(q, 0), (q, z-.006), (q-.006, z), (max(q1-.012, 0), z)], m=c, seg=130))
    for p in P: p.scale = (1.72, .92, 1)
    def hrt(x, y, k, z, c, a=0):
        bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x+u*math.cos(a)-v*math.sin(a), y+u*math.sin(a)+v*math.cos(a), z)) for u, v in heart_pts(k, 22)]); bm.normal_update(); f.normal.z < 0 and f.normal_flip(); me = bpy.data.meshes.new('p'); bm.to_mesh(me); bm.free(); me.materials.append(M(c, .8)); o = bpy.data.objects.new('p', me); C.collection.objects.link(o); return o
    for i in range(20): a = 2*math.pi*(i+.5)/20; P.append(hrt(1.515*math.cos(a), .812*math.sin(a), .066, .0345, '#FFE4EA' if i % 2 else '#FFB3C6'))
    P += [hrt(0, .10, .300, .0405, '#D13A62'), hrt(0, .10, .215, .0410, MAN), hrt(-.66, .20, .120, .0405, '#FF8FAB', .3), hrt(.66, .20, .120, .0405, '#FF8FAB', -.3)]; grp('rug', P, (X, Y, 0))
def heart_balloons(x, y):
    """chùm bóng tim cột vào hộp quà"""
    L, G = [], []; top = (x, y, .37); B = [(-.42, .10, 1.98, .155, TIM, -14), (-.10, .16, 2.32, .175, '#FF9DB6', 8), (.24, .06, 2.06, .160, 'foil', 12), (-.30, .02, 2.62, .150, '#FFFFFF', -8), (.10, -.04, 2.74, .165, TIM, 6), (.40, .12, 2.46, .140, '#FF9DB6', 18), (.02, -.10, 1.80, .135, '#C81E4A', 2)]
    for dx_, dy_, z, k, c, a in B:
        p = (x+dx_, y+dy_, z); m = vangh(.18) if c == 'foil' else M(c, .20, coat=.7); (G if c == 'foil' else L).append(heart3(k, m, p, (R(-6), R(a*.5), R(a)), .56)); L.append(cyl(.012, .020, (p[0], p[1], z-k*1.23-.012), c if c != 'foil' else VANGH, r2=.003, b=0, seg=14))
        L.append(tube([(p[0], p[1], z-k*1.23), (x+dx_*.55, y+dy_*.7, (z-k*1.2)*.62+.37*.38), top], .0032, '#FFE3EA', res=5))
    grp('bongtim', L, wn=False); grp('bongvang', G, wn=False); grp('gift3', gift(.40, .32, VAI, TIM, 0)+T(gift(.05, .03, TIM, TIM, 0), (0, 0, .32)), (x, y, 0), (0, 0, R(11)))
@fine(1.2)
def gau(at, yaw, s=1.0):
    """gấu bông ôm trái tim"""
    c, c2 = '#C48552', '#F6DDB9'; F = M(c, .9); P = [ball(.155, .135, .165, (0, 0, .165), F, u=40, v=26), ball(.105, .060, .115, (0, -.092, .160), M(c2, .9), u=34, v=22)]
    for q in (-1, 1): P += [ball(.062, .098, .058, (q*.115, -.125, .056), F, rot=(0, 0, R(q*-20)), u=30, v=18), ball(.044, .014, .044, (q*.146, -.214, .062), M(c2, .9), rot=(0, 0, R(q*-20)), u=26, v=14), ball(.046, .050, .098, (q*.142, -.072, .205), F, rot=(R(48), R(q*22), 0), u=30, v=18)]
    P.append(heart3(.082, M(TIM, .55, coat=.2), (0, -.196, .165), (R(-8), 0, 0), .55)); grp('gau', T(P, (0, 0, 0), (0, 0, 0), s), at, (0, 0, R(yaw)))
    H_ = [ball(.128, .116, .112, (0, 0, .092), F, u=44, v=28), ball(.056, .046, .044, (0, -.098, .072), M(c2, .9), u=32, v=20), ball(.0190, .0110, .0130, (0, -.141, .086), '#4A2B1E', u=24, v=14), tube([(-.018, -.139, .060), (0, -.141, .052), (.018, -.139, .060)], .0028, '#4A2B1E', res=6)]
    for q in (-1, 1): H_ += [ball(.044, .024, .044, (q*.096, .004, .186), F, u=28, v=18), ball(.027, .010, .027, (q*.097, -.018, .186), M(c2, .9), u=22, v=14), ball(.0135, .0085, .0155, (q*.048, -.108, .112), INK, u=24, v=16), ball(.0042, .0030, .0050, (q*.048+.004, -.1165, .118), '#FFFFFF', u=12, v=8), ball(.018, .008, .011, (q*.080, -.092, .072), '#F08C7A', rot=(0, 0, R(q*28)), u=18, v=10)]
    H_ += bow(.17, TIM, (0, -.082, -.012), (R(6), 0, 0), .55); m = Matrix.Translation(at) @ Euler((0, 0, R(yaw))).to_matrix().to_4x4() @ Matrix.Scale(s, 4); p = m @ Vector((0, -.012, .295)); grp('gaudau', T(H_, (0, 0, 0), (R(4), R(-7), 0), s), tuple(p), (0, 0, R(yaw)), wn=False); piv('gaudau', *p)
@fine(1.2)
def rose_table(x, y):
    """bàn tròn khăn ren, bình hồng lớn, hộp sô cô la trái tim mở nắp"""
    h = .60; P = [lathe([(0, 0), (.165, 0), (.172, .008), (.150, .020), (.040, .034), (.022, .060), (.018, .30), (.022, .54), (.060, .585), (.10, .592), (0, .592)], (x, y, 0), vangh(.24), 60), lathe([(0, 0), (.312, 0), (.322, .010), (.312, .024), (0, .024)], (x, y, h-.008), VAI, 76)]
    bm = bmesh.new(); n = 60; g = [[bm.verts.new((x+(.318+dr+.012*math.sin(i*math.pi/3)*t)*math.cos(2*math.pi*i/n), y+(.318+dr+.012*math.sin(i*math.pi/3)*t)*math.sin(2*math.pi*i/n), h+.016-z-(.016*abs(math.sin(i*math.pi/5)) if t == 1 else 0))) for i in range(n)] for dr, z, t in ((-.030, -.0012, 0), (.0062, -.0012, 0), (.0105, .006, 0), (.014, .060, .5), (.018, .118, 1))]
    for a, b in zip(g, g[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i+1) % n], b[(i+1) % n], b[i]))
    P.append(fin(bm, M('#FFE0E6', .8))); grp('ban', P)
    z = h+.016; vx, vy = x+.050, y+.050; V = [lathe([(0, 0), (.058, 0), (.064, .006), (.078, .070), (.066, .140), (.054, .176), (.064, .206), (.058, .207), (.046, .176), (0, .170)], (vx, vy, z), M('#FFD3DD', .12, coat=.9), 56, soft=2), lathe([(.0555, .170), (.0600, .176), (.0555, .182)], (vx, vy, z), vangh(), 50)]; random.seed(4); got = []
    for i in range(21):
        t = math.acos(1-1.22*(i+.5)/21); a = i*2.39996; d = Vector((math.sin(t)*math.cos(a), math.sin(t)*math.sin(a), math.cos(t))); q = Vector((vx, vy, z+.270))+Vector((d.x*.190, d.y*.165, d.z*.180)); c = (TIM, '#FF8FAB', '#C81E4A', '#FFE4EA')[(i*3) % 4 if i % 7 else 3]; V.append(rose(tuple(q), .056 if c != '#FFE4EA' else .050, c, tuple(d+Vector((0, -.35, .25))), a, {TIM: '#EE4468', '#FF8FAB': '#FFABC0', '#C81E4A': '#DB3560', '#FFE4EA': '#FFFFFF'}[c])); V.append(tube([(vx+d.x*.02, vy+d.y*.02, z+.17), tuple(q-d*.02)], .0045, '#4F8F4E', res=5))
    for i in range(17): a = i*2.39996+.5; t = 1.15+.5*(i % 3)/3; V.append(leaf(.105, .026, (vx+.120*math.cos(a), vy+.105*math.sin(a), z+.232+.05*(i % 3)), (R(25-14*(i % 3)), 0, a-math.pi/2), ('#3F8A4A', '#5AA65C')[i % 2], .5))
    grp('hoahong', V, wn=False)
    bx, by = x-.165, y-.120; Q = [ext(heart_pts(.108, 34), .040, M(TIM, .35, coat=.4), (0, 0, 0), (R(90), 0, 0), b=.004), ext(heart_pts(.096, 34), .004, '#FFE3C8', (0, 0, .0425), (R(90), 0, 0), b=0)]; [setattr(o, 'location', (0, 0, zz)) for o, zz in zip(Q, (.040, .0425))]; cs = ('#5A2E1C', '#8A4B2C', '#F3DFC6')
    for i, (px, py) in enumerate(((-.045, .038), (0, .022), (.045, .038), (-.056, .004), (-.020, -.010), (.020, -.010), (.056, .004), (-.024, -.044), (.024, -.044), (0, -.074))): Q += [ball(.0165, .0165, .0110, (px, py, .050), M(cs[i % 3], .3, coat=.4), u=22, v=12), ball(.0050, .0050, .0040, (px, py, .061), ('#FF9DB6', VANGH, TIM)[i % 3], u=10, v=6)]
    lid = ext(heart_pts(.114, 34), .026, M(TIM, .35, coat=.4), (0, 0, 0), (R(90), 0, 0), b=.006); lid.location = (0, 0, .026); Q += T([lid, *bow(.105, VANGH, (0, 0, .040), (R(-90), 0, 0), .5)], (-.012, .118, .050), (R(62), 0, R(6))); grp('socola', T(Q, (0, 0, 0), (0, 0, 0)), (bx, by, z), (0, 0, R(-10)))
@fine(1.5)
def val_mugs(x, y, z):
    """hai cốc ca cao: một hồng một đỏ, trên mặt có trái tim kem"""
    P = []
    for s, c, a in ((-1, '#FF8FAB', 150), (1, TIM, 20)):
        m = M(c, .22, coat=.8); Q = [lathe([(0, 0), (.044, 0), (.052, .006), (.055, .020), (.057, .100), (.0590, .106), (.0572, .109), (.0530, .104), (.0505, .024), (0, .020)], m=m, seg=60), cyl(.0525, .004, (0, 0, .087), '#7A4528', b=0, seg=50), tube([(.054, 0, .088), (.086, 0, .091), (.097, 0, .062), (.084, 0, .034), (.055, 0, .029)], .0078, m, taper=[1.1, 1, 1, 1, 1.1])]; h_ = ext(heart_pts(.028, 24), .003, '#FFF4E6', (0, 0, 0), (R(90), 0, 0), b=0); h_.location = (0, 0, .0945); Q.append(h_); Q.append(heart3(.017, '#FFFFFF', (0, -.0565, .056), (0, 0, 0), .30)); P += T(Q, (s*.062, -s*.022, 0), (0, 0, R(a if s > 0 else -a+300))); STEAM.append((x+s*.062, y-s*.022, z+.105))
    grp('tea', P, (x, y, z))
def letters(x, y, z):
    """xấp thư tay buộc ruy băng, niêm phong sáp trái tim, một nhành hồng đặt ngang"""
    P = [];
    for i, (dx_, dy_, a, c) in enumerate(((0, 0, 6, '#FFF6EC'), (.012, -.010, -5, '#FFE1E8'), (-.010, .008, 14, '#FFFFFF'))): P += T([box(.205, .140, .006, (0, 0, 0), c, .001, 1), ext([(-.1005, .068), (.1005, .068), (0, -.012)], .0016, '#F7D9DD' if i == 2 else c, (0, 0, .0080), (R(90), 0, 0), b=0)], (dx_, dy_, i*.0065), (0, 0, R(a)))
    s = heart3(.0165, M('#B01C45', .35, coat=.5), (0, 0, 0), (R(-90), 0, 0), .40); s.location = (-.010, -.002, .0275); P.append(s); P += T([tube([(-.13, 0, 0), (0, .006, .004), (.105, 0, .002)], .0036, '#4F8F4E', res=6), rose((.112, 0, .004), .030, TIM, (1, -.1, .25)), leaf(.050, .013, (-.02, .002, .004), (R(12), 0, R(-60)), '#5AA65C', .3), leaf(.050, .013, (.03, .002, .004), (R(12), 0, R(-118)), '#3F8A4A', .3)], (.020, -.100, .008), (0, 0, R(9))); grp('thu', P, (x, y, z), (0, 0, R(4)))
def khinh():
    """khinh khí cầu trái tim ngoài cửa sổ, trong giỏ có hai chú gấu"""
    P = [heart3(.300, M(TIM, .4, coat=.3), (0, 0, .640), (0, 0, 0), .86, 56, 36)]+[heart3(.3030, M('#FF9DB6', .4, coat=.3), (0, 0, .640), (0, 0, 0), .86, 56, 36)]; bm = bmesh.new(); bm.from_mesh(P[1].data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if int((math.atan2(f.calc_center_median().y, f.calc_center_median().x)+math.pi)/(math.pi/4)) % 2 == 0], context='FACES'); bm.to_mesh(P[1].data); bm.free()
    P += [box(.150, .120, .095, (0, 0, 0), '#B9834E', .014), box(.166, .136, .020, (0, 0, .088), '#8A5A34', .008)]+[tube([(sx*.070, sy*.055, .10), (sx*.080, sy*.080, .27), (sx*.105, sy*.110, .46)], .0040, '#8A5A34', res=4) for sx in (-1, 1) for sy in (-1, 1)]
    for s, c in ((-1, '#C48552'), (1, '#F3E3D0')): P += [ball(.031, .028, .030, (s*.034, -.010, .135), c, u=22, v=14)]+[ball(.011, .007, .011, (s*.034+q*.022, -.010, .160), c, u=12, v=8) for q in (-1, 1)]+[ball(.0035, .003, .004, (s*.034+q*.011, -.037, .140), INK, u=8, v=6) for q in (-1, 1)]
    grp('khinh', P, (WX, .420, WZ+.36), wn=False)
def val_lights(mode):
    if mode == 'lamp':
        for x, y, z, k, who in FLAME: light('POINT', (x, y, z+.030), (0, 0, 0), 2.1*k, (1, .58, .26), .022)
        light('POINT', (-3.40, -.70, 1.50), (0, 0, 0), 5, (1, .62, .50), .12)
    if mode == 'sun': light('AREA', (WX-.1, -.10, WZ+WH*.55), (R(-90), 0, 0), 22, (1, .66, .46), WW*.8, WH*.8)
def fest_valentine():
    heart_balloons(-3.58, -1.00); gau((-3.45, -.38, .655), 12, 1.0); rose_table(1.385, -.86); letters(.415, -1.045, .98); khinh()
    # dây chữ: mỗi chữ một trái tim, hai đầu là chùm hồng rủ xuống
    n, dx = 17, .160; x0 = -.62-(n-1)/2*dx; pts = [(x0+i*dx, -.055, 3.395-.070*math.sin(math.pi*i/(n-1))) for i in range(n)]; P = [tube([(x0-.12, -.05, 3.43)]+pts+[(pts[-1][0]+.12, -.05, 3.43)], .0060, vangh(), res=4)]
    for i, (x, y, z) in enumerate(pts): P.append(ext(heart_pts(.0885, 30), .016, M((TIM, MAN, '#EA5C82')[i % 3], .4, coat=.3), (x, -.080, z-.098), (0, R((-1)**i*3), 0), b=.005))
    grp('garland', P); decal('garland', n*dx, .30, (x0-dx/2, -.0830, 3.10)); global GARLAND; GARLAND = [[round((x-(x0-dx/2))/(n*dx), 4), round((z-3.10)/.30, 4)] for x, _, z in pts]; random.seed(6); P = []
    for s in (-1, 1):
        cx = -.62+s*1.50
        for i in range(9): t = i/8; P.append(rose((cx+s*(.02+.10*math.sin(t*2.4))+random.uniform(-.045, .045), -.085-random.random()*.03, 3.43-.46*t+random.uniform(-.02, .02)), .060-.020*t, (TIM, '#FF8FAB', '#C81E4A', '#FFE4EA')[i % 4], (random.uniform(-.4, .4), -1, .25), i, ('#EE4468', '#FFABC0', '#DB3560', '#FFFFFF')[i % 4]))
        for i in range(12): t = i/11; P.append(leaf(.095-.025*t, .022, (cx+s*(.02+.10*math.sin(t*2.4)), -.060, 3.43-.48*t), (R(-70), R(random.uniform(-70, 70)), 0), ('#3F8A4A', '#5AA65C')[i % 2], .3))
    grp('vonghong', P, wn=False)
    # nơ cho mèo và heo, nến trên tủ và trên bàn, quà
    cm = Matrix.Translation((WX+.24, -.41, .655)) @ Euler((0, 0, R(-6))).to_matrix().to_4x4(); grp('hatcat', bow(.155, TIM, tuple(cm @ Vector((-.262, -.150, .182+.108))), (R(-24), R(-8), 0), .5), wn=False); grp('hatpig', bow(.20, TIM, (2.24-.100, -.35-.070, .85+.440), (R(-24), R(-14), R(8)), .5), wn=False)
    zt = .850; grp('candles1', candle((1.815, -.215, zt), .0335, .205, '#FFE1E8', 'stick', 1.12, 'candles1')+candle((1.900, -.470, zt), .0300, .120, TIM, 'dish', 1.05, 'candles1'), wn=False); grp('candles2', candle((-1.905, -1.020, .98), .046, .185, '#FFE1E8', 'dish', 1.22, 'candles2')+candle((-1.775, -1.085, .98), .040, .110, VAI, 'dish', 1.10, 'candles2'), wn=False)
    grp('gift1', gift(.25, .22, '#FF9DB6', VAI), (-2.36, -.44, .655), (0, 0, R(14))); grp('gift4', gift(.24, .18, TIM, VANGH), (-2.86, -1.16, 0), (0, 0, R(-16)))
    random.seed(33); P = []
    for i in range(54):                                                         # cánh hồng rơi trên sàn, trên bàn
        desk_ = i < 12; x = random.uniform(-1.6, .6) if desk_ else random.uniform(-3.9, 3.9); y = random.uniform(-1.14, -.94) if desk_ else random.uniform(-2.25, -1.28); z = .9815 if desk_ else .0075; a = random.random()*6.28; k = random.uniform(.022, .034); bm = bmesh.new(); ce = bm.verts.new((x, y, z)); e = [bm.verts.new((x+k*r*math.cos(a+t), y+k*r*math.sin(a+t), z+.006*r*r)) for r, t in ((.9, -.9), (1.05, -.35), (.96, 0), (1.05, .35), (.9, .9), (.5, 1.9), (.45, 3.14), (.5, -1.9))]
        for q in range(8): bm.faces.new((ce, e[q], e[(q+1) % 8]))
        P.append(fin(bm, M((TIM, '#FF8FAB', '#FFC4D0')[i % 3], .8)))
    grp('confetti', P, wn=False)
SKIN_VALENTINE = dict(WALL=HONG, TRIM='#FFF6F0', OAK='#C98A60', OAK2='#A2663F', OAK3='#EBCB9F', CORAL=TIM, MINT='#FF9DB6',
    paper=[(HONG, .190), (HONG2, .190)], bead=[('#FFF0E8', .118), ('#F3B9C2', .011)], floor0='#8A5638', floor=['#C89066', '#BD845A', '#D29A70', '#B87E54', '#CB946A'], rug=val_rug, curtain=MAN, tie=VANGH,
    plinth='#E8C9BC', panel='#FFE7E3', cushion='#D13A62', cal=('#C81E4A', '#A0163A'), shelfback='#E7B08C', boxes=(TIM, MAN, '#FFE1E8', '#FF9DB6'), bigbooks=(MAN, '#FFE1E8', '#FF9DB6', VANGH), wire='#C98A60', mug=val_mugs, lights=val_lights, fairylight=(.26, 1.4),
    binders=(TIM, '#FF9DB6', VAI, VANGH, MAN), slipper='#FF9DB6', drawers=('#FFE1E8', '#FFF3EC'), cap=('#7A1636', '#64112C'))
FEST['valentine'] = dict(build=fest_valentine, skin=SKIN_VALENTINE, room=True, layers=('lamp', 'night', 'sun', 'amb'), hide=['plant', 'pillow', 'stool', 'slippers', 'paperball', 'backpack', 'cactus', 'basket', 'vase'], follow=dict(hatcat='cathead', hatpig='piggy', gaudau='gau', bongvang='bongtim', ban='hoahong', gift3='bongtim'), ghost=['khinh'], fixed=['vonghong', 'ban'],
    dens=dict(shell=.46, floor=.55, rug=.60, bongtim=1.1, bongvang=1.1, gau=1.4, gaudau=3.0, hoahong=1.7, ban=.9, socola=2.2, tea=2.6, thu=2.0, khinh=1.4, garland=1.1, vonghong=1.4, candles1=1.9, candles2=1.7, gift1=1.2, gift3=1.05, gift4=1.2, hatcat=2.4, hatpig=2.2, confetti=.6, curtainL=.85, curtainR=.85),
    small=dict(hoahong=.15, vonghong=.15, garland=.05, socola=.05, thu=.05, gau=.04, gaudau=.05, khinh=.06, bongtim=.05, confetti=.09),
    gloss=dict(bongtim=.75, bongvang=1.0, socola=.30, tea=.45, hoahong=.04, ban=.10, candles1=.22, candles2=.20, khinh=.30, garland=.25, gift1=.18, gift3=.16, gift4=.20, thu=.06, curtainL=.05, curtainR=.05))
