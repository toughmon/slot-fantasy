"""용사, 궁수, 마법사 스프라이트 시트 제작.

실행: uv run --with opencv-python-headless --with numpy python tools/sprites/heroes.py [hero archer mage]
"""
import sys

import numpy as np

from rig import INK, Rig, cos, ease, run_leg, sin


def dark(layer, k=0.72):
    out = layer.copy()
    out[..., :3] *= k
    return out


def fall(rig, frame, foot, t, back=1, slide=330, solid=None):
    """뒤로 쓰러지는 동작"""
    angle = ease([(0, 0), (0.25, 10), (0.75, 78), (0.88, 72), (1, 76)], t) * back
    matrix = rig.turn(foot, angle, (slide * np.sin(np.radians(abs(angle))) * back, 0))
    out = rig.compose([(frame, None)], matrix)
    if solid is None:
        return rig.ground(out, foot[1])
    # 천은 바닥에 깔리므로 몸을 기준으로 높이를 맞추고 바닥 아래는 자른다.
    body = rig.compose([(solid, None)], matrix)
    shift = foot[1] + rig.m - np.where((body[..., 3] > 0.5).sum(1) > 3)[0].max()
    out = rig.compose([(out, np.array([[1, 0, 0], [0, 1, shift], [0, 0, 1.0]]))])
    out[int(foot[1] + rig.m + 8):] = 0
    return out


