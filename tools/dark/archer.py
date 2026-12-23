"""궁수: 달리기, 대기, 활쏘기, 피격, 쓰러짐"""
from puppet import *

GROUND = 882.0
TIPS = (616, 581), (533, 802)
STRING = np.array([574.0, 700])


def build():
    r = Art("archer", (355, 565), 180)
    r.art = r.without(r.art, [(350, 560), (452, 560), (452, 604), (418, 668), (390, 694), (371, 706), (364, 728), (350, 745)], [(478, 564), (596, 564), (596, 600), (478, 600)], soft=0)
    bow = [(612, 574), (624, 574), (622, 640), (614, 678), (603, 702), (588, 722), (586, 732), (583, 742), (574, 754), (563, 764), (556, 768), (548, 776), (541, 786), (535, 797), (532, 805), (529, 804), (533, 793), (538, 781), (543, 771), (550, 763), (556, 756), (566, 747), (572, 739), (573, 729), (577, 722), (586, 698), (603, 656), (602, 600)]
    bow_arm = [(534, 682), (548, 684), (552, 692), (561, 695), (571, 701), (580, 704), (590, 700), (600, 703), (597, 712), (592, 721), (578, 723), (566, 715), (555, 713), (551, 716), (540, 706)]
    # 몸통과 활 팔 사이에 남은 배경 조각
    leftover = [(536, 703), (544, 704), (552, 717), (549, 726), (544, 740), (537, 738), (535, 728), (531, 716)]
    strings = [[(541, 704), (556, 714), (576, 723), (564, 748), (548, 748), (540, 726)], [(552, 690), (603, 596), (606, 612), (602, 652), (586, 692), (566, 692)], [(540, 745), (538, 728), (572, 716), (574, 722), (560, 742)]]
    arm = [(466, 684), (486, 677), (500, 684), (497, 700), (487, 716), (486, 734), (494, 745), (491, 760), (474, 760), (467, 742), (464, 716), (461, 698)]
    shin = [(440, 806), (462, 802), (482, 814), (480, 830), (462, 840), (446, 856), (434, 874), (406, 874), (411, 862), (430, 836), (436, 818)]
    thigh = [(526, 750), (550, 750), (576, 780), (582, 806), (560, 814), (542, 802), (528, 780)]
    quiver = [(456, 604), (496, 604), (496, 640), (486, 670), (464, 672), (458, 640)]
    sheath = [(411, 790), (420, 778), (470, 749), (504, 727), (513, 740), (492, 762), (440, 792), (420, 801)]
    body = r.without(r.art, bow, [(534, 682), (552, 684), (592, 694), (606, 704), (596, 724), (572, 724), (552, 717), (540, 706)], leftover, *strings, arm, shin, thigh, sheath, [(536, 806), (590, 800), (594, 880), (520, 880)], [(396, 870), (600, 870), (600, 900), (396, 900)])
    body = r.fill(r.despeck(body), *arm)
    body = r.fill(body, *sheath)
    body = r.fill(body, (522, 748), (546, 750), (556, 776), (548, 806), (526, 796), tone=.8)
    body = r.fill(body, (528, 684), (544, 684), (544, 706), (530, 706))
    p = Puppet(r)
    p.bone("pelvis", None, (515, 764), (515, 744))
    p.bone("spine", "pelvis", (514, 747), (520, 692))
    p.bone("chest", "spine", (520, 692), (522, 668))
    p.bone("head", "chest", (524, 660), (528, 622))
    p.bone("cape1", "chest", (500, 668), (462, 706))
    p.bone("cape2", "cape1", (462, 706), (428, 748))
    p.bone("cape3", "cape2", (428, 748), (390, 794))
    p.bone("skirt_b", "pelvis", (496, 772), (472, 832))
    p.bone("skirt_f", "pelvis", (528, 768), (536, 822))
    p.bone("sheath", "pelvis", (506, 736), (416, 792))
    p.bone("quiver", "chest", (478, 672), (474, 608))
    p.bone("upper", "chest", (499, 678), (474, 703))
    p.bone("fore", "upper", (474, 703), (486, 752))
    p.bone("b_upper", "chest", (528, 688), (556, 698))
    p.bone("b_fore", "b_upper", (556, 698), (590, 708))
    p.bone("bow", "b_fore", (597, 703), (603, 680))
    p.bone("limb_u", "bow", (606, 672), (616, 581))
    p.bone("limb_l", "bow", (588, 730), (533, 802))
    skin = (44, 45, 42)
    boot0, boot1 = (801, 893), (838, 912)
    for s, hip in (("n", (520, 765)), ("f", (512, 763))):
        o = np.subtract(hip, (520, 765))
        p.bone("thigh_" + s, "pelvis", hip, np.add((562, 808), o))
        p.bone("shin_" + s, "thigh_" + s, (466, 812), (418, 868))
        p.bone("foot_" + s, "shin_" + s, (418, 868), (443, 880))
    th = r.limb((520, 765), (562, 806), 19, 14, skin)
    sh = r.limb((466, 812), (420, 866), 12, 7, skin, r.grab(*shin))
    ft = r.transplant(BOOT, boot0, boot1, (418, 864), (443, 876), tone=.5, top=.16, width=.667)
    for s, tone in (("f", .55), ("n", 1.0)):
        o = np.subtract(p.bones["thigh_" + s][1], (520, 765))
        p.layer("foot_" + s, ft, ["foot_" + s], tone=tone)
        p.layer("shin_" + s, sh, ["shin_" + s], tone=tone)
        p.layer("thigh_" + s, cv2.warpAffine(th, np.float32([[1, 0, o[0]], [0, 1, o[1]]]), (r.w, r.h)), ["thigh_" + s], tone=tone)
    p.layer("quiver", r.grab(*quiver), ["quiver"])
    p.layer("body", r.without(body, quiver), ["pelvis", "spine", "chest", "head", "cape1", "cape2", "cape3", "skirt_b", "skirt_f"], limit={"skirt_b": lambda x, y: x > 452, "cape3": lambda x, y: x < 442})
    p.layer("sheath", r.grab(*sheath), ["sheath"])
    p.layer("bow", r.over(r.grab(*bow), r.limb((600, 692), (580, 726), 4.5, 4.5, (58, 42, 30))), ["bow", "limb_u", "limb_l"], power=6)
    p.layer("bow_arm", r.limb((524, 688), (556, 699), 9, 8, skin, r.grab(*bow_arm)), ["b_upper", "b_fore"], power=6)
    p.layer("arm", r.limb((499, 678), (475, 702), 10, 9, skin, r.grab(*arm)), ["upper", "fore"], power=6, tone=1.35)
    return p


