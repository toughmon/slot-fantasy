"""슬라임, 고블린, 늑대, 고목 거인 스프라이트 시트 제작. 모두 왼쪽을 본다.

실행: uv run --with opencv-python-headless --with numpy python tools/sprites/monsters.py [slime goblin wolf treant]
"""
import sys

import cv2
import numpy as np

from rig import Rig, cos, ease, sin


def dark(layer, k=0.75):
    out = layer.copy()
    out[..., :3] *= k
    return out


def shift(x, y):
    return np.array([[1, 0, x], [0, 1, y], [0, 0, 1.0]])


def slime():
    r = Rig("design/cutouts/monsters/slime.png", 110)
    foot = (74, 151)
    # 눈을 주변 색으로 메운 뒤 감은 눈을 그린다.
    m = r.m
    face = np.uint8(np.clip(r.art[..., :3], 0, 1) * 255)
    spots = ((36, 93), (81, 94))
    eyes = np.zeros(face.shape[:2], np.uint8)
    for ex, ey in spots:
        cv2.ellipse(eyes, (ex + m, ey + m), (11, 15), 0, 0, 360, 1, -1)
    filled = cv2.inpaint(face, eyes, 5, cv2.INPAINT_TELEA).astype(np.float32) / 255
    closed = np.dstack([filled, np.ones(filled.shape[:2], np.float32)]) * eyes[..., None]
    for ex, ey in spots:
        r.line(closed, (ex - 8, ey + 2), (ex + 8, ey + 2), 4)

    def bake(sy=1.0, x=0, y=0, tilt=0, wobble=0, phase=0, blink=False):
        art = r.compose([(r.art, None), (closed, None)]) if blink else r.art
        def jelly(px, py):
            h = np.clip((foot[1] - py) / 145, 0, 1.2)
            return wobble * h * np.sin((h * 0.6 + phase) * 2 * np.pi) + tilt * h ** 1.5, np.zeros_like(px)
        return r.compose([(r.warp(art, jelly), None)], r.turn(foot, 0, (x, -y), (1 / np.sqrt(sy) ** 1.25, sy)))

    r.add("idle", [bake(1 + 0.05 * sin(i / 12), wobble=3, phase=i / 12, blink=i == 9) for i in range(12)], 12, True)
    run = []
    for i in range(12):
        p = i / 12
        sy = ease([(0, 0.76), (0.18, 0.72), (0.34, 1.24), (0.6, 1.08), (0.8, 1.12), (0.9, 0.8), (1, 0.76)], p)
        air = np.clip((p - 0.24) / 0.62, 0, 1)
        run.append(bake(sy, y=46 * np.sin(air * np.pi), tilt=-10 * np.sin(air * 2 * np.pi), wobble=2, phase=p))
    r.add("run", run, 18, True)
    r.add("attack", [bake(ease([(0, 1), (0.3, 0.68), (0.5, 1.06), (0.6, 0.94), (1, 1)], i / 9), x=ease([(0, 0), (0.3, 16), (0.55, -58), (1, 0)], i / 9), y=26 * np.sin(np.clip((i / 9 - 0.3) / 0.45, 0, 1) * np.pi), tilt=ease([(0, 0), (0.3, 16), (0.5, -22), (1, 0)], i / 9)) for i in range(10)], 20, False, 5)
    r.add("hurt", [bake(s, x=k, tilt=k, wobble=5, phase=k / 20, blink=True) for s, k in ((0.84, 10), (0.9, 16), (1.08, 8), (0.98, 3))], 16, False)
    down = []
    for i in range(8):
        f = bake(ease([(0, 1), (0.25, 1.15), (0.8, 0.36), (1, 0.32)], i / 7), blink=True)
        down.append(f * (1 - 0.6 * max(0, i / 7 - 0.55) / 0.45))
    r.add("down", down, 16, False)
    r.export("slime", foot)


