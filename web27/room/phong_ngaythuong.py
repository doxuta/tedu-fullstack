# -*- coding: utf-8 -*-
"""Phòng ngày thường, dùng quanh năm khi không có lễ (và cho những dịp nhỏ chưa có phòng riêng). room.py nạp thẳng tệp này vào.

Ý: lớp học một buổi sáng đẹp trời. Tường xanh da trời, nửa dưới ốp gỗ kem, rèm vàng nắng, thảm đỏ cam có ông mặt trời, gỗ sồi mật ong.
Phòng này đi theo giờ thật nên nướng đủ năm lớp ánh sáng: nắng, ánh sáng phòng, đêm, đèn, pháo hoa."""
def ngay_rug():
    X, Y = -.35, -1.72; seam = [(1.0, '#FFF6E6', .030), (.955, '#FF6B4F', .034), (.80, '#FFF6E6', .037), (.775, '#FF6B4F', .040), (0, None, .040)]; P = []
    for (q, c, z), (q1, _, _) in zip(seam, seam[1:]): P.append(lathe([(q, 0), (q, z-.006), (q-.006, z), (max(q1-.012, 0), z)], m=c, seg=130))
    for p in P: p.scale = (1.72, .92, 1)
    P += [cyl(.235, .0012, (0, 0, .0400), '#FFD34D', b=0, seg=70), burst(0, 0, .0405, .60, 28, '#FFD34D', .0125, 2)]
    for i in range(26): a = 2*math.pi*(i+.5)/26; P.append(cyl(.030, .0012, (1.515*math.cos(a), .812*math.sin(a), .0342), ('#FFD34D', '#FFF6E6')[i % 2], b=0, seg=30))
    grp('rug', P, (X, Y, 0))
SKIN_BASE = dict(WALL='#4A9BF3', TRIM='#FFFDF6', OAK='#E2A364', OAK2='#C08246', OAK3='#F6D8B4', CORAL='#FF6B4F', MINT='#2CC2A0',
    paper=[('#55A4F8', .300), ('#4A99F0', .300)], bead=[('#FFF6E6', .118), ('#E7D7B8', .011)], floor0='#B98452', floor=['#EDBC87', '#E5B07A', '#F2C795', '#DFA96F', '#EBB882'], rug=ngay_rug, curtain='#FFC83A', tie='#FF6B4F',
    plinth='#DCC49A', panel='#FFF1D9', cushion='#FF8067', shelfback='#F3D3A6', boxes=('#FF7A5C', '#E8604A', '#FFD34D', '#2CC2A0'), bigbooks=('#FF6B4F', '#FFF3DC', '#2CC2A0', '#FFC83A'), wire='#5B6690', drawers=('#FFD860', '#FF9A82'), slipper='#FF8FAE')
FEST['base'] = dict(build=lambda: None, skin=SKIN_BASE, room=True, plain=True, layers=('lamp', 'flash', 'night', 'sun', 'amb'), hide=[], follow={}, dens=dict(shell=.46, floor=.55, curtainL=.85, curtainR=.85))