STAND = dict(x=0, y=-6, tilt=-2, lean=1, chest=1, head=0, bu=-4, bf=-4, bow=6, ext=1.0, flex=0.0, pull=0, reach=0, hold=1, arm=0, nx=46, ny=0, na=0, fx=-50, fy=0, fa=-8, arrow=0, shake=0)
REST = (606, 690)  # 활에서 화살을 얹는 곳
SHOULDER, ELBOW, HAND = np.array([499.0, 678]), np.array([474.0, 703]), np.array([486.0, 752])
# 시위를 끝까지 당긴 손의 자리(귀 뒤)와 놓은 뒤 손이 튕겨 나가는 자리. 가슴을 따라 움직인다.
ANCHOR, FOLLOW, FOLLOW_ELBOW = (491, 656), (470, 648), (443, 676)


def draw_arm(m, hand, along, v):
    """시위를 당기는 팔. 아래팔을 화살과 나란히 두고 팔꿈치를 곧장 뒤로 뺀다."""
    base = m["chest"]
    hang = base @ spin(SHOULDER, v["arm"])
    # 놓은 뒤에는 팔꿈치가 뒤에 남고 손만 귀 옆으로 튕긴다.
    elbow = (hand - along * np.linalg.norm(HAND - ELBOW)) * v["hold"] + at(base, FOLLOW_ELBOW) * (1 - v["hold"])
    k = v["reach"]
    e, h, s = at(hang, ELBOW) * (1 - k) + elbow * k, at(hang, HAND) * (1 - k) + hand * k, at(base, SHOULDER)
    # 팔꿈치가 어깨 앞을 지날 때는 위팔이 화면 쪽을 향해 짧아 보인다.
    d = e - s
    if np.linalg.norm(d) < 14:
        d = np.array([d[0], d[1] - 14])
        d *= 14 / np.linalg.norm(d)
    return stretch(SHOULDER, ELBOW, s, s + d), stretch(ELBOW, HAND, e, h)