def hero():
    r = Rig("design/cutouts/characters/hero.png", 330, 0.44)
    foot, hip, hip_far = (440, 770), (430, 556), (468, 556)
    knee, shoulder, elbow = (425, 622), (408, 308), (388, 388)

    cape_area = [(-9, 300), (300, 250), (366, 258), (352, 300), (350, 400), (347, 425), (356, 455), (378, 482), (376, 505), (330, 600), (302, 660), (-9, 660)]
    upper_area = [(346, 330), (352, 290), (370, 256), (400, 246), (432, 250), (458, 278), (464, 310), (456, 338), (432, 352), (422, 362), (424, 402), (396, 392), (366, 384), (346, 372)]
    fore_area = [(344, 420), (352, 398), (362, 382), (392, 388), (424, 402), (425, 462), (430, 474), (446, 488), (450, 497), (458, 478), (476, 458), (496, 470), (482, 499), (510, 506),
                 (770, 586), (830, 638), (750, 648), (462, 551), (462, 586), (438, 584), (436, 541), (420, 541), (395, 535), (380, 520), (380, 512), (330, 508), (314, 485), (330, 464), (376, 482), (356, 455)]
    leg_area = [(376, 548), (440, 562), (470, 575), (474, 640), (458, 664), (448, 700), (452, 736), (480, 752), (480, 775), (370, 775), (370, 540)]
    shin_area = [(373, 612), (424, 608), (450, 590), (474, 596), (474, 640), (458, 664), (448, 700), (452, 736), (480, 752), (480, 775), (370, 775)]
    torso_low = [(360, 548), (540, 548), (560, 800), (360, 800)]

    cape = r.cut(cape_area)
    # 칼자루가 가리던 망토
    r.paint(cape, [(306, 452), (352, 440), (372, 486), (366, 516), (306, 520)], (112, 31, 42))
    # 어깨 뒤로 이어지는 망토
    r.paint(cape, [(340, 290), (400, 262), (410, 420), (372, 500), (345, 430)], (112, 31, 42))

    torso = r.empty()
    # 팔에 가려져 있던 옆구리, 허리띠, 골반
    r.paint(torso, [(362, 275), (440, 260), (470, 400), (440, 560), (384, 560), (374, 470), (366, 400)], (34, 41, 72), 6)
    r.paint(torso, [(368, 300), (450, 290), (450, 396), (376, 392)], (128, 137, 154), 5)
    r.paint(torso, [(374, 444), (460, 440), (460, 466), (376, 470)], (92, 60, 44), 5)
    r.paint(torso, [(376, 472), (490, 466), (494, 545), (430, 566), (384, 540)], (158, 167, 183), 5)
    r.paint(torso, [(380, 526), (424, 552), (492, 528), (494, 545), (426, 570), (382, 545)], (240, 178, 70), 4)
    front = r.rest(cape_area, upper_area, fore_area, torso_low)
    torso = front + torso * (1 - front[..., 3:])

    upper = r.cut(upper_area)
    fore = r.empty()
    r.capsule(fore, (386, 398), (388, 430), 52, (34, 41, 72), 4)
    cutf = r.cut(fore_area)
    fore = cutf + fore * (1 - cutf[..., 3:])
    under = r.empty()
    r.capsule(under, (400, 330), (388, 394), 54, (34, 41, 72), 5)
    upper = upper + under * (1 - upper[..., 3:])

    thigh = r.empty()
    r.capsule(thigh, (430, 556), (424, 622), 74, (40, 42, 62), 6, 58)
    r.capsule(thigh, (420, 560), (412, 612), 22, (54, 57, 80), 0)
    shin = r.cut(shin_area)
    far = (dark(thigh), dark(shin))

    closed = r.empty()  # 눈 깜빡임
    r.paint(closed, [(474, 146), (518, 146), (522, 188), (474, 190)], (250, 200, 158))
    r.line(closed, (478, 168), (516, 170), 5)

    def frame(thigh_n, knee_n, thigh_f, knee_f, up=0, fo=0, lean=0, breathe=0, cape_t=0, wave=12, lift=0, hop=0, blink=False, bare=False):
        body = r.turn((440, 560), -lean, stretch=(1, 1 + breathe))
        waved = r.warp(cape, lambda x, y: (np.zeros_like(x), wave * np.clip((350 - x) / 350, 0, 1) ** 1.2 * np.sin((np.clip((350 - x) / 350, 0, 1) * 1.1 - cape_t) * 2 * np.pi)))
        legs = []
        for part, h, a, b in ((far, hip_far, thigh_f, knee_f), ((thigh, shin), hip, thigh_n, knee_n)):
            t = r.turn(hip, a, (h[0] - hip[0], 0))
            legs += [(part[1], t @ r.turn(knee, b)), (part[0], t)]
        arm = body @ r.turn(shoulder, up)
        parts = [(r.empty() if bare else waved, body @ r.turn((372, 280), -lift)), *legs, (torso, body)]
        if blink:
            parts.append((closed, body))
        parts += [(fore, arm @ r.turn(elbow, fo)), (upper, arm)]
        return parts, hop

    def bake(**kw):
        parts, hop = frame(**kw)
        # 칼이 아니라 다리를 기준으로 바닥을 맞춘다.
        legs = r.compose(parts[1:5])
        low = np.where((legs[..., 3] > 0.5).sum(1) > 3)[0].max()
        return r.compose(parts, np.array([[1, 0, 0], [0, 1, foot[1] + r.m - low - hop], [0, 0, 1.0]]))

    idle = [bake(thigh_n=-3, knee_n=-1, thigh_f=4, knee_f=-2, up=2 * sin(i / 12), fo=2 * sin(i / 12 - 0.1), breathe=0.011 * sin(i / 12), cape_t=i / 12, wave=13, blink=i in (8,)) for i in range(12)]
    r.add("idle", idle, 12, True)
    run = []
    for i in range(12):
        p = i / 12
        tn, kn = run_leg(p, 40, 70)
        tf, kf = run_leg(p + 0.5, 40, 70)
        run.append(bake(thigh_n=tn, knee_n=kn, thigh_f=tf, knee_f=kf, up=-14 - 20 * cos(p), fo=26 - 2 * cos(p), lean=11, breathe=0.012 * cos(2 * p), cape_t=p * 2, wave=30, lift=13, hop=13 * max(0, sin(2 * p + 0.1))))
    r.add("run", run, 26, True)
    attack = []
    for i in range(12):
        t = i / 11
        attack.append(bake(
            up=ease([(0, 0), (0.3, 82), (0.4, 86), (0.58, 38), (0.75, 14), (1, 0)], t),
            fo=ease([(0, 0), (0.3, 78), (0.4, 84), (0.55, 6), (0.75, -8), (1, 0)], t),
            lean=ease([(0, 0), (0.35, -9), (0.55, 17), (0.75, 13), (1, 0)], t),
            thigh_n=ease([(0, -3), (0.35, -16), (0.55, -34), (0.8, -30), (1, -3)], t), knee_n=ease([(0, -1), (0.35, -10), (0.55, -6), (1, -1)], t),
            thigh_f=ease([(0, 4), (0.35, 20), (0.55, 44), (0.8, 38), (1, 4)], t), knee_f=ease([(0, -2), (0.35, -40), (0.55, -36), (0.8, -30), (1, -2)], t),
            cape_t=t * 1.5, wave=22, lift=ease([(0, 0), (0.55, 16), (1, 0)], t)))
    r.add("attack", attack, 24, False, 6)
    hurt = [bake(thigh_n=-3 - 8 * k, knee_n=-4, thigh_f=4 + 14 * k, knee_f=-16 * k - 2, up=-20 * k, fo=30 * k, lean=-15 * k, cape_t=i / 6, wave=16, blink=k > 0.3) for i, k in enumerate((0.6, 1, 0.8, 0.35))]
    r.add("hurt", hurt, 14, False)
    lying = dict(thigh_n=8, knee_n=-14, thigh_f=20, knee_f=-26, up=-24, fo=20, blink=True, wave=8)
    base, solid = bake(**lying), bake(**lying, bare=True)
    r.add("down", [fall(r, base, foot, i / 7, solid=solid) for i in range(8)], 14, False)
    r.export("hero", foot)


