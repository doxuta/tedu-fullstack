# -*- coding: utf-8 -*-
"""Căn phòng sáng mùng Một Tết. room.py nạp thẳng tệp này vào, dùng chung mọi khối dựng ở đó.

Ý: nhà phố xưa ngày Tết. Tường vôi vàng, nửa dưới sơn xanh ngọc, cửa lá sách xanh, nền gạch bông, bộ gỗ gụ. Nắng sớm rọi vào cây mai nở rộ
treo đầy bao lì xì; câu đối hai bên bảng, mâm quả cặp dưa hấu, bánh chưng bánh tét, ấm trà với khay mứt; năm con nào thì con ấy đứng canh nhà;
lâu lâu một đoàn lân múa ngang cửa sổ."""
VOI, NGOC, SON, KIM, KEM, GU, MAI, DAO = '#F7C443', '#1F8A76', '#D92B1D', '#FFBE2E', '#FFF5DF', '#A2542B', '#FFD21F', '#FF8FAE'
def kim(r=.24): return M(KIM, r, coat=.7)
def quat(cx, cy, r, a0, a1, n=4): return [(cx, cy)]+[(cx+r*math.cos(a0+(a1-a0)*i/n), cy+r*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
def tet_wall():
    """tường quét vôi: vàng nghệ, chỗ đậm chỗ nhạt như nắng mưa đã ăn vào"""
    random.seed(18); f = lambda n, k0, k1: [('e', (random.uniform(-W/2, W/2), random.choice((0, 0, -1.2, -2.4)), random.uniform(1.0, 3.8)), (random.uniform(k0, k1), 2.4, random.uniform(k0*.5, k1*.6)), .85) for _ in range(n)]
    return paint(VOI, [('#FBD365', f(11, .5, 1.5)), ('#EFB233', f(8, .4, 1.1)), ('#F9CB52', f(7, .3, .9))], .85)
def tet_floor():
    """gạch bông: mỗi viên một bông tám cánh, bốn góc là phần tư vòng tròn nên bốn viên ghép lại thành một đồng tiền. Cánh nằm cùng mặt với nền, chung ánh sáng với nền"""
    s = .435; nx, ny = 20, 7; x0, y0 = -W/2, 0; g = .004; cols = ['#C9B08A', KEM, '#C8452E', '#1F8A76', '#F2B136']; bm = bmesh.new(); L = [[] for _ in cols]
    add = lambda k, pts: L[k].append(pts); add(0, [(-W/2, -D), (W/2, -D), (W/2, 0), (-W/2, 0)])
    for j in range(ny):
        for i in range(nx):
            cx, cy, h = x0+(i+.5)*s, y0-(j+.5)*s, s/2-g; add(1, [(cx-h, cy-h), (cx+h, cy-h), (cx+h, cy+h), (cx-h, cy+h)])
            for q in range(4):                                                 # bốn góc: vành xanh, trong lòng kem
                sx, sy = ((1, 1), (-1, 1), (-1, -1), (1, -1))[q]; a = math.pi+q*math.pi/2; X, Y = cx+sx*h, cy+sy*h; add(3, quat(X, Y, s*.245, a, a+math.pi/2, 5)); add(1, quat(X, Y, s*.180, a, a+math.pi/2, 5)); add(2, quat(X, Y, s*.095, a, a+math.pi/2, 4))
            for q in range(8):                                                 # tám cánh: bốn cánh son theo trục, bốn cánh xanh theo góc
                a = q*math.pi/4; r0, r1, w = (.050*s, .455*s, .090*s) if q % 2 == 0 else (.050*s, .335*s, .062*s); c_, d_ = math.cos(a), math.sin(a); add(2 if q % 2 == 0 else 3, [(cx+u*c_-v*d_, cy+u*d_+v*c_) for u, v in ((r0, 0), (r0+(r1-r0)*.32, -w*.86), (r0+(r1-r0)*.58, -w), (r0+(r1-r0)*.82, -w*.56), (r1, 0), (r0+(r1-r0)*.82, w*.56), (r0+(r1-r0)*.58, w), (r0+(r1-r0)*.32, w*.86))])
            add(4, [(cx+.066*s*math.cos(b*math.pi/5), cy+.066*s*math.sin(b*math.pi/5)) for b in range(10)])
    for z, k in ((0, 0), (.0004, 1), (.0008, 3), (.0012, 'kem'), (.0016, 2), (.0020, 4)):
        for kk, F in enumerate(L):
            if k == 'kem':
                if kk != 1: continue
                F = [p for p in F if len(p) == 7]
            elif kk != k: continue
            elif k == 1: F = [p for p in F if len(p) == 4]
            for p in F: f = bm.faces.new([bm.verts.new((x, y, z-.0022)) for x, y in p]); f.material_index = kk
    bm.normal_update(); [f.normal_flip() for f in bm.faces if f.normal.z < 0]; me = bpy.data.meshes.new('p'); bm.to_mesh(me); bm.free(); [me.materials.append(M(c, .4)) for c in cols]; o = bpy.data.objects.new('p', me); C.collection.objects.link(o); grp('floor', [o], wn=False)
def tet_rug():
    """chiếu hoa: chiếu cói viền đỏ, hai băng hoa văn, tua hai đầu"""
    w, d = 2.90, 1.42; R_ = [(0, 0, w, d, SON), (0, 0, w-.12, d-.12, '#F3DFAE')]; bm = bmesh.new(); cols = [SON, '#F3DFAE', NGOC, KIM]; P = [box(w, d, .012, (0, 0, 0), SON, .004)]
    def quad(x, y, a, b, k, z): f = bm.faces.new([bm.verts.new((x+u*a/2, y+v*b/2, z)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); f.material_index = k
    quad(0, 0, w-.12, d-.12, 1, .0124)
    for s in (-1, 1):
        for q, (c, t) in enumerate(((2, .030), (0, .014), (3, .012))): quad(s*(w/2-.30-q*.045), 0, t, d-.16, c, .0128)
        for i in range(9): y = (i-4)*.142; k = .050; f = bm.faces.new([bm.verts.new((s*(w/2-.175)+a, y+b, .0128)) for a, b in ((k, 0), (0, k), (-k, 0), (0, -k))]); f.material_index = 0; f = bm.faces.new([bm.verts.new((s*(w/2-.175)+a*.5, y+b*.5, .0132)) for a, b in ((k, 0), (0, k), (-k, 0), (0, -k))]); f.material_index = 3
    for r, k, n in ((.36, 0, 12), (.25, 3, 12), (.15, 2, 8)):
        for i in range(n): a = 2*math.pi*i/n; c_, d_ = math.cos(a), math.sin(a); f = bm.faces.new([bm.verts.new((u*c_*1.25-v*d_, (u*d_+v*c_), .0128+(.36-r)*.008)) for u, v in ((r*.35, 0), (r*.72, -r*.15), (r, 0), (r*.72, r*.15))]); f.material_index = k
    bm.normal_update(); [f.normal_flip() for f in bm.faces if f.normal.z < 0]; me = bpy.data.meshes.new('p'); bm.to_mesh(me); bm.free(); [me.materials.append(M(c, .8)) for c in cols]; o = bpy.data.objects.new('p', me); C.collection.objects.link(o); P.append(o)
    grp('rug', P, (-.35, -1.74, 0), (0, 0, 0), wn=False)
def shutters():
    """cửa lá sách: cánh trái mở áp tường, cánh phải mở vuông góc, nhường chỗ cho câu đối"""
    w, h = .395, WH+.16
    def leaf_():
        P = [box(w, .034, .070, (0, 0, 0), NGOC, .006), box(w, .034, .070, (0, 0, h-.070), NGOC, .006), box(w, .034, .055, (0, 0, h*.5-.03), NGOC, .006)]+[box(.055, .036, h, (s*(w/2-.0275), 0, 0), NGOC, .006) for s in (-1, 1)]
        for a, b in ((.082, h*.5-.035), (h*.5+.036, h-.082)):
            n = round((b-a)/.047)
            for i in range(n): P.append(box(w-.10, .038, .0065, (0, 0, a+(i+.5)*(b-a)/n), '#27998A', 0, 1, rot=(R(38), 0, 0)))
        return P
    x0, x1 = WX-WW/2-.10, WX+WW/2+.10; grp('shutterL', T(leaf_(), (x0-w/2*math.cos(R(9)), -.030-w/2*math.sin(R(9)), WZ-.08), (0, 0, R(9)))); grp('shutterR', T(leaf_(), (x1+.017, -.030-w/2, WZ-.08), (0, 0, R(-90))))
def blossom(at, k, c, up=(0, -1, .25), a0=0, core='#F39A1E', cup=.30):
    """một bông năm cánh, cánh hơi khum; mọi cánh chung một đỉnh ở tâm nên cả bông là một mảnh"""
    q = Vector(up).to_track_quat('Z', 'Y'); v0 = Vector(at); bm = bmesh.new(); ce = bm.verts.new(v0); P = lambda r, a, z: bm.verts.new(v0+q @ Vector((r*math.cos(a), r*math.sin(a), z)))
    for i in range(5):
        a = a0+i*2*math.pi/5; e = [P(k*r, a+d, k*cup*z) for r, d, z in ((.42, -.36, .30), (.82, -.46, .72), (1.0, -.14, 1.0), (1.0, .14, 1.0), (.82, .46, .72), (.42, .36, .30))]; bm.faces.new([ce]+e)
    n = 6; r1 = [P(k*.21, 2*math.pi*i/n, k*.16) for i in range(n)]; t = P(0, 0, k*.30)
    for i in range(n): f = bm.faces.new((r1[i], r1[(i+1) % n], t)); f.material_index = 1
    me = bpy.data.meshes.new('p'); bm.normal_update(); bm.to_mesh(me); bm.free(); me.materials.append(M(c, .7, emit=.26)); me.materials.append(M(core, .7, emit=.10)); o = bpy.data.objects.new('p', me); C.collection.objects.link(o); return o
def lixi(w=.088, h=.148, c=SON):
    """bao lì xì: thân đỏ, nắp gập, con dấu vàng"""
    return [box(w, .010, h, (0, 0, -h), c, .004), ext([(-w/2+.003, 0), (w/2-.003, 0), (0, -h*.30)], .003, '#F0503A', (0, -.0052, -.002), (0, 0, 0), b=0), cyl(.0125, .004, (0, -.0052, -h*.30), kim(), b=.001, seg=34, rot=(R(90), 0, 0)), box(w*.52, .0025, .005, (0, -.0052, -h*.72), kim(), 0, 1), box(w*.52, .0025, .005, (0, -.0052, -h*.84), kim(), 0, 1)]
def boughs(base, limbs, seed, r0=.030):
    """cành cây: mỗi nhánh lớn đẻ nhánh con; trả về các mảnh gỗ và những chỗ có thể đậu hoa"""
    random.seed(seed); P, S = [], []
    def grow(p, d, L, r, lv):
        q = [Vector(p)]; n = 4
        for i in range(n): d = (Vector(d)+Vector((random.uniform(-.24, .24), random.uniform(-.20, .14), random.uniform(-.04, .20)))).normalized(); q.append(q[-1]+d*L/n)
        P.append(tube([tuple(a) for a in q], r, '#7A5238', res=6, taper=[1-.62*i/n for i in range(n+1)]))
        for i in range(1, n+1): S.append((q[i], lv))
        for a, b in zip(q[1:], q[2:]): S.append(((a+b)/2, lv))
        if lv < 2:
            for i in range(2, n+1):
                for _ in range(1 if lv else 2 if i == n else 1): e = Vector((random.uniform(-1, 1), random.uniform(-.70, .35), random.uniform(.10, .85))); grow(q[i], (d*.55+e*.75).normalized(), L*random.uniform(.40, .56), r*.52, lv+1)
    for d, L in limbs: grow(base, d, L, r0, 0)
    return P, S
@fine(1.2)
def mai_tree(at):
    """cây mai trong chậu sứ men lam, nở kín hoa, treo bao lì xì"""
    P = [lathe([(0, 0), (.150, 0), (.162, .010), (.214, .110), (.238, .230), (.226, .330), (.216, .352), (.244, .372), (.246, .394), (.226, .400), (.204, .372), (0, .360)], m=M('#FDFBF3', .25, coat=.6), seg=60, soft=0)]
    for a, b in (((.2305, .160), (.2375, .182)), ((.2365, .262), (.2300, .284)), ((.170, .026), (.182, .046))): P.append(lathe([(a[0]+.0018, a[1]), (max(a[0], b[0])+.0044, (a[1]+b[1])/2), (b[0]+.0018, b[1])], m=M('#2B5DB4', .25, coat=.6), seg=60))
    for i in range(14): a = 2*math.pi*i/14; P.append(ball(.0145, .0060, .0145, (.2405*math.cos(a), .2405*math.sin(a), .222), M('#2B5DB4', .25, coat=.6), rot=(0, 0, a+math.pi/2), u=26, v=16))
    P.append(cyl(.205, .022, (0, 0, .352), '#8A6A4C', b=0)); random.seed(3); P += [ball(random.uniform(.014, .026), random.uniform(.014, .026), .012, (random.uniform(-.15, .15), random.uniform(-.15, .15), .376), '#EFE6D2', u=18, v=10) for _ in range(20)]
    tr = [(0, 0, .34), (.05, -.01, .56), (-.03, -.02, .80), (.03, -.02, 1.02)]; P.append(tube(tr, .046, '#6E4830', res=12, taper=[1.25, 1.0, .85, .72])); W1, S = boughs((.03, -.02, 1.00), [((-.62, -.05, .80), .92), ((.55, -.12, .90), .98), ((-.12, -.18, 1.0), 1.04), ((.24, .02, 1.0), .90), ((-.95, -.10, .42), .70), ((.92, -.16, .55), .70)], 14, .0235); W2, S2 = boughs((-.03, -.02, .84), [((.62, .10, .95), .62), ((-.78, -.20, .62), .52)], 9, .017); P += W1+W2; S += S2
    random.seed(41); got = []; n = 0
    for p, lv in sorted(S, key=lambda q: random.random()):
        if lv == 0 and random.random() < .6: continue
        for _ in range(3 if lv == 2 else 2):
            q = p+Vector((random.uniform(-.060, .060), random.uniform(-.065, .015), random.uniform(-.045, .060)))
            if n >= 250 or any((q-g).length < .047 for g in got): continue
            got.append(q); n += 1; up = Vector((random.uniform(-.75, .75), -1, random.uniform(-.15, .95))); P.append(blossom(q, random.uniform(.048, .068), ('#FFD21A', '#FFC60C', '#FFE04A')[n % 3], up, random.random()*6.28))
    for i in range(70):
        p, lv = random.choice(S); q = p+Vector((random.uniform(-.05, .05), random.uniform(-.05, .02), random.uniform(-.03, .05))); P.append(ball(.0095, .0095, .0140, q, ('#A8C94A', '#FFD84A')[i % 2], u=14, v=8))
    for i in range(34):
        p, lv = random.choice(S); a = random.random()*6.28; P.append(leaf(.070, .017, p, (R(random.uniform(-10, 60)), 0, a), ('#7DBB4B', '#B8743E')[i % 3 == 0], .4))
    grp('mai', P, at); random.seed(8); low = sorted([s for s, lv in S if lv >= 1 and s.y < .10], key=lambda s: s.z); used = []; k = 0
    for s in sorted(low, key=lambda s: abs(s.x)*-1+random.random()*.6):
        if k >= 9 or any(abs(s.x-u.x) < .150 and abs(s.z-u.z) < .30 for u in used) or s.z < .95: continue
        used.append(s); L = random.uniform(.05, .11); Q = lixi(); Q.append(tube([(0, 0, 0), (0, 0, L)], .0022, kim(), res=4)); grp('bao%d' % k, T(Q, (0, 0, -L), (0, 0, R(random.uniform(-16, 16)))), (at[0]+s.x, at[1]+s.y-.055, at[2]+s.z-.004), wn=False); piv('bao%d' % k, at[0]+s.x, at[1]+s.y-.055, at[2]+s.z); k += 1
def dao_vase(at):
    """bình đào trên bệ cửa: hồng đậm bên vàng của mai"""
    P = [lathe([(0, 0), (.044, 0), (.050, .006), (.078, .070), (.070, .135), (.036, .178), (.030, .205), (.040, .228), (.034, .230), (.024, .205), (0, .19)], m=M('#FDFBF3', .22, coat=.7), soft=3, seg=52), lathe([(.0775, .058), (.0808, .070), (.0780, .084)], m=M('#2B5DB4', .22, coat=.7), seg=52), lathe([(.0365, .176), (.0380, .180), (.0350, .186)], m=M('#2B5DB4', .22, coat=.7), seg=52)]
    W1, S = boughs((0, 0, .20), [((-.34, -.05, 1.0), .46), ((.30, -.10, 1.0), .50), ((.02, -.05, 1.0), .40)], 27, .0095); P += W1; random.seed(12); got = []
    for p, lv in S:
        q = p+Vector((random.uniform(-.02, .02), random.uniform(-.03, 0), random.uniform(-.01, .02)))
        if q.z < .30 or q.y > .05 or any((q-g).length < .036 for g in got): continue
        got.append(q); P.append(blossom(q, random.uniform(.027, .036), (DAO, '#FF76A0', '#FFB3C8')[len(got) % 3], (random.uniform(-.6, .6), -1, random.uniform(0, .9)), random.random()*6, '#F4436C'))
    grp('dao', P, at)
@fine(1.25)
def con_de(at, yaw, s=1.0):
    """con dê năm Mùi: lông xù trắng, sừng vàng cong, khăn đỏ chuông vàng"""
    random.seed(5); wool = '#FFFAF0'; skin = '#F6D9BC'; B = [ball(.175, .130, .135, (0, 0, .330), wool, u=40, v=26)]
    for i in range(86):
        t = math.acos(1-2*(i+.5)/86); a = i*2.39996; x, y, z = math.sin(t)*math.cos(a), math.sin(t)*math.sin(a), math.cos(t); B.append(ball(.043, .043, .040, (x*.172, y*.130, .330+z*.132), wool, u=16, v=10))
    B += [ball(.040, .036, .040, (-.215, 0, .400), wool, u=20, v=14), ball(.075, .070, .090, (.150, 0, .430), wool, u=26, v=16)]
    P = [melt(B, M(wool, .85), .0125, 5, .34)]
    for x, y in ((.095, .066), (.095, -.066), (-.105, .066), (-.105, -.066)): P += [cyl(.0265, .20, (x, y, .040), skin, r2=.034, b=.006, seg=26), cyl(.030, .042, (x, y, 0), '#7A5238', r2=.0275, b=.008, seg=26)]
    P += [lathe([(.088, -.012), (.100, -.006), (.102, .006), (.092, .014), (.080, .010), (.078, -.006)], (.168, 0, .468), M(SON, .7), 44, rot=(0, R(24), 0)), ext([(-.026, 0), (.026, 0), (.040, -.125), (0, -.108), (-.040, -.125)], .010, SON, (.262, -.030, .440), (R(-6), 0, R(74)), b=.003)]
    grp('de', T(P, (0, 0, 0), (0, 0, 0), s), at, (0, 0, R(yaw))); H_ = [ball(.092, .080, .092, (0, 0, .062), skin, u=44, v=28), ball(.056, .052, .046, (.074, 0, .034), '#FFE6D0', u=36, v=22), ball(.0145, .020, .0110, (.124, 0, .049), '#B4694F', u=26, v=16)]
    for q in (-1, 1):
        H_ += [ball(.0125, .0075, .0170, (.069, q*.056, .080), INK, rot=(0, 0, R(q*38)), u=28, v=18), ball(.0042, .0030, .0050, (.0755, q*.0605, .0875), '#FFFFFF', u=14, v=10), ball(.017, .0075, .0105, (.071, q*.061, .046), '#FF9C8C', rot=(0, 0, R(q*36)), u=20, v=12), ball(.060, .020, .030, (-.022, q*.110, .066), skin, rot=(R(q*-20), R(8), R(q*-104)), u=28, v=16)]
        H_.append(tube([(-.004, q*.034, .138), (-.022, q*.046, .196), (-.066, q*.062, .224), (-.112, q*.076, .206), (-.124, q*.088, .158)], .0185, M('#E2A54A', .4, coat=.4), res=14, taper=[1.15, 1.05, .85, .58, .18]))
    fur = [ball(.034, .030, .028, (.030*math.cos(a), .036*math.sin(a), .142+.010*(i % 2)), wool, u=16, v=10) for i, a in enumerate([k*1.05 for k in range(6)])]; H_.append(melt(fur+[ball(.036, .036, .030, (0, 0, .146), wool, u=18, v=12)], M(wool, .85), .0075, 4, .40)); H_.append(lathe([(0, -.056), (.0075, -.040), (.0165, -.012), (.013, .004), (0, .010)], (.076, 0, -.012), wool, 26, soft=3))
    H_ += [tube([(.120, -.014, .026), (.126, 0, .020), (.120, .014, .026)], .0028, '#B4694F', res=6), ball(.0230, .0230, .0230, (.085, 0, -.105), kim(.18), u=40, v=26), box(.036, .0036, .0036, (.106, 0, -.112), '#8A5A1E', .001, 1, rot=(0, 0, R(90)))]
    m = Matrix.Translation(at) @ Euler((0, 0, R(yaw))).to_matrix().to_4x4() @ Matrix.Scale(s, 4); p = m @ Vector((.205, 0, .505)); grp('dehead', T(H_, (0, 0, 0), (R(0), R(6), R(-26)), s), tuple(p), (0, 0, R(yaw)), wn=False); piv('dehead', *(m @ Vector((.180, 0, .470))))
def mam_qua(x, y):
    """mâm quả miền Nam: mãng cầu, dừa, đu đủ, xoài, sung, trái thơm trên cùng; hai bên là cặp dưa hấu dán giấy đỏ"""
    h = .60; P = [cyl(.250, .034, (x, y, 0), GU, b=.012, seg=56), lathe([(0, 0), (.060, 0), (.046, .040), (.030, .10), (.046, .20), (.030, .30), (.044, .44), (.085, .55), (0, .56)], (x, y, .030), GU, 40, soft=2), cyl(.345, .040, (x, y, h-.012), GU, b=.014, seg=64), cyl(.300, .006, (x, y, h+.027), '#B8683A', b=.002, seg=64)]; grp('ban', P)
    z = h+.034; P = [lathe([(0, 0), (.070, 0), (.074, .010), (.052, .030), (.058, .050), (.190, .078), (.206, .096), (.196, .098), (.060, .066), (0, .064)], (x, y, z), M('#FDFBF3', .22, coat=.7), 60), lathe([(.2020, .090), (.2075, .096), (.2020, .100)], (x, y, z), M('#2B5DB4', .22, coat=.7), 60)]; z += .082; add = P.append
    add(ball(.078, .074, .074, (x-.085, y-.040, z+.068), M('#6FAE3D', .45, coat=.3), u=40, v=26)); add(cyl(.026, .010, (x-.100, y-.062, z+.134), '#F7F3E4', b=.003, seg=30, rot=(R(18), R(-14), 0)))                                    # dừa
    add(ball(.056, .056, .098, (x+.088, y-.048, z+.074), M('#F6A02B', .4, coat=.3), rot=(R(24), R(58), 0), u=40, v=26)); add(ball(.047, .047, .080, (x+.052, y+.060, z+.080), M('#E8B23A', .4, coat=.3), rot=(R(-20), R(50), 0), u=34, v=22))      # đu đủ
    for dx_, dy_, dz_, a in ((-.010, -.118, .036, 78), (.060, -.128, .034, 96), (.128, -.075, .034, 60)): add(ball(.036, .034, .052, (x+dx_, y+dy_, z+dz_), M('#FFC61E', .35, coat=.4), rot=(0, R(a), R(a*.4)), u=30, v=20))       # xoài
    random.seed(7); add(ball(.050, .050, .056, (x-.010, y-.050, z+.112), M('#86B94A', .5), u=30, v=20))
    for i in range(34): t = math.acos(1-2*(i+.5)/34); a = i*2.39996; add(ball(.0125, .0125, .0125, (x-.010+.050*math.sin(t)*math.cos(a), y-.050+.050*math.sin(t)*math.sin(a), z+.112+.056*math.cos(t)), '#9CCB5C', u=12, v=8))        # mãng cầu
    for i in range(15): add(ball(.0165, .0165, .0175, (x-.150+random.uniform(-.034, .030), y-.100+random.uniform(-.026, .024), z+.022+.017*(i//5)), ('#5E8A34', '#A9653C', '#7FA23F')[i % 3], u=16, v=10))                         # sung
    for dx_, dy_ in ((-.055, -.135), (.012, .030), (-.075, .070)): add(ball(.0305, .0305, .0275, (x+dx_, y+dy_, z+.030), M('#FF8A1C', .45, coat=.3), u=26, v=16))
    zz = z+.150; add(ball(.056, .056, .080, (x+.022, y+.006, zz+.062), '#D98A1E', u=30, v=20))
    for i in range(52): t = math.acos(1-2*(i+.5)/52); a = i*2.39996; add(ball(.0110, .0110, .0110, (x+.022+.055*math.sin(t)*math.cos(a), y+.006+.055*math.sin(t)*math.sin(a), zz+.062+.079*math.cos(t)), ('#F0A830', '#E2922A')[i % 2], u=10, v=6))
    for i in range(19): a = i*2.39996; t = i/19; add(leaf(.120-.035*t, .0125, (x+.022+.012*math.cos(a), y+.006+.012*math.sin(a), zz+.136), (R(34+44*t), 0, a), ('#3E8F4C', '#55A85A')[i % 2], .55))                                           # thơm
    for p in P: p.matrix_world = Matrix.Translation((x, y, h+.034)) @ Matrix.Scale(1.24, 4) @ Matrix.Translation((-x, -y, -h-.034)) @ p.matrix_basis
    grp('mam', P)
    def melon(q, mx, my, r):
        bm = bmesh.new(); u, v = 40, 20; bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=1)
        for f in bm.faces:
            c = f.calc_center_median(); a = (math.atan2(c.y, c.x)/(2*math.pi)*u) % u; f.material_index = 1 if int(a) % 5 in (0, 1) else 0
        for w in bm.verts: w.co = Vector((w.co.x*r, w.co.y*r, w.co.z*r*1.10+r*1.08))
        me = bpy.data.meshes.new('p'); bm.to_mesh(me); bm.free(); me.materials.append(M('#3F9445', .35, coat=.4)); me.materials.append(M('#1C5B2C', .35, coat=.4)); [setattr(p, 'use_smooth', True) for p in me.polygons]; o = bpy.data.objects.new('p', me); C.collection.objects.link(o)
        k = .088; Q = [o, tube([(0, 0, r*2.16), (.006, 0, r*2.16+.022), (.022, 0, r*2.16+.034)], .0055, '#6E8A4A', res=6), box(k, .003, k, (0, -r-.0015, r*1.08-k*.5), SON, 0, 1), box(k*.80, .003, k*.80, (0, -r-.0030, r*1.08-k*.40), kim(), 0, 1), box(k*.70, .003, k*.70, (0, -r-.0042, r*1.08-k*.35), SON, 0, 1)]
        for p in Q[2:]: p.matrix_world = Matrix.Translation((0, 0, r*1.08)) @ Euler((0, R(45), 0)).to_matrix().to_4x4() @ Matrix.Translation((0, 0, -r*1.08)) @ p.matrix_basis
        Q.append(blossom((0, -r-.0062, r*1.08), .024, '#FFE08A', (0, -1, 0), .3, KIM, .1)); grp('dua%d' % q, Q, (mx, my, 0), (0, 0, R(-14 if q else 12)))
    melon(0, x-.315, y-.170, .150); melon(1, x+.345, y-.190, .142)
@fine(1.5)
def tra_mut(x, y, z):
    """ấm trà sứ men lam, hai chén, khay mứt sáu ngăn"""
    B = M('#2B5DB4', .22, coat=.7); S_ = M('#FDFBF3', .20, coat=.8); x -= .03; P = [cyl(.150, .010, (0, 0, 0), GU, b=.003, seg=60), cyl(.140, .003, (0, 0, .0095), '#B8683A', b=0, seg=60), lathe([(0, 0), (.040, 0), (.046, .004), (.070, .040), (.070, .068), (.044, .094), (.034, .098), (0, .099)], (-.030, .020, .012), S_, 56, soft=3), lathe([(.0690, .046), (.0725, .054), (.0690, .062)], (-.030, .020, .012), B, 56), lathe([(.034, .098), (.030, .106), (.010, .112), (.008, .118), (.012, .126), (0, .132)], (-.030, .020, .012), S_, 44)]
    P += [tube([(.030, .020, .052), (.068, .020, .066), (.088, .020, .098), (.098, .020, .112)], .0115, S_, res=12, taper=[1.4, 1.0, .75, .62]), tube([(-.092, .020, .092), (-.128, .020, .092), (-.134, .020, .054), (-.096, .020, .040)], .0068, S_, res=12)]
    for q in ((.040, -.075), (-.060, -.090)): P += [lathe([(0, 0), (.014, 0), (.016, .004), (.030, .036), (.0275, .037), (.013, .008), (0, .007)], (q[0], q[1], .012), S_, 44), lathe([(.0295, .031), (.0315, .035), (.0300, .037)], (q[0], q[1], .012), B, 44), cyl(.0255, .002, (q[0], q[1], .040), '#C98A34', b=0, seg=36)]
    grp('tea', P, (x, y, z)); STEAM.append((x+.040, y-.075, z+.055)); STEAM.append((x+.070, y+.02, z+.130))
def mut_tray(x, y, z):
    P = [cyl(.108, .016, (0, 0, 0), M(SON, .25, coat=.7), b=.004, seg=60), lathe([(.100, .014), (.110, .016), (.110, .036), (.103, .037), (.100, .018)], m=M(SON, .25, coat=.7), seg=60), lathe([(.1035, .0355), (.1105, .0365), (.1035, .0385)], m=kim(), seg=60), cyl(.030, .018, (0, 0, .015), M(SON, .25, coat=.7), b=.003, seg=40)]
    for i in range(6): a = 2*math.pi*i/6; P.append(box(.072, .004, .018, (.066*math.cos(a), .066*math.sin(a), .015), kim(), 0, 1, rot=(0, 0, a)))
    random.seed(9); cs = ('#FFFFFF', '#FF9DB4', '#8FCB5A', '#FFB52E', '#C4452E', '#F6E2B8')
    for i in range(6):
        for k in range(7): a = 2*math.pi*(i+.5)/6+random.uniform(-.34, .34); r = random.uniform(.044, .088); P.append(ball(.0125, .0095, .0080, (r*math.cos(a), r*math.sin(a), .023+.008*(k > 3)), cs[i], rot=(0, 0, random.random()*3), u=14, v=8))
    for k in range(5): a = k*1.2566; P.append(ball(.0105, .0085, .0075, (.013*math.cos(a), .013*math.sin(a), .038), '#7E3D1E', u=14, v=8))
    grp('mut', P, (x, y, z))
def banh(x, y, z):
    """bánh chưng vuông buộc lạt đỏ, chồng cạnh cặp bánh tét"""
    G_, L_, H2 = '#4E8F3C', '#D9E2A8', '#3C7A30'; P = []; w, h = .230, .078
    for k, (dz_, a) in enumerate(((0, 4), (h+.002, -9))):
        Q = [box(w, w, h, (0, 0, 0), (G_, '#5A9C46')[k], .012)]
        for s in (-1, 1): q = SON if k else L_; Q += [box(.010, w+.006, h+.005, (s*w*.19, 0, -.0025), q, .001, 1), box(w+.006, .010, h+.005, (0, s*w*.19, -.0025), q, .001, 1)]
        P += T(Q, (0, 0, dz_), (0, 0, R(a)))
    P += [box(.075, .060, .003, (0, -.002, h*2+.004), SON, 0, 1, rot=(0, 0, R(-9))), blossom((0, -.002, h*2+.010), .021, '#FFE08A', (0, -.2, 1), .3, KIM, .1)]
    for k, (yy, zz) in enumerate(((.03, .052), (-.080, .052))):
        L = .270; Q = [cyl(.050, L, (0, 0, -L/2), (H2, G_)[k], b=.012, seg=44)]
        for i in range(5): Q.append(lathe([(.0498, -.004), (.0525, 0), (.0498, .004)], (0, 0, (i-2)*L*.19), L_, 44))
        P += T(Q, (.285, yy, zz), (0, R(90), R(5-9*k)))
    grp('banh', P, (x, y, z), (0, 0, R(6)))
def cuc(q, x, y, c, s=1.0):
    """chậu cúc mâm xôi: một vòm hoa tròn kín"""
    P = [lathe([(0, 0), (.090, 0), (.098, .008), (.128, .150), (.138, .160), (.138, .186), (.126, .190), (.116, .165), (0, .160)], m=(SON, '#2B5DB4')[q], seg=48), lathe([(.1215, .108), (.1270, .114), (.1300, .134), (.1255, .138)], m=kim(), seg=48)]; n = 74
    P.append(ball(.150, .150, .125, (0, 0, .235), '#4C8A3C', u=30, v=18))
    for i in range(n): t = math.acos(1-1.18*(i+.5)/n); a = i*2.39996; P.append(ball(.0265, .0265, .0225, (.165*math.sin(t)*math.cos(a), .165*math.sin(t)*math.sin(a), .235+.138*math.cos(t)), c[i % 3], rot=(0, t, a), u=12, v=7))
    grp('cuc%d' % q, T(P, (0, 0, 0), (0, 0, 0), s), (x, y, 0))
@fine(1.25)
def den_long(q, x, y, z, r):
    """đèn lồng lụa đỏ: gân tre, nắp gỗ mạ vàng, tua chỉ"""
    n = 9; P = [ball(r, r, r*.80, (0, 0, 0), M('#E22B1C', .55, emit=.10), u=44, v=26)]+[tube([(r*1.006*math.cos(b)*math.sin(R(t)), r*1.006*math.sin(b)*math.sin(R(t)), r*.805*math.cos(R(t))) for t in range(14, 167, 19)], .0030, '#FFB23A', res=5) for b in (2*math.pi*i/n for i in range(n))]
    P += [cyl(r*.36, .026, (0, 0, r*.755), kim(), b=.006, seg=40), cyl(r*.36, .026, (0, 0, -r*.755-.026), kim(), b=.006, seg=40), tube([(0, 0, r*.78), (0, 0, HT-z)], .0040, '#8A4A26', res=4), ball(.016, .016, .016, (0, 0, -r*.755-.060), kim(), u=22, v=14)]
    for i in range(9): a = 2*math.pi*i/9; P.append(tube([(.009*math.cos(a), .009*math.sin(a), -r*.755-.070), (.013*math.cos(a), .013*math.sin(a), -r*.755-.130), (.016*math.cos(a), .016*math.sin(a), -r*.755-.190)], .0042, (SON, '#FF6A3A')[i % 2], res=4))
    grp('den%d' % q, P, (x, y, z), wn=False); piv('den%d' % q, x, y, HT-1.0); GLOW.append((x, y-r*.5, z, '#FF7A2E', r*5.2))
def doi(q, x):
    """một vế đối: giấy đỏ, trục gỗ hai đầu; chữ do web viết"""
    w, z0, h = .172, 1.52, 1.56; P = [box(w, .006, h, (0, -.004, 0), SON, .001, 1), box(w-.024, .0065, h-.10, (0, -.0045, .05), '#E23A28', .001, 1)]
    for z in (-.014, h-.012): P += [cyl(.0135, w+.052, (-(w+.052)/2, -.012, z+.013), GU, b=.003, seg=26, rot=(0, R(90), 0))]+[ball(.0165, .0165, .0165, (s*(w+.052)/2, -.012, z+.013), kim(), u=24, v=14) for s in (-1, 1)]
    P += [tube([(-.050, -.010, h+.006), (0, -.006, h+.072), (.050, -.010, h+.006)], .0028, SON, res=4), ball(.010, .010, .010, (0, -.008, h+.072), kim(), u=18, v=12)]; grp('doi%d' % q, P, (x, 0, z0)); piv('doi%d' % q, x, 0, z0+h+.07); decal('doi%d' % q, w-.024, h-.10, (-(w-.024)/2, -.0118, .05), loc=(x, 0, z0))
def khan_dong(at, rot, r, c1, c2):
    """khăn đóng: năm vành khăn xếp chồng, vành trên lấn vành dưới"""
    P = []; m = Matrix.Translation(at) @ Euler(rot).to_matrix().to_4x4()
    for i in range(5): z = r*.17*i; q = r*(1.0+.020*i); o = lathe([(q*.86, -r*.075), (q, -r*.06), (q*1.05, r*.03), (q*1.0, r*.12), (q*.86, r*.13)], m=(c1, c2)[i % 2], seg=52); o.matrix_world = m @ Matrix.Translation((0, 0, z)); P.append(o)
    b = blossom((0, -r*1.12, r*.36), r*.30, MAI, (0, -1, .1), .3, '#F39A1E', .25); b.matrix_world = m @ b.matrix_basis; return P+[b]
def lan_mua():
    """đoàn lân múa ngang cửa sổ: đầu lân đỏ, thân vải ngũ sắc, hai người múa chỉ thấy chân"""
    F, G_ = '#FFF7E6', kim(); P = [ball(.150, .140, .125, (.33, 0, .36), M(SON, .5), u=36, v=22), ball(.040, .040, .060, (.35, 0, .500), G_, rot=(0, R(-14), 0), u=26, v=18), cyl(.110, .050, (.425, 0, .285), '#FF8A2A', r2=.120, b=.014, seg=36, rot=(0, R(96), 0)), lathe([(0, 0), (.112, 0), (.118, .012), (.110, .034), (.030, .046), (0, .046)], (.430, 0, .195), M(SON, .5), 36, rot=(0, R(14), 0)), ball(.030, .034, .026, (.480, 0, .345), '#35B07A', u=24, v=14)]
    for s in (-1, 1): P += [ball(.043, .030, .050, (.405, s*.075, .415), '#FFFFFF', u=30, v=18), ball(.020, .014, .025, (.436, s*.086, .412), INK, u=22, v=14), lathe([(.040, -.004), (.050, 0), (.040, .006)], (.392, s*.078, .415), G_, 32, rot=(0, R(76), R(s*14))), ball(.058, .016, .034, (.270, s*.140, .455), '#FF8A2A', rot=(R(s*-26), R(-34), 0), u=24, v=14)]
    fur = [((.405+.030*math.cos(a), .115*math.sin(a), .480+.018*math.cos(a*2)), .019) for a in [(-1.5+i*.375) for i in range(9)]]+[((.500, .100*math.sin(a), .205-.016*math.cos(a)), .017) for a in [(-1.4+i*.35) for i in range(9)]]+[((.235, .140*math.cos(a), .360+.130*math.sin(a)), .024) for a in [i*.4189 for i in range(15)]]
    P += [ball(q, q, q, p, F, u=14, v=9) for p, q in fur]; cs = (SON, '#FFC531', '#1F9A78', '#FF8A2A', SON, '#FFC531'); n = 6
    for i in range(n):                                                          # thân: vòm vải từng khúc màu, viền lông trắng
        x0, x1 = .24-i*.115, .24-(i+1)*.115; bm = bmesh.new(); hz = lambda x: .315+.050*math.sin((x+.45)*5.2); g = [[bm.verts.new((x, .125*math.cos(a)*(1.10 if a < .3 or a > 2.84 else 1), hz(x)-.17+.205*math.sin(a) if .2 < a < 2.94 else hz(x)-.215)) for a in (0, .35, .80, 1.25, 1.57, 1.89, 2.34, 2.79, math.pi)] for x in (x0, (x0+x1)/2, x1)]
        for a, b in zip(g, g[1:]):
            for j in range(8): bm.faces.new((a[j], a[j+1], b[j+1], b[j]))
        P.append(fin(bm, M(cs[i], .7))); P += [ball(.0145, .0145, .0145, (x1, .131*math.cos(a), hz(x1)-.17+.212*math.sin(a)), F, u=10, v=6) for a in [.25+k*.44 for k in range(7)]]
    P += [tube([(-.45, 0, .40), (-.52, 0, .47), (-.50, 0, .54)], .020, '#FF8A2A', res=8, taper=[1, .9, .4])]
    for x in (.30, .20, -.24, -.36): P += [cyl(.030, .150, (x, -.045, .020), '#FFC531', r2=.040, b=.006, seg=22), ball(.040, .040, .024, (x, -.045, .060), F, u=18, v=10), box(.082, .046, .030, (x+.014, -.045, 0), '#2A2F45', .012)]
    grp('lan', P, (WX, .400, WZ+.03), wn=False)
def phao(x, y, z, n):
    """dây pháo đỏ trang trí: từng cặp pháo so le, đầu dây buộc nơ vàng"""
    P = [tube([(0, 0, 0), (0, 0, -n*.052-.02)], .0040, KIM, res=4), ball(.017, .017, .017, (0, 0, 0), kim(), u=22, v=14)]
    for i in range(n):
        for s in (-1, 1): a = R(s*38); Q = [cyl(.0135, .066, (0, 0, -.066), M(SON, .5), b=.002, seg=22), lathe([(.0132, -.0040), (.0145, 0), (.0132, .0040)], (0, 0, -.014), kim(), 22), lathe([(.0132, -.0040), (.0145, 0), (.0132, .0040)], (0, 0, -.054), kim(), 22)]; P += T(Q, (s*.006, -.012*(i % 2), -.030-i*.052), (R(i*37 % 30-15), -a, 0))
    P += [tube([(0, 0, -n*.052-.03), (.004, 0, -n*.052-.10)], .0065, SON, res=4, taper=[1.4, .5])]; grp('phao', P, (x, y, z), wn=False); piv('phao', x, y, z)
def tet_lights(mode):
    if mode == 'lamp':
        for x, y, z, c, k in GLOW: light('POINT', (x, y-.34, z-.40), (0, 0, 0), 9, (1, .54, .24), .20)
    if mode == 'sun': light('AREA', (WX-.1, -.10, WZ+WH*.55), (R(-90), 0, 0), 16, (1, .90, .66), WW*.8, WH*.8)
def fest_tet():
    mai_tree((-3.60, -.98, 0)); dao_vase((WX+.60, -.105, WZ-.08)); con_de((-1.34, -1.40, .014), -52, 1.42); mam_qua(1.385, -.86); mut_tray(.440, -1.045, .98); banh(-2.44, -.40, .655); cuc(0, -2.62, -1.22, ('#FFC21F', '#FFB000', '#FFD75A')); cuc(1, .74, -1.40, ('#FF9A2E', '#FF8416', '#FFB04A'), .88)
    den_long(0, 1.835, -.98, 3.045, .172); den_long(1, 2.52, -.72, 3.20, .118); den_long(2, -2.80, -.80, 3.16, .128); doi(0, -2.105); doi(1, .888); lan_mua(); phao(3.085, -.50, 2.18, 13)
    # hoành phi: chữ web viết lên những tấm giấy đỏ hình thoi, xâu trên dây
    P, n, dx = [], 17, .160; x0 = -.62-(n-1)/2*dx; pts = [(x0+i*dx, -.055, 3.395-.060*math.sin(math.pi*i/(n-1))) for i in range(n)]; P.append(tube([(x0-.09, -.050, 3.42)]+pts+[(pts[-1][0]+.09, -.050, 3.42)], .0055, kim(), res=4)); k = .1005
    for i, (x, y, z) in enumerate(pts): P += [ext([(0, 0), (k, -k), (0, -2*k), (-k, -k)], .010, kim(), (x, -.068, z-.010), (0, R((-1)**i*2.2), 0), b=.002), ext([(0, 0), (k*.88, -k*.88), (0, -1.76*k), (-k*.88, -k*.88)], .010, SON, (x, -.0725, z-.010-k*.12), (0, R((-1)**i*2.2), 0), b=.002)]
    grp('garland', P); decal('garland', n*dx, .30, (x0-dx/2, -.0760, 3.10)); global GARLAND; GARLAND = [[round((x-(x0-dx/2))/(n*dx), 4), round((z-3.10)/.30, 4)] for x, _, z in pts]
    # khăn đóng cho mèo và heo; bao lì xì và tiền vàng trên bàn
    cm = Matrix.Translation((WX+.24, -.41, .655)) @ Euler((0, 0, R(-6))).to_matrix().to_4x4(); grp('hatcat', khan_dong(tuple(cm @ Vector((-.262, -.118, .182+.074))), (R(6), R(-7), 0), .078, '#2453A8', '#3A6CC6'), wn=False); grp('hatpig', khan_dong((2.24-.100, -.35-.030, .85+.414), (R(4), R(-14), 0), .100, SON, '#F0503A'), wn=False)
    P = []
    for i, (x, y, a) in enumerate(((0, 0, 14), (.030, -.050, -10), (-.045, -.030, 38))): P += T([*T(lixi(.090, .150), (0, 0, 0), (R(-90), 0, 0))], (x, y+.075, .008+i*.011), (0, 0, R(a)))
    for i in range(5): P.append(cyl(.0185, .0042, (.112+(i % 2)*.004, -.020+(i // 3)*.002, .0002+i*.0043), kim(), b=.001, seg=34))
    P.append(cyl(.0185, .0042, (.150, -.055, .0002), kim(), b=.001, seg=34)); grp('lixi', P, (-1.34, -1.02, .98))
SKIN_TET = dict(WALL=VOI, WALL2=NGOC, TRIM='#FFF6E2', OAK=GU, OAK2='#7E3F20', OAK3='#EBCB9F', CORAL=SON, MINT='#1F8A76',
    wall=tet_wall, floorfn=tet_floor, rug=tet_rug, shutters=shutters, plinth='#D9B988', panel='#FBE8C2', cushion=SON, cal=('#E2382A', '#B9261B'), shelfback='#8C4826', boxes=(SON, '#B9261B', '#FFE3A3', '#1F8A76'), bigbooks=(SON, '#FFE3A3', '#1F8A76', KIM), wire='#8A4A26', mug=tra_mut, lights=tet_lights, fairylight=(.26, 1.2),
    binders=(SON, '#F2B136', '#1F8A76', '#FFF1CF', '#B9261B'), slipper=SON, drawers=('#FBE8C2', '#F2D79C'), cap=('#8E2119', '#741911'))
FEST['tet'] = dict(build=fest_tet, skin=SKIN_TET, room=True, layers=('lamp', 'night', 'sun', 'amb'), flat=('rug', 'floor'), hide=['plant', 'pillow', 'stool', 'slippers', 'paperball', 'backpack', 'cactus', 'vase', 'basket'], follow=dict(hatcat='cathead', hatpig='piggy', dehead='de', dua0='mam', dua1='mam', ban='mam', **{'bao%d' % i: 'mai' for i in range(9)}), ghost=['lan'], fixed=['doi0', 'doi1', 'shutterL', 'shutterR', 'ban'],
    dens=dict(shell=.46, floor=.62, rug=.60, mai=1.05, dao=1.6, de=1.5, dehead=3.2, mam=1.7, dua0=1.2, dua1=1.2, ban=.9, tea=2.4, mut=2.2, banh=1.5, cuc0=1.0, cuc1=1.0, den0=1.1, den1=1.2, den2=1.2, doi0=.7, doi1=.7, shutterL=.75, shutterR=.75, garland=.9, hatcat=3.0, hatpig=2.4, lixi=2.0, lan=1.5, phao=1.2, **{'bao%d' % i: 1.8 for i in range(9)}),
    small=dict(mai=.16, dao=.12, cuc0=.07, cuc1=.07, mam=.06, mut=.05, garland=.05, phao=.08, lan=.06, de=.05, dehead=.05),
    gloss=dict(mai=.05, dao=.08, dehead=.06, mam=.22, dua0=.30, dua1=.30, ban=.20, tea=.45, mut=.30, banh=.05, den0=.18, den1=.18, den2=.18, doi0=.05, doi1=.05, garland=.25, hatcat=.10, hatpig=.10, lixi=.20, lan=.15, phao=.15, floor=.05, desk=.14, cabinet=.12, shelf=.10, board=.08))
