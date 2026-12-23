"""궁수: 달리기, 대기, 활쏘기, 피격, 쓰러짐"""
from puppet import *

GROUND = 882.0
TIPS = (616, 581), (533, 802)
STRING = np.array([574.0, 700])


def build():
    r = Art("archer", (355, 565), 180)
    r.art = r.without(r.art, [(350, 560), (452, 560), (452, 604), (418, 668), (390, 694), (371, 706), (364, 728), (350, 745)], [(478, 564), (596, 564), (596, 600), (478, 600)], soft=0)
    bow = [(612, 574), (624, 574), (622, 640), (616, 690), (603, 702), (592, 726), (584, 752), (560, 782), (536, 806), (526, 803), (546, 766), (566, 742), (576, 722), (586, 700), (603, 656), (602, 600)]
    bow_arm = [(534, 682), (552, 684), (580, 692), (592, 696), (603, 706), (594, 721), (574, 723), (566, 715), (552, 714), (536, 706)]
    strings = [[(541, 704), (556, 714), (576, 723), (564, 748), (548, 748), (540, 726)], [(552, 690), (603, 596), (606, 612), (602, 652), (586, 692), (566, 692)], [(540, 745), (538, 728), (572, 716), (574, 722), (560, 742)]]
    arm = [(466, 684), (486, 677), (500, 684), (497, 700), (487, 716), (486, 734), (494, 745), (491, 760), (474, 760), (467, 742), (464, 716), (461, 698)]
    shin = [(440, 806), (462, 802), (482, 814), (480, 830), (462, 840), (446, 856), (434, 874), (406, 874), (411, 862), (430, 836), (436, 818)]
    thigh = [(526, 750), (550, 750), (576, 780), (582, 806), (560, 814), (542, 802), (528, 780)]
    quiver = [(456, 604), (496, 604), (496, 640), (486, 670), (464, 672), (458, 640)]
    sheath = [(411, 790), (420, 778), (470, 749), (504, 727), (513, 740), (492, 762), (440, 792), (420, 801)]
    body = r.without(r.art, bow, bow_arm, *strings, arm, shin, thigh, sheath, [(536, 806), (590, 800), (594, 880), (520, 880)], [(396, 870), (600, 870), (600, 900), (396, 900)])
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
    p.bone("bow", "b_fore", (590, 708), (612, 640))
    skin = (44, 45, 42)
    boot0, boot1 = (801, 893), (838, 912)
    for s, hip in (("n", (520, 765)), ("f", (512, 763))):
        o = np.subtract(hip, (520, 765))
        p.bone("thigh_" + s, "pelvis", hip, np.add((562, 808), o))
        p.bone("shin_" + s, "thigh_" + s, (466, 812), (418, 868))
        p.bone("foot_" + s, "shin_" + s, (418, 868), (443, 880))
    th = r.limb((520, 765), (562, 806), 19, 14, skin)
    sh = r.limb((466, 812), (420, 866), 12, 7, skin, r.grab(*shin))
    ft = r.transplant(BOOT, boot0, boot1, (418, 864), (443, 876), tone=.5, top=.16)
    for s, tone in (("f", .55), ("n", 1.0)):
        o = np.subtract(p.bones["thigh_" + s][1], (520, 765))
        p.layer("foot_" + s, ft, ["foot_" + s], tone=tone)
        p.layer("shin_" + s, sh, ["shin_" + s], tone=tone)
        p.layer("thigh_" + s, cv2.warpAffine(th, np.float32([[1, 0, o[0]], [0, 1, o[1]]]), (r.w, r.h)), ["thigh_" + s], tone=tone)
    p.layer("quiver", r.grab(*quiver), ["quiver"])
    p.layer("body", r.without(body, quiver), ["pelvis", "spine", "chest", "head", "cape1", "cape2", "cape3", "skirt_b", "skirt_f"])
    p.layer("sheath", r.grab(*sheath), ["sheath"])
    p.layer("bow", r.over(r.grab(*bow), r.limb((600, 692), (580, 726), 4.5, 4.5, (58, 42, 30))), ["bow"])
    p.layer("bow_arm", r.limb((524, 688), (556, 699), 9, 8, skin, r.grab(*bow_arm)), ["b_upper", "b_fore"], power=6)
    p.layer("arm", r.limb((499, 678), (475, 702), 10, 9, skin, r.grab(*arm)), ["upper", "fore"], power=6)
    return p


STAND = dict(x=0, y=-6, lean=4, chest=2, head=-3, bu=-4, bf=-4, bow=6, pull=0, reach=0, nx=46, ny=0, na=0, fx=-50, fy=0, fa=-8, arrow=0, shake=0)