def goblin():
    r = Rig("design/cutouts/monsters/goblin.png", 120)
    foot = (142, 221)
    club_area = [(0, 26), (40, 28), (54, 48), (56, 72), (68, 114), (80, 122), (99, 116), (104, 97), (110, 97), (116, 104), (122, 122), (112, 137), (80, 146), (88, 166), (70, 170), (58, 155), (44, 134), (18, 96), (0, 60)]
    arm_area = [(162, 84), (172, 80), (202, 104), (220, 150), (212, 168), (194, 172), (183, 158), (190, 140), (180, 116), (161, 104)]
    leg_l_area = [(94, 162), (126, 160), (124, 180), (133, 208), (126, 216), (88, 220), (81, 210), (90, 200), (110, 198), (96, 178)]
    leg_r_area = [(152, 166), (180, 166), (187, 190), (201, 216), (196, 224), (163, 224), (162, 214), (174, 203), (158, 186)]
    cloth = [(100, 161), (112, 159), (115, 164), (123, 158), (131, 181), (135, 172), (143, 188), (147, 172), (152, 179), (160, 159), (164, 170), (166, 160), (184, 172), (176, 130), (120, 130)]
    club = r.cut(club_area)
    arm = r.cut(arm_area)
    under = r.empty()
    r.capsule(under, (112, 106), (116, 122), 20, (58, 112, 82), 0)
    r.capsule(under, (160, 94), (166, 108), 18, (52, 100, 76), 3)
    front = r.rest(club_area, arm_area, leg_l_area, leg_r_area)
    skirt = r.clean(r.cut(cloth))
    body = front + under * (1 - front[..., 3:])
    body = skirt + body * (1 - skirt[..., 3:])
    legs = []
    for area, a, b, far in ((leg_r_area, (164, 150), (166, 172), False), (leg_l_area, (120, 150), (110, 172), False)):
        layer = r.empty()
        r.capsule(layer, a, b, 27, (70, 130, 92), 3, 25)
        cut = r.clean(r.cut(area) * (1 - r.mask(cloth)), 200)
        legs.append((cut + layer * (1 - cut[..., 3:]), a))

    def bake(ll=0, lr=0, la=0, lb=0, lean=0, club_turn=0, arm_turn=0, breathe=0, nod=0, x=0, hop=0):
        trunk = r.turn((142, 165), lean, stretch=(1, 1 + breathe))
        bent = r.warp(body, lambda px, py: (nod * np.clip((95 - py) / 90, 0, 1), np.zeros_like(px)))
        lm = [(legs[0][0], r.turn(legs[0][1], lr, (0, -lb))), (legs[1][0], r.turn(legs[1][1], ll, (0, -la)))]
        low = np.where((r.compose(lm)[..., 3] > 0.5).sum(1) > 3)[0].max()
        parts = [*lm, (bent, trunk), (arm, trunk @ r.turn((168, 96), arm_turn)), (club, trunk @ r.turn((112, 112), club_turn))]
        return r.compose(parts, shift(x, foot[1] + r.m - low - hop))

    r.add("idle", [bake(breathe=0.014 * sin(i / 12), club_turn=3 * sin(i / 12), arm_turn=-3 * sin(i / 12), nod=2 * sin(i / 12 + 0.2)) for i in range(12)], 13, True)
    r.add("run", [bake(ll=-30 * cos(p), lr=30 * cos(p), la=13 * max(0, sin(p)), lb=13 * max(0, -sin(p)), lean=7, club_turn=-6 + 10 * cos(p), arm_turn=18 * cos(p), nod=-3 + 2 * cos(2 * p), hop=7 * max(0, sin(2 * p + 0.1))) for p in np.arange(10) / 10], 18, True)
    hit = []
    for i in range(12):
        t = i / 11
        hit.append(bake(club_turn=ease([(0, 0), (0.35, -78), (0.44, -82), (0.56, 44), (0.72, 36), (1, 0)], t), lean=ease([(0, 0), (0.38, -10), (0.56, 16), (0.75, 11), (1, 0)], t),
                        arm_turn=ease([(0, 0), (0.38, 26), (0.56, -24), (1, 0)], t), ll=ease([(0, 0), (0.38, 6), (0.56, -24), (0.8, -18), (1, 0)], t), lr=ease([(0, 0), (0.56, 14), (1, 0)], t), x=ease([(0, 0), (0.38, 8), (0.56, -26), (1, 0)], t)))
    r.add("attack", hit, 24, False, 6)
    r.add("hurt", [bake(lean=-15 * k, club_turn=-14 * k, arm_turn=22 * k, ll=-8 * k, x=14 * k, nod=8 * k) for k in (0.6, 1, 0.8, 0.35)], 16, False)
    base = bake(lean=-6, club_turn=-20, arm_turn=20, ll=-12, lr=8)
    r.add("down", [r.ground(r.compose([(base, None)], r.turn(foot, -a, (-95 * np.sin(np.radians(a)), 0))), foot[1]) for a in (4, 14, 34, 58, 76, 84, 79, 82)], 16, False)
    r.export("goblin", foot)