def pose(p, v, chain):
    q = {"root": (v["x"], v["y"]), "pelvis": v["tilt"], "spine": (v["lean"], v.get("breathe", 1.0)), "chest": v["chest"], "head": v["head"], "quiver": chain[0] * .25, "sheath": chain[0] * .4}
    # 활 팔은 곧게 뻗고, 시위를 당긴 만큼 활의 위아래가 뒤로 휜다.
    q["b_upper"], q["b_fore"], q["bow"] = (v["bu"], v["ext"]), v["bf"], (v["bow"], 1 / v["ext"])
    q["limb_u"], q["limb_l"] = v["flex"], -v["flex"]
    for i in range(3):
        q[f"cape{i + 1}"] = chain[i]
    p.leg(q, ("thigh_n", "shin_n", "foot_n"), (520 + v["nx"], 868 - v["ny"]), v["na"])
    p.leg(q, ("thigh_f", "shin_f", "foot_f"), (512 + v["fx"], 867 - v["fy"]), v["fa"])
    q["skirt_f"] = np.clip((max(v["nx"], v["fx"]) - 44) * .24, -14, 16)
    q["skirt_b"] = np.clip((min(v["nx"], v["fx"]) + 44) * .2, -16, 12)
    m = p.solve(q)
    tips = at(m["limb_u"], TIPS[0]), at(m["limb_l"], TIPS[1])
    # 화살이 활과 직각이 되는 자리에 오늬를 건다.
    way = (tips[1] - tips[0]) / np.linalg.norm(tips[1] - tips[0])
    rest = tips[0] + way * ((at(m["bow"], REST) - tips[0]) @ way) + [v["shake"], 0]
    nock = rest * (1 - v["pull"]) + at(m["chest"], ANCHOR) * v["pull"]
    hand = nock * v["hold"] + at(m["chest"], FOLLOW) * (1 - v["hold"])
    m["upper"], m["fore"] = draw_arm(m, hand, arrow_line(m, nock)[0], v)
    return m, nock, v["arrow"], tips


def arrow_line(m, nock):
    aim = at(m["bow"], REST) - nock
    d = aim / np.linalg.norm(aim)
    return d, nock + d * 136


def draw(p, state):
    m, nock, arrow, tips = state
    r = p.art
    c = lambda q: tuple(np.array(q) - [r.x0, r.y0])
    line = r.empty()
    for e in tips:
        r.line(line, c(e), c(nock), 1, (52, 47, 44))
    if arrow:
        d, tip = arrow_line(m, nock)
        n = np.array([-d[1], d[0]])
        r.line(line, c(nock), c(tip), 3, (16, 13, 12))
        r.line(line, c(nock), c(tip), 1, (92, 70, 52))
        r.line(line, c(tip - d * 13), c(tip), 4, (196, 190, 180))
        for s in (-1, 1):
            r.line(line, c(nock + d * 3 + n * 5 * s), c(nock + d * 19), 2, (92, 92, 116))
    back = p.draw(m, hide=("bow", "bow_arm", "arm"))
    return r.despeck(r.over(p.draw(m, only=("arm",)), r.over(line, r.over(p.draw(m, only=("bow", "bow_arm")), back))), 60)