def pose(p, v, chain):
    q = {"root": (v["x"], v["y"]), "spine": (v["lean"], v.get("breathe", 1.0)), "chest": v["chest"], "head": v["head"], "b_upper": v["bu"], "b_fore": v["bf"], "bow": v["bow"], "quiver": chain[0] * .25, "sheath": chain[0] * .4}
    for i in range(3):
        q[f"cape{i + 1}"] = chain[i]
    p.leg(q, ("thigh_n", "shin_n", "foot_n"), (520 + v["nx"], 868 - v["ny"]), v["na"])
    p.leg(q, ("thigh_f", "shin_f", "foot_f"), (512 + v["fx"], 867 - v["fy"]), v["fa"])
    q["skirt_f"] = np.clip((max(v["nx"], v["fx"]) - 44) * .24, -14, 16)
    q["skirt_b"] = np.clip((min(v["nx"], v["fx"]) + 44) * .2, -16, 12)
    m = p.solve(q)
    # 시위를 잡는 손: 쉬는 위치와 시위 사이를 오간다.
    nock = at(m["bow"], STRING) * (1 - v["pull"]) + at(m["chest"], (529, 684)) * v["pull"]
    rest = at(m["chest"] @ spin((499, 678), v.get("arm", 0)), (486, 748))
    q2 = {"upper": 0, "fore": 0}
    hand = rest + (nock - rest) * v["reach"]
    p.leg(q2, ("upper", "fore", None), hand, 0, bend=-1)
    out = dict(m)
    out["upper"] = q2["upper"](out, m["chest"])
    out["fore"] = q2["fore"](out, out["upper"])
    held = nock if v["pull"] > 0 else at(m["bow"], STRING + [v["shake"], 0])
    return out, held, v["arrow"]


def draw(p, state):
    m, nock, arrow = state
    r = p.art
    c = lambda q: tuple(np.array(q) - [r.x0, r.y0])
    line = r.empty()
    for e in TIPS:
        r.line(line, c(at(m["bow"], e)), c(nock), 1, (30, 27, 26))
    if arrow:
        aim = at(m["bow"], (604, 700)) - nock
        d = aim / np.linalg.norm(aim)
        tip = nock + d * 104
        r.line(line, c(nock), c(tip), 2, (38, 29, 23))
        r.line(line, c(tip - d * 11), c(tip), 4, (196, 190, 180))
        n = np.array([-d[1], d[0]])
        for s in (-1, 1):
            r.line(line, c(nock + d * 2 + n * 4 * s), c(nock + d * 15), 2, (74, 74, 92))
    back = p.draw(m, hide=("bow", "bow_arm", "arm"))
    front = p.draw(m, only=("bow", "bow_arm", "arm"))
    return r.over(front, r.over(line, back))