def wolf():
    r = Rig("design/cutouts/monsters/wolf.png", 110)
    foot = (175, 209)
    near_fore = [(114, 140), (122, 132), (150, 132), (151, 152), (143, 157), (104, 162), (88, 172), (76, 190), (62, 192), (52, 182), (54, 172), (78, 152)]
    far_fore = [(103, 161), (88, 171), (76, 190), (62, 191), (40, 192), (34, 206), (38, 213), (66, 212), (90, 186)]
    near_hind = [(246, 122), (262, 112), (274, 126), (290, 131), (302, 160), (320, 182), (318, 197), (297, 198), (284, 166), (272, 151), (244, 147), (232, 138)]
    far_hind = [(180, 118), (200, 112), (214, 113), (224, 130), (225, 144), (237, 160), (210, 204), (180, 206), (179, 194), (196, 186), (212, 164), (192, 151)]
    tail_area = [(240, 63), (262, 66), (300, 66), (322, 48), (342, 28), (352, 60), (338, 82), (322, 98), (290, 101), (259, 86), (250, 78)]
    tail = r.cut(tail_area)
    front = r.rest(near_fore, far_fore, near_hind, far_hind, tail_area)
    fill = r.empty()
    # 다리와 꼬리를 떼어 낸 자리의 몸통
    r.paint(fill, [(120, 100), (262, 84), (258, 128), (238, 144), (222, 128), (206, 114), (184, 124), (166, 139), (124, 142)], (72, 78, 90), 5)
    r.capsule(fill, (126, 112), (132, 122), 36, (84, 91, 100), 0)
    r.capsule(fill, (236, 90), (240, 116), 44, (78, 85, 95), 0)
    body = front + fill * (1 - front[..., 3:])
    limbs = {}
    for key, area, a, b, w, tone, k in (("nf", near_fore, (131, 122), (128, 142), 32, (84, 91, 100), 0), ("nh", near_hind, (240, 114), (258, 132), 40, (78, 85, 95), 0), ("fh", far_hind, (206, 104), (204, 138), 36, (47, 52, 68), 4)):
        layer = r.empty()
        r.capsule(layer, a, b, w, tone, k, w * 0.8)
        cut = r.clean(r.cut(area), 200)
        limbs[key] = (cut + layer * (1 - cut[..., 3:]), a)
    # 먼 쪽 앞다리는 가려진 부분이 많아 가까운 다리를 어둡게 복사해 쓴다.
    limbs["ff"] = (dark(limbs["nf"][0], 0.66), limbs["nf"][1])

    def bake(nf=0, ff=0, nh=0, fh=0, pitch=0, x=0, hop=None, wag=0, breathe=0, head=0, reach=0):
        trunk = r.turn((180, 120), pitch, stretch=(1 + reach, 1 + breathe))
        bent = r.warp(body, lambda px, py: (np.zeros_like(px), head * np.clip((125 - px) / 110, 0, 1) ** 1.3))
        def leg(key, a):
            layer, pivot = limbs[key]
            return layer, trunk @ r.turn(pivot, a, (-10, 2) if key == "ff" else (0, 0))
        parts = [leg("ff", ff), leg("fh", fh), (tail, trunk @ r.turn((248, 72), wag)), leg("nh", nh), (bent, trunk), leg("nf", nf)]
        frame = r.compose(parts, shift(x, 0))
        return r.ground(frame, foot[1], hop or 0)

    # 서 있을 때는 다리를 몸 아래로 모은다.
    stand = dict(nf=40, ff=24, nh=-30, fh=6)
    r.add("idle", [bake(**stand, breathe=0.018 * sin(i / 12), wag=8 * sin(i / 12), head=3 * sin(i / 12 + 0.15)) for i in range(12)], 13, True)
    run = []
    for i in range(10):
        p = i / 10
        run.append(bake(nf=16 + 34 * -cos(p), ff=14 + 32 * -cos(p + 0.1), nh=-14 + 36 * cos(p + 0.06), fh=-4 + 32 * cos(p + 0.16), pitch=5 * sin(p + 0.05), hop=10 + 10 * cos(2 * p), wag=10 * sin(p + 0.3), head=5 * sin(p + 0.5), reach=0.03 * cos(p)))
    r.add("run", run, 26, True)
    bite = []
    for i in range(10):
        t = i / 9
        k = ease([(0, 0), (0.33, 1), (0.42, 1), (1, 0)], t)
        j = ease([(0, 0), (0.4, 0), (0.56, 1), (0.7, 0.8), (1, 0)], t)
        bite.append(bake(nf=38 - 52 * j, ff=26 - 40 * j, nh=-30 + 34 * j - 8 * k, fh=6 + 30 * j - 10 * k, pitch=-9 * k + 10 * j - 4, x=18 * k - 62 * j, hop=20 * np.sin(np.clip((t - 0.4) / 0.4, 0, 1) * np.pi), wag=18 * j, head=-14 * k + 10 * j, reach=-0.05 * k + 0.07 * j))
    r.add("attack", bite, 22, False, 5)
    r.add("hurt", [bake(**stand, pitch=-8 * k, x=14 * k, head=-12 * k, wag=-14 * k) for k in (0.6, 1, 0.8, 0.35)], 16, False)
    base = bake(nf=20, ff=30, nh=-10, fh=-6, head=10)
    r.add("down", [r.ground(r.compose([(base, None)], r.turn((175, 130), a, stretch=(1, s))), foot[1]) * o for a, s, o in ((-3, 1, 1), (-8, 1, 1), (-13, 0.94, 1), (-8, 0.82, 1), (-3, 0.7, 1), (0, 0.64, 1), (0, 0.66, 1), (0, 0.65, 1))], 14, False)
    r.export("wolf", foot)