def shots(releases, total, up=0.0):
    """up: 하늘을 겨누는 정도(0~1). releases: 시위를 놓는 프레임들. 첫 발은 길게 당기고, 이어지는 발은 짧게 잇는다."""
    first, last = releases[0], releases[-1]
    pull = [(0, 0), (5, 0), (first - 4.5, 1, "s"), (first - .1, 1.05, "l"), (first, 0, "l")]
    hold = [(0, 1), (first - .1, 1, "l"), (first, .25, "l"), (first + 1.5, 0, "o")]
    tense = [(0, 0), (5, .15), (first - 4.5, 1, "s"), (first - .1, 1.08, "l"), (first + 1.5, -.55, "o")]
    kick = [(0, 0), (first - .1, 0, "l"), (first + 1, 1, "o"), (first + 6, 0)]
    for k in releases[1:]:
        pull += [(k - 4.5, 0, "l"), (k - 1.2, .92, "s"), (k - .1, .95, "l"), (k, 0, "l")]
        hold += [(k - 4.5, 1, "s"), (k - .1, 1, "l"), (k, .25, "l"), (k + 1.5, 0, "o")]
        tense += [(k - 1, .85, "s"), (k + 1.5, -.45, "o")]
        kick = kick[:-1] + [(k - 1.5, 0), (k - .1, 0, "l"), (k + 1, .9, "o"), (k + 6, 0)]
    tense += [(last + 5, -.2), (total - 1, 0)]
    aim = [(0, 0), (5.5, 1, "o"), (last + 6, 1, "l"), (total - 1, 0)]
    reach = [(0, 0), (5, 1, "s"), (last + 5, 1, "l"), (total - 2, 0), (total - 1, 0)]
    step = [(0, 0), (5, 1, "s"), (last + 6, 1, "l"), (total - 2, 0), (total - 1, 0)]
    out = []
    for f in range(total):
        g = lambda key: float(curve(key, f))
        T, A, K, S, P = g(tense), g(aim), g(kick), g(step), g(pull)
        near = min((f - k for k in releases if f >= k), default=99)
        v = {**STAND, "x": -13 * T, "y": -6 + 7 * max(T, 0) + 3 * S, "tilt": -2 - 1.5 * S, "lean": 1 + 5 * T, "chest": 1 + 4 * T, "head": -6 * T - 2 * A,
             "bu": -4 + 28 * A + 2 * K, "bf": -4 + 3 * A, "bow": 6 - 1 * A - 15 * K, "ext": 1 + .20 * A, "pull": P, "hold": g(hold), "reach": g(reach),
             "flex": 16 * P + {0: -5, 1: 4, 2: -3, 3: 1.5}.get(near, 0), "shake": {0: 12, 1: -9, 2: 6, 3: -4, 4: 2}.get(near, 0),
             "nx": 46 + 16 * S, "fx": -50 - 16 * S, "ny": 9 * np.sin(np.pi * np.clip(f / 5, 0, 1)), "arrow": 3 <= f < first or any(k - 4 <= f < k for k in releases[1:])}
        # 윗몸을 젖혀 하늘을 겨눈다.
        for key, turn in (("lean", 10), ("chest", 11), ("bu", 20), ("head", 9)):
            v[key] += turn * up * A
        if P > .97:
            v["bu"] += .5 * (-1) ** f  # 끝까지 당겨 버티는 떨림
        out.append(v)
    return out


FIRE = 18
VOLLEY = (FIRE, FIRE + 7, FIRE + 14)