def archer():
    r = Rig("design/cutouts/characters/archer.png", 300, 0.44)
    foot, hip, knee = (190, 750), (182, 566), (172, 652)
    cloak_area = [(204, 330), (228, 350), (212, 388), (172, 454), (163, 480), (148, 522), (133, 545), (119, 612), (117, 660), (118, 730), (60, 720), (2, 650), (8, 590), (58, 480), (80, 398), (103, 345), (130, 320)]
    boot_area = [(127, 650), (140, 652), (203, 653), (204, 687), (193, 692), (195, 713), (219, 735), (220, 752), (136, 752), (134, 692), (127, 684)]
    legs_area = [(116, 606), (145, 624), (212, 635), (232, 633), (246, 606), (250, 625), (262, 760), (119, 760)]
    bow_side = [(264, 424), (284, 430), (420, 290), (420, 250), (495, 240), (495, 620), (282, 620), (279, 560), (262, 496)]
    limb = [(338, 502), (340, 470), (350, 452), (396, 438), (411, 400), (407, 300), (424, 268), (460, 244), (492, 243), (490, 264), (450, 288), (442, 300), (446, 400), (430, 450), (400, 482), (358, 490), (350, 500)]
    hand_area = [(262, 432), (270, 440), (296, 470), (312, 477), (334, 471), (344, 488), (362, 500), (358, 520), (340, 536), (318, 546), (296, 530), (289, 512), (262, 494)]
    fist_area = [(134, 536), (170, 528), (192, 546), (192, 572), (176, 586), (150, 580), (137, 572)]

    cloak = r.cut(cloak_area)
    body_rest = r.rest(cloak_area, legs_area, bow_side)
    back = r.empty()
    r.paint(back, [(190, 325), (120, 400), (118, 612), (180, 630), (250, 620), (240, 340)], (139, 84, 54), 6)
    r.paint(back, [(122, 470), (200, 468), (200, 490), (120, 494)], (118, 70, 46), 5)
    body = body_rest + back * (1 - body_rest[..., 3:])
    # 활을 당길 때 쓰는, 옆구리 손을 지운 몸통
    aim_body = body.copy()
    r.paint(aim_body, [(121, 492), (172, 488), (196, 500), (200, 594), (121, 600)], (152, 95, 62))

    axis = np.array([0.7246, -0.6892])
    grip = np.array([332.0, 508.0])
    mirror = np.eye(3)
    mirror[:2, :2] -= 2 * np.outer(axis, axis)
    g = grip + r.m
    mirror[:2, 2] = g - mirror[:2, :2] @ g
    half = r.cut(limb)
    bow = r.empty()
    r.capsule(bow, grip - axis * 34, grip + axis * 34, 22, (122, 74, 44), 5)
    bow = r.compose([(bow, None), (half, mirror), (half, None)])
    nock_top = np.array([420.0, 299.0])
    nock_low = r.point(mirror, nock_top)

    sleeve = r.empty()
    r.capsule(sleeve, (222, 412), (276, 470), 46, (139, 84, 54), 5)
    hand = r.cut(hand_area)
    sleeve = hand + sleeve * (1 - hand[..., 3:])
    arm_pivot = (232, 424)

    fist = r.cut(fist_area)
    boot = r.clean(r.cut(boot_area))
    thigh = r.empty()
    r.capsule(thigh, (182, 566), (173, 654), 66, (112, 101, 97), 6, 58)
    far = (dark(thigh), dark(boot))

    closed = r.empty()
    r.paint(closed, [(236, 172), (290, 170), (288, 210), (240, 210)], (254, 210, 178))
    r.line(closed, (244, 190), (284, 192), 6)

    arrow = r.empty()  # 화살촉이 오른쪽, 오늬가 (0, 0)
    r.capsule(arrow, (0, 0), (200, 0), 5, (176, 122, 74), 3)
    r.paint(arrow, [(196, -12), (232, 0), (196, 12)], (190, 200, 215), 5)
    r.paint(arrow, [(-4, -11), (30, -11), (40, 0), (30, 11), (-4, 11), (6, 0)], (59, 167, 217), 4)

    def bake(thigh_n=-2, knee_n=0, thigh_f=3, knee_f=0, lean=0, breathe=0, aim=0.0, pull=None, loaded=False, bow_turn=0, wind=0, wave=7, cloak_t=0, hop=0, blink=False):
        trunk = r.turn((190, 600), -lean, stretch=(1, 1 + breathe))
        def cloth(x, y):
            d = np.clip((y - 390) / 330, 0, 1) ** 1.4
            dx = -wind * d + wave * d * np.sin((d * 0.9 - cloak_t) * 2 * np.pi)
            return dx, -0.35 * np.abs(dx) * d
        waved = r.warp(cloak, cloth)
        bow_m = trunk @ r.turn(arm_pivot, aim * 41 + bow_turn)
        legs = []
        for part, shift, a, b in ((far, 26, thigh_f, knee_f), ((thigh, boot), 0, thigh_n, knee_n)):
            t = r.turn(hip, a, (shift, 0))
            legs += [(part[1], t @ r.turn(knee, b)), (part[0], t)]
        string = r.empty()
        top, low = r.point(bow_m, nock_top), r.point(bow_m, nock_low)
        held = None
        if pull is not None:
            mid = (top + low) / 2
            held = mid + np.array([-pull, 6.0])
            r.line(string, top, held, 4)
            r.line(string, held, low, 4)
        else:
            r.line(string, top, low, 4)
        parts = [(string, None), (bow, bow_m), (sleeve, bow_m), *legs, (aim_body if aim > 0 else body, trunk)]
        if blink:
            parts.append((closed, trunk))
        parts.append((waved, trunk))
        if aim > 0:
            # 시위를 당기는 가까운 팔: 어깨, 팔꿈치, 손을 이어 그린다.
            sh = r.point(trunk, (176, 392))
            rest = r.point(trunk, (150, 520))
            goal = held if held is not None else rest + (r.point(trunk, (215, 430)) - rest) * aim
            reach = np.linalg.norm(goal - sh)
            a = 92.0
            bend = np.sqrt(max(a * a - min(reach / 2, a) ** 2, 0))
            d = (goal - sh) / max(reach, 1)
            el = (sh + goal) / 2 + bend * np.array([-abs(d[1]) - 0.35, abs(d[0]) * 0.9])
            limb_layer = r.empty()
            r.capsule(limb_layer, sh, el, 42, (122, 188, 222), 5, 38)
            r.capsule(limb_layer, el, goal - (goal - el) * 0.16, 36, (139, 84, 54), 5, 32)
            parts.append((limb_layer, None))
            if loaded:
                parts.append((arrow, np.array([[1, 0, goal[0]], [0, 1, goal[1] - 2], [0, 0, 1.0]])))
            f = goal - el
            ang = np.degrees(np.arctan2(-f[1], f[0])) + 90
            move = goal - np.array([163, 556])
            parts.append((fist, r.turn((163, 556), ang, move)))
        low_y = np.where((r.compose(legs)[..., 3] > 0.5).sum(1) > 3)[0].max()
        return r.compose(parts, np.array([[1, 0, 0], [0, 1, foot[1] + r.m - low_y - hop], [0, 0, 1.0]]))

    r.add("idle", [bake(breathe=0.011 * sin(i / 12), bow_turn=1.6 * sin(i / 12), cloak_t=i / 12, wave=8, blink=i == 5) for i in range(12)], 12, True)
    run = []
    for i in range(12):
        p = i / 12
        tn, kn = run_leg(p, 38, 66)
        tf, kf = run_leg(p + 0.5, 38, 66)
        run.append(bake(tn, kn, tf, kf, lean=10, breathe=0.012 * cos(2 * p), bow_turn=6 * cos(p), wind=52, wave=17, cloak_t=p * 2, hop=13 * max(0, sin(2 * p + 0.1))))
    r.add("run", run, 26, True)
    stance = dict(thigh_n=-12, knee_n=-3, thigh_f=16, knee_f=-6)
    shoot = [dict(aim=0.35), dict(aim=0.8), dict(aim=1, pull=0, loaded=True), dict(aim=1, pull=34, loaded=True, lean=-2), dict(aim=1, pull=66, loaded=True, lean=-4), dict(aim=1, pull=80, loaded=True, lean=-5),
             dict(aim=1, lean=3, wind=16), dict(aim=1, lean=2, wind=10), dict(aim=0.7), dict(aim=0.3)]
    r.add("attack", [bake(**stance, **{**dict(cloak_t=i / 10, wave=8), **k}) for i, k in enumerate(shoot)], 24, False, 6)
    r.add("hurt", [bake(-3 - 8 * k, -4, 4 + 14 * k, -16 * k, lean=-15 * k, bow_turn=12 * k, wave=10, cloak_t=i / 6, blink=k > 0.3) for i, k in enumerate((0.6, 1, 0.8, 0.35))], 14, False)
    base = bake(8, -14, 20, -26, bow_turn=-10, blink=True)
    r.add("down", [fall(r, base, foot, i / 7) for i in range(8)], 14, False)
    r.export("archer", foot)