def treant():
    r = Rig("design/cutouts/monsters/treant.png", 230, 0.85)
    foot = (220, 572)
    arm_l_area = [(86, 200), (104, 206), (102, 232), (120, 262), (123, 296), (142, 322), (134, 362), (100, 422), (88, 452), (100, 496), (84, 505), (68, 518), (40, 505), (4, 512), (2, 440), (28, 392), (58, 340), (62, 296), (80, 286), (94, 308), (98, 268), (86, 240)]
    arm_r_area = [(246, 226), (262, 222), (336, 226), (358, 262), (376, 220), (396, 222), (396, 280), (442, 274), (442, 312), (406, 350), (406, 498), (386, 520), (352, 535), (336, 531), (318, 528), (300, 520), (302, 498), (296, 487), (278, 490), (282, 440), (300, 412), (304, 322), (258, 264)]
    leg_l_area = [(114, 470), (110, 436), (140, 396), (168, 372), (206, 412), (186, 456), (194, 520), (206, 560), (120, 572), (84, 562), (110, 520)]
    leg_r_area = [(226, 412), (250, 380), (300, 340), (304, 420), (352, 560), (330, 582), (242, 574), (252, 500)]
    crown = [(208, 118), (232, 110), (228, 20), (420, 0), (440, 210), (345, 232), (232, 232), (218, 160)]
    # 원본을 오릴 때 남은 회색 조각
    pale = (r.art[..., :3].min(2) > 0.62) & (np.ptp(r.art[..., :3], axis=2) < 0.12)
    r.art[cv2.dilate(np.uint8(pale), np.ones((5, 5), np.uint8)) > 0] = 0
    arm_l, arm_r = r.cut(arm_l_area), r.cut(arm_r_area)
    front = r.rest(arm_l_area, arm_r_area, leg_l_area, leg_r_area)
    fill = r.empty()
    bark = (86, 80, 56)
    r.capsule(fill, (130, 246), (140, 300), 34, (70, 66, 48), 0, 40)
    r.paint(fill, [(236, 214), (322, 218), (318, 270), (292, 330), (290, 372), (262, 398), (230, 408), (200, 404), (170, 376), (160, 320), (230, 300)], bark, 0)
    r.paint(fill, [(262, 230), (318, 232), (312, 270), (288, 322), (262, 330)], (78, 73, 52), 5)
    body = front + fill * (1 - front[..., 3:])
    hip = r.empty()
    r.capsule(hip, (182, 366), (164, 428), 58, bark, 5, 54)
    cl = r.cut(leg_l_area)
    leg_l = cl + hip * (1 - cl[..., 3:])
    # 오른다리는 손에 가려져 있어 왼다리를 뒤집어 쓴다.
    leg_r = dark(cv2.warpAffine(leg_l, np.float32([[-1, 0, 2 * (224 + r.m)], [0, 1, 0]]), (r.w, r.h)), 0.88)
    yy, xx = np.mgrid[0:r.h, 0:r.w].astype(np.float32)

    def eyes(power):
        a = sum(np.clip(1 - np.hypot(xx - r.m - ex, yy - r.m - ey) / 42, 0, 1) ** 2 for ex, ey in ((115, 174), (163, 168))) * power
        a = np.clip(a, 0, 0.85)
        return (np.dstack([np.full_like(a, v) for v in (1.0, 0.8, 0.3)] + [np.ones_like(a)]) * a[..., None]).astype(np.float32)

    def bake(al=0, ar=0, ll=0, lr=0, la=0, lb=0, lean=0, breathe=0, t=0, sway=4, x=0, glow=0.0):
        trunk = r.turn((222, 410), lean, stretch=(1, 1 + breathe))
        bent = r.warp(body, lambda px, py: (sway * np.clip((190 - py) / 190, 0, 1) * np.clip((px - 205) / 60, 0, 1) * np.sin((px / 300 + t) * 2 * np.pi), sway * 0.6 * np.clip((190 - py) / 190, 0, 1) * np.clip((px - 205) / 60, 0, 1) * np.sin((px / 200 + t + 0.3) * 2 * np.pi)))
        legs = [(leg_r, r.turn((272, 390), lr, (0, -lb))), (leg_l, r.turn((176, 390), ll, (0, -la)))]
        low = np.where((r.compose(legs)[..., 3] > 0.5).sum(1) > 3)[0].max()
        parts = [*legs, (arm_l, trunk @ r.turn((112, 246), al)), (bent, trunk), (arm_r, trunk @ r.turn((290, 250), ar))]
        if glow > 0:
            parts.append((eyes(glow), trunk))
        return r.compose(parts, shift(x, foot[1] + r.m - low))

    r.add("idle", [bake(al=2.5 * sin(i / 12), ar=-2.5 * sin(i / 12), breathe=0.012 * sin(i / 12), t=i / 12, glow=0.2 + 0.15 * sin(i / 12)) for i in range(12)], 10, True)
    r.add("run", [bake(ll=-11 * cos(p), lr=11 * cos(p), la=16 * max(0, sin(p)), lb=16 * max(0, -sin(p)), al=10 * cos(p), ar=-9 * cos(p), lean=3 + 3 * sin(p), t=p, sway=6) for p in np.arange(12) / 12], 12, True)
    slam = []
    for i in range(14):
        t = i / 13
        slam.append(bake(al=ease([(0, 0), (0.4, -128), (0.5, -134), (0.6, -18), (0.8, -12), (1, 0)], t), ar=ease([(0, 0), (0.4, 128), (0.5, 134), (0.6, -30), (0.8, -22), (1, 0)], t),
                         lean=ease([(0, 0), (0.45, -8), (0.6, 13), (0.8, 10), (1, 0)], t), ll=ease([(0, 0), (0.6, -10), (1, 0)], t), t=t * 2, sway=8, glow=ease([(0, 0.2), (0.45, 1.3), (0.7, 0.8), (1, 0.2)], t), x=ease([(0, 0), (0.45, 10), (0.6, -22), (1, 0)], t)))
    r.add("attack", slam, 20, False, 8)
    r.add("hurt", [bake(lean=-7 * k, al=-10 * k, ar=12 * k, x=10 * k, sway=10, t=k) for k in (0.6, 1, 0.8, 0.35)], 14, False)
    base = bake(al=-20, ar=24)
    r.add("down", [r.ground(r.compose([(base, None)], r.turn(foot, -a, (-190 * np.sin(np.radians(a)), 0))), foot[1]) for a in (2, 6, 14, 30, 52, 74, 80, 77, 79)], 12, False)
    r.export("treant", foot)


if __name__ == "__main__":
    for name in sys.argv[1:] or ["slime", "goblin", "wolf", "treant"]:
        globals()[name]()