def frames(p):
    out = {}
    n = 24
    b = lambda i, ph=0.0: np.sin(2 * np.pi * i / n - ph)
    vs = [{**STAND, "y": -6 - 2 * b(i), "lean": 1 + .8 * b(i), "chest": 1 + 1.1 * b(i, .5), "head": -1.4 * b(i, .8), "bow": 6 + 2 * b(i, 1.1), "arm": 3 * b(i, .8), "breathe": 1 + .008 * b(i)} for i in range(n)]
    ch = springs([(0, v["y"]) for v in vs], 3, flutter=3.0, cycles=2, loop=True)
    out["idle"] = ([draw(p, pose(p, v, c)) for v, c in zip(vs, ch)], 12, True, -1)
    n = 20
    vs = []
    back = -22  # 발은 몸 뒤쪽에서 밀어낸다.
    for i in range(n):
        t = i / n
        c = lambda k, ph=0.0: np.cos(2 * np.pi * (k * t - ph))
        nx, ny, na = stride(t, 59, 54)
        fx, fy, fa = stride(t + .5, 59, 54)
        vs.append({**STAND, "y": -7 - 7 * c(2, .45), "tilt": -10 + 1.5 * c(2, .15), "lean": -7 + 1.8 * c(2, .2), "chest": -2 + 3 * c(1, .05), "head": 11 - 1.8 * c(2, .25), "bu": 6 + 5 * c(1, .55), "bf": 4 * c(1, .62), "bow": 10 + 4 * c(1, .7), "arm": 14 - 26 * c(1, .02), "nx": nx + back, "ny": ny, "na": na, "fx": fx + back, "fy": fy, "fa": fa})
    ch = springs([(0, v["y"]) for v in vs], 3, flutter=6, cycles=2, loop=True)
    out["run"] = ([draw(p, pose(p, v, np.add(c, (-2, -4, -3)))) for v, c in zip(vs, ch)], 30, True, -1)
    # 쏘기와 연달아 쏘기
    for key, releases, total, up in (("attack", (FIRE,), 32, 0), ("skill", VOLLEY, 46, 1)):
        vs = shots(releases, total, up)
        ch = springs([(v["x"], v["y"]) for v in vs], 3, gain=1.3, flutter=3, cycles=total / 20)
        out[key] = ([draw(p, pose(p, v, c)) for v, c in zip(vs, ch)], 30, False, FIRE)
        for img in out[key][0]:
            img[int(GROUND + 8 - p.art.y0 + p.art.m):] = 0  # 몸을 젖히면 망토 끝이 땅 밑으로 내려간다.
    k = {"x": [(0, 0), (1.5, -18, "o"), (4, -14), (9, 0)], "lean": [(0, 1), (1.5, 15, "o"), (4, 10), (9, 1)], "head": [(0, 0), (1, 16, "o"), (3, -6), (9, 0)], "bu": [(0, -4), (2, -20, "o"), (9, -4)], "y": [(0, -6), (2, 2, "o"), (9, -6)], "arm": [(0, 0), (2, -34, "o"), (9, 0)]}
    vs = [{**STAND, **tween(k, f)} for f in range(1, 10)]
    ch = springs([(v["x"], v["y"]) for v in vs], 3, flutter=2)
    out["hurt"] = ([draw(p, pose(p, v, c)) for v, c in zip(vs, ch)], 30, False, -1)
    k = {"x": [(0, 0), (4, -14, "o"), (12, -4)], "y": [(0, -6), (4, 0), (10, 48, "i"), (11.5, 42, "o"), (13, 46)], "tilt": [(0, -2), (10, 0)], "lean": [(0, 1), (4, 15, "o"), (10, -24, "i"), (16, -22)], "chest": [(0, 1), (11, -12)], "head": [(0, 0), (3, 16, "o"), (10, -14), (13, -26, "o"), (16, -25)],
         "bu": [(0, -4), (4, 8), (10, -14, "i"), (16, -12)], "bf": [(0, -4), (10, 6)], "bow": [(0, 6), (10, 26, "i"), (16, 24)], "arm": [(0, 0), (4, -30), (12, 18)], "nx": [(0, 46), (10, 42)], "fx": [(0, -50), (8, -66), (16, -68)], "fa": [(0, -8), (10, -74, "i")], "fy": [(0, 0), (10, 5)]}
    vs = [{**STAND, **tween(k, f)} for f in range(17)]
    ch = springs([(v["x"], v["y"]) for v in vs], 3, gain=.8, flutter=1)
    out["down"] = ([draw(p, pose(p, v, c + np.array([8, 5, 3]) * min(1, i / 11))) for i, (v, c) in enumerate(zip(vs, ch))], 26, False, -1)
    return out


def sky():
    m, nock, *_ = pose(puppet, shots(VOLLEY, 46, 1)[FIRE - 1], (0, 0, 0))
    print("하늘로 쏘는 각도", np.degrees(np.arctan2(-arrow_line(m, nock)[0][1], arrow_line(m, nock)[0][0])))
    return arrow_line(m, nock)[1]


if __name__ == "__main__":
    puppet = build()
    m, nock, *_ = pose(puppet, shots((FIRE,), 32)[FIRE - 1], (0, 0, 0))
    bake(puppet, "archer", 278, (505, GROUND), frames(puppet), muzzle=arrow_line(m, nock)[1], skill_point=sky())