def mage():
    r = Rig("design/cutouts/characters/mage.png", 300, 0.42)
    foot, hip, knee = (285, 850), (268, 690), (266, 770)
    arm_area = [(343, 430), (400, 455), (476, 476), (482, 494), (500, 484), (516, 488), (545, 430), (556, 370), (566, 300), (545, 290), (535, 140), (800, 130), (800, 420), (650, 425), (575, 470), (532, 506), (528, 530), (506, 556), (488, 552),
                (468, 600), (425, 660), (386, 726), (376, 706), (404, 640), (440, 588), (436, 580), (418, 566), (356, 520), (347, 498)]
    boot_area = [(236, 801), (288, 803), (288, 826), (306, 842), (304, 852), (236, 852)]
    feet_area = [(230, 801), (345, 801), (345, 860), (230, 860)]
    arm = r.empty()
    r.capsule(arm, (300, 470), (372, 494), 78, (124, 82, 214), 6, 84)
    r.capsule(arm, (400, 684), (345, 768), 17, (108, 72, 52), 5, 13)
    cut = r.cut(arm_area)
    arm = cut + arm * (1 - cut[..., 3:])
    pivot = (318, 470)
    body = r.rest(arm_area, feet_area)
    boot = r.cut(boot_area)
    r.capsule(boot, (263, 772), (262, 808), 40, (98, 58, 50), 5, 42)
    b2 = r.cut(boot_area)
    boot = b2 + boot * (1 - b2[..., 3:])
    thigh = r.empty()
    r.capsule(thigh, (268, 690), (266, 772), 46, (74, 52, 108), 5, 42)
    far = (dark(thigh), dark(boot))
    closed = r.empty()
    r.paint(closed, [(312, 266), (374, 264), (376, 330), (314, 328)], (253, 212, 186))
    r.line(closed, (328, 302), (368, 304), 6)

    yy, xx = np.mgrid[0:r.h, 0:r.w].astype(np.float32)
    dist = np.hypot(xx - r.m - 655, yy - r.m - 285)

    def glow(power):
        a = np.clip(1 - dist / (90 + 80 * power), 0, 1) ** 1.6 * min(1.0, power)
        layer = np.dstack([np.full_like(a, v) for v in (0.93, 0.74, 1.0)] + [np.ones_like(a)]) * a[..., None]
        return layer.astype(np.float32)

    def bake(thigh_n=0, knee_n=0, thigh_f=0, knee_f=0, lean=0, breathe=0, arm_turn=0, wind=0, wave=5, t=0, hop=0, blink=False, power=0.0):
        trunk = r.turn((285, 790), -lean, stretch=(1, 1 + breathe))
        def cloth(x, y):
            d = np.clip((y - 520) / 280, 0, 1) ** 1.5
            hat = np.clip((150 - y) / 150, 0, 1) * np.clip((200 - x) / 200, 0, 1)
            dx = -wind * d + wave * d * np.sin((d * 0.7 - t) * 2 * np.pi)
            return dx, wave * 1.3 * hat * np.sin((0.3 - t) * 2 * np.pi) - 0.2 * np.abs(dx) * d
        legs = []
        for part, shift, a, b in ((far, 44, thigh_f, knee_f), ((thigh, boot), 0, thigh_n, knee_n)):
            m = r.turn(hip, a, (shift, 0))
            legs += [(part[0], m), (part[1], m @ r.turn(knee, b))]
        staff = trunk @ r.turn(pivot, arm_turn)
        parts = [(arm, staff), *legs, (r.warp(body, cloth), trunk)]
        if blink:
            parts.append((closed, trunk))
        if power > 0:
            parts.append((glow(power), staff))
        low = np.where((r.compose(legs)[..., 3] > 0.5).sum(1) > 3)[0].max()
        return r.compose(parts, np.array([[1, 0, 0], [0, 1, foot[1] + r.m - low - hop], [0, 0, 1.0]]))

    r.add("idle", [bake(breathe=0.01 * sin(i / 12), arm_turn=2.2 * sin(i / 12 + 0.1), t=i / 12, wave=5, blink=i == 3, power=0.16 + 0.1 * sin(i / 12)) for i in range(12)], 12, True)
    run = []
    for i in range(12):
        p = i / 12
        tn, kn = run_leg(p, 30, 58, 2)
        tf, kf = run_leg(p + 0.5, 30, 58, 2)
        run.append(bake(tn, kn, tf, kf, lean=8, breathe=0.012 * cos(2 * p), arm_turn=-8 + 6 * cos(p), wind=26, wave=13, t=p * 2, hop=12 * max(0, sin(2 * p + 0.1))))
    r.add("run", run, 26, True)
    cast = []
    for i in range(12):
        t = i / 11
        cast.append(bake(-8, -2, 12, -4, t=t, wave=8,
                         arm_turn=ease([(0, 0), (0.35, 30), (0.45, 33), (0.58, -20), (0.75, -15), (1, 0)], t), lean=ease([(0, 0), (0.4, -7), (0.58, 11), (0.75, 8), (1, 0)], t),
                         wind=ease([(0, 0), (0.58, 20), (1, 0)], t), power=ease([(0, 0.1), (0.45, 1.0), (0.55, 1.35), (0.8, 0.3), (1, 0.1)], t)))
    r.add("attack", cast, 24, False, 6)
    r.add("hurt", [bake(-3 - 8 * k, -4, 4 + 12 * k, -12 * k, lean=-14 * k, arm_turn=16 * k, wave=8, t=i / 6, blink=k > 0.3) for i, k in enumerate((0.6, 1, 0.8, 0.35))], 14, False)
    base = bake(8, -14, 16, -20, arm_turn=-14, blink=True)
    r.add("down", [fall(r, base, foot, i / 7) for i in range(8)], 14, False)
    r.export("mage", foot)


if __name__ == "__main__":
    for name in sys.argv[1:] or ["hero", "archer", "mage"]:
        globals()[name]()