def frames(p):
    out = {}
    n = 24
    b = lambda i, ph=0.0: np.sin(2 * np.pi * i / n - ph)
    vs = [{**STAND, "y": -6 - 2 * b(i), "lean": 4 + .8 * b(i), "chest": 2 + 1.1 * b(i, .5), "head": -3 - 1.4 * b(i, .8), "bow": 6 + 2 * b(i, 1.1), "arm": 3 * b(i, .8), "breathe": 1 + .008 * b(i)} for i in range(n)]
    ch = springs([(0, v["y"]) for v in vs], 3, flutter=3.0, cycles=2, loop=True)
    out["idle"] = ([draw(p, pose(p, v, c)) for v, c in zip(vs, ch)], 12, True, -1)
    n = 20
    vs = []
    for i in range(n):
        t = i / n
        c = lambda k, ph=0.0: np.cos(2 * np.pi * (k * t - ph))
        nx, ny, na = stride(t, 59, 54)
        fx, fy, fa = stride(t + .5, 59, 54)
        vs.append(dict(x=0, y=-15 - 7 * c(2, .45), lean=-3 + 1.8 * c(2, .2), chest=3 * c(1, .05), head=3 - 1.8 * c(2, .25), bu=5 * c(1, .55), bf=4 * c(1, .62), bow=4 * c(1, .7), arm=-24 * c(1, .02) - 6, pull=0, reach=0, nx=nx, ny=ny, na=na, fx=fx, fy=fy, fa=fa, arrow=0, shake=0))
    ch = springs([(0, v["y"]) for v in vs], 3, flutter=6, cycles=2, loop=True)
    out["run"] = ([draw(p, pose(p, v, np.add(c, (-4, -5, -3)))) for v, c in zip(vs, ch)], 30, True, -1)
    # 쏘기: 11에서 화살이 떠난다.
    k = {
        "x": [(0, 0), (8, -9, "s"), (10.8, -10, "l"), (12, 7, "o"), (16, 4), (24, 0)], "y": [(0, -6), (8, 1), (10.8, 2, "l"), (12, -3, "o"), (24, -6)],
        "lean": [(0, 4), (8, 8), (10.8, 9, "l"), (11.6, 1, "o"), (16, 2), (24, 4)], "chest": [(0, 2), (8, 5), (10.8, 6, "l"), (11.6, -4, "o"), (24, 2)], "head": [(0, -3), (6, -12), (10.8, -14, "l"), (13, -5, "o"), (24, -3)],
        "bu": [(0, -4), (5, 10, "o"), (10.8, 11, "l"), (11.6, 5, "o"), (15, 8), (24, -4)], "bf": [(0, -4), (5, 8, "o"), (10.8, 9, "l"), (11.8, 15, "o"), (24, -4)], "bow": [(0, 6), (5, -30, "o"), (10.8, -32, "l"), (12, -46, "o"), (15, -36), (24, 6)],
        "reach": [(0, 0), (3.4, 1, "s"), (10.9, 1, "l"), (11.1, 0, "l"), (24, 0)], "pull": [(0, 0), (3.4, 0), (8, 1, "s"), (10.9, 1, "l"), (11, 0, "l")], "arm": [(0, 0), (10.9, -70, "l"), (12.5, -96, "o"), (16, -60), (24, 0)],
        "nx": [(0, 46), (3, 50), (24, 46)], "fx": [(0, -50), (4, -60), (18, -60), (24, -50)], "fa": [(0, -8)], "na": [(0, 0)], "ny": [(0, 0)], "fy": [(0, 0)],
    }
    vs = []
    for f in range(25):
        v = {**STAND, **tween(k, f)}
        v["arrow"] = 3 <= f <= 10
        v["shake"] = {11: 9, 12: -7, 13: 5, 14: -3, 15: 2}.get(f, 0)
        if 9 <= f <= 10:
            v["bow"] += .8 * (-1) ** f
        vs.append(v)
    ch = springs([(v["x"], v["y"]) for v in vs], 3, gain=1.4, flutter=3, cycles=1.5)
    out["attack"] = ([draw(p, pose(p, v, c)) for v, c in zip(vs, ch)], 42, False, 11)
    k = {"x": [(0, 0), (1.5, -18, "o"), (4, -14), (9, 0)], "lean": [(0, 4), (1.5, 17, "o"), (4, 12), (9, 4)], "head": [(0, -3), (1, 15, "o"), (3, -8), (9, -3)], "bu": [(0, -4), (2, -20, "o"), (9, -4)], "y": [(0, -6), (2, 2, "o"), (9, -6)], "arm": [(0, 0), (2, -34, "o"), (9, 0)]}
    vs = [{**STAND, **tween(k, f)} for f in range(1, 10)]
    ch = springs([(v["x"], v["y"]) for v in vs], 3, flutter=2)
    out["hurt"] = ([draw(p, pose(p, v, c)) for v, c in zip(vs, ch)], 30, False, -1)
    k = {"x": [(0, 0), (4, -14, "o"), (12, -4)], "y": [(0, -6), (4, 0), (10, 48, "i"), (11.5, 42, "o"), (13, 46)], "lean": [(0, 4), (4, 15, "o"), (10, -24, "i"), (16, -22)], "chest": [(0, 2), (11, -12)], "head": [(0, -3), (3, 16, "o"), (10, -14), (13, -26, "o"), (16, -25)],
         "bu": [(0, -4), (4, 8), (10, -14, "i"), (16, -12)], "bf": [(0, -4), (10, 6)], "bow": [(0, 6), (10, 26, "i"), (16, 24)], "arm": [(0, 0), (4, -30), (12, 18)], "nx": [(0, 46), (10, 42)], "fx": [(0, -50), (8, -66), (16, -68)], "fa": [(0, -8), (10, -74, "i")], "fy": [(0, 0), (10, 5)]}
    vs = [{**STAND, **tween(k, f)} for f in range(17)]
    ch = springs([(v["x"], v["y"]) for v in vs], 3, gain=.8, flutter=1)
    out["down"] = ([draw(p, pose(p, v, c + np.array([8, 5, 3]) * min(1, i / 11))) for i, (v, c) in enumerate(zip(vs, ch))], 26, False, -1)
    return out


if __name__ == "__main__":
    puppet = build()
    bake(puppet, "archer", 278, (505, GROUND), frames(puppet))
