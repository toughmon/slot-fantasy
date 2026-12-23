"""오우거: 무거운 걸음, 머리 위로 들어 내려찍기. 왼쪽을 본다."""
from puppet import *

GROUND = 894.0


def build():
    r = Art("ogre", (1300, 575), 280)
    arm = [(1474, 700), (1490, 688), (1518, 704), (1522, 726), (1516, 748), (1500, 766), (1496, 790), (1486, 806), (1464, 820), (1444, 820), (1430, 800), (1440, 786), (1450, 770), (1448, 754), (1462, 738), (1462, 722)]
    cleaver = [(1306, 840), (1310, 830), (1400, 804), (1420, 786), (1452, 784), (1462, 800), (1452, 818), (1448, 842), (1400, 874), (1336, 908), (1316, 910)]
    left = [(1486, 806), (1548, 800), (1552, 836), (1546, 868), (1552, 888), (1540, 896), (1484, 896), (1482, 878), (1492, 846), (1484, 824)]
    right = [(1620, 806), (1668, 800), (1690, 826), (1704, 866), (1714, 884), (1702, 896), (1648, 896), (1640, 872), (1626, 836)]
    feet = r.over(r.solid((1494, 842), (1542, 842), (1546, 872), (1553, 888), (1540, 895), (1485, 895), (1484, 880), (1491, 864), tone=.6, top=.17), r.solid((1640, 836), (1692, 834), (1702, 866), (1713, 884), (1702, 893), (1650, 893), (1642, 876), tone=.6, top=.17))
    whole = r.over(r.art, feet)
    body = r.despeck(r.without(r.art, arm, cleaver, [(1480, 822), (1556, 822), (1560, 900), (1476, 900)], [(1618, 836), (1700, 830), (1724, 900), (1636, 900)], [(1300, 780), (1470, 780), (1470, 915), (1300, 915)]), 120)
    hide = (62, 66, 44)
    p = Puppet(r)
    p.bone("pelvis", None, (1585, 780), (1582, 752))
    p.bone("spine", "pelvis", (1582, 752), (1574, 690))
    p.bone("chest", "spine", (1574, 690), (1562, 632))
    p.bone("head", "chest", (1538, 640), (1498, 664))
    p.bone("lu", "chest", (1500, 694), (1488, 742))
    p.bone("lf", "lu", (1488, 742), (1462, 800))
    p.bone("cleaver", "lf", (1456, 802), (1318, 870))
    p.bone("ru", "chest", (1630, 640), (1690, 686))
    p.bone("rf", "ru", (1690, 686), (1712, 776))
    p.bone("rag", "pelvis", (1590, 790), (1592, 862))
    p.bone("chain", "pelvis", (1625, 740), (1690, 815))
    for s, hip, knee, ank in (("l", (1530, 786), (1508, 832), (1516, 880)), ("r", (1642, 786), (1662, 834), (1676, 880))):
        p.bone("thigh_" + s, "pelvis", hip, knee)
        p.bone("shin_" + s, "thigh_" + s, knee, ank)
    lr = r.limb((1642, 788), (1660, 830), 30, 27, hide, r.grab(*right, source=whole))
    ll = r.limb((1530, 788), (1512, 830), 30, 28, hide, r.grab(*left, source=whole))
    p.layer("leg_r", lr, ["thigh_r", "shin_r"], power=5, tone=.85)
    p.layer("leg_l", ll, ["thigh_l", "shin_l"], power=5)
    p.layer("body", body, ["pelvis", "spine", "chest", "head", "ru", "rf", "rag", "chain"])
    p.layer("cleaver", r.grab(*cleaver), ["cleaver"])
    p.layer("arm", r.limb((1502, 694), (1490, 742), 18, 16, hide, r.grab(*arm)), ["lu", "lf"], power=5)
    return p


STAND = dict(x=0, y=0, lean=0, chest=0, head=0, lu=0, lf=0, cl=0, ru=0, rf=0, lx=0, ly=0, rx=0, ry=0)


def pose(p, v, c, breathe=1.0):
    q = {"root": (v["x"], v["y"]), "spine": (v["lean"], breathe), "chest": v["chest"], "head": v["head"], "lu": v["lu"], "lf": v["lf"], "cleaver": v["cl"], "ru": v["ru"], "rf": v["rf"], "rag": c[0] - v["lean"] * .3, "chain": c[1]}
    p.leg(q, ("thigh_l", "shin_l", None), (1516 + v["lx"], 880 - v["ly"]), 0, bend=-1)
    p.leg(q, ("thigh_r", "shin_r", None), (1676 + v["rx"], 880 - v["ry"]), 0, bend=1)
    return p.solve(q)


def frames(p):
    r = p.art
    out = {}
    n = 24
    b = lambda i, ph=0.0: np.sin(2 * np.pi * i / n - ph)
    vs = [{**STAND, "y": 1 + 2.4 * b(i), "lean": .8 * b(i), "chest": 1.4 * b(i, .5), "head": 2 * b(i, .9), "lu": 2 * b(i, .8), "cl": -1.6 * b(i, 1.2), "ru": -1.5 * b(i, .6), "rf": 3 * b(i, 1.1)} for i in range(n)]
    ch = springs([(0, v["y"]) for v in vs], 2, flutter=3, cycles=2, loop=True)
    out["idle"] = ([p.draw(pose(p, v, c, 1 + .012 * b(i))) for i, (v, c) in enumerate(zip(vs, ch))], 11, True, -1)
    n = 24
    vs = []
    for i in range(n):
        t = i / n
        c = lambda k, ph=0.0: np.cos(2 * np.pi * (k * t - ph))
        lx, ly, _ = stride(t, 34, 26, duty=.62, kick=.8)
        rx, ry, _ = stride(t + .5, 34, 26, duty=.62, kick=.8)
        vs.append(dict(x=-4 * c(1, .25), y=3 - 6 * c(2, .40), lean=4 + 3 * c(1, .3), chest=-3 * c(1, .2), head=2 + 3 * c(2, .3), lu=-8 * c(1, .55), lf=-4 * c(1, .62), cl=4 * c(1, .7), ru=5 * c(1, .05), rf=9 * c(1, .12), lx=-lx * .9, ly=ly, rx=-rx * .9, ry=ry))
    ch = springs([(0, v["y"]) for v in vs], 2, flutter=4, cycles=1, loop=True)
    out["run"] = ([p.draw(pose(p, v, c)) for v, c in zip(vs, ch)], 24, True, -1)
    # 내려찍기: 13에서 땅을 때린다.
    k = {
        "x": [(0, 0), (8, 24, "o"), (11, 28, "l"), (13, -46, "i"), (15, -52, "o"), (23, -48), (33, 0)], "y": [(0, 1), (8, -8, "o"), (11, -11, "l"), (13, 20, "i"), (14.5, 13, "o"), (16, 17), (23, 15), (33, 1)],
        "lean": [(0, 0), (8, -12, "o"), (11, -15, "l"), (13, 15, "i"), (15, 19, "o"), (23, 17), (33, 0)], "chest": [(0, 0), (8, -9, "o"), (11, -11, "l"), (13, 9, "i"), (15, 12, "o"), (23, 10), (33, 0)], "head": [(0, 0), (8, 12, "o"), (11, 15, "l"), (13, -12, "i"), (23, -8), (33, 0)],
        "lu": [(0, 0), (8, -122, "o"), (11, -130, "l"), (13, -28, "i"), (15, -18, "o"), (23, -20), (33, 0)], "lf": [(0, 0), (8, -44, "o"), (11, -54, "l"), (13, -14, "i"), (15, -8, "o"), (23, -9), (33, 0)], "cl": [(0, 0), (8, -14, "o"), (11, -34, "l"), (13, -8, "i"), (15, -13, "o"), (23, -13), (33, 0)],
        "ru": [(0, 0), (8, 12, "o"), (11, 14), (13, -14, "i"), (23, -10), (33, 0)], "rf": [(0, 0), (8, 16), (13, -26, "i"), (16, -10), (33, 0)],
        "lx": [(0, 0), (9, 6), (12.6, -46, "s"), (24, -46, "l"), (30, 0), (33, 0)], "ly": [(0, 0), (8, 16, "o"), (11, 24), (12.8, 0, "i"), (24, 0, "l"), (27, 14), (30, 0), (33, 0)],
    }
    vals = lambda f: {**STAND, **tween(k, f)}
    vs = [vals(f) for f in range(34)]
    ch = springs([(v["x"], v["y"]) for v in vs], 2, gain=.8, flutter=2)
    fs = []
    for f, (v, c) in enumerate(zip(vs, ch)):
        img = p.draw(pose(p, v, c))
        if 12 <= f <= 14:
            states = [pose(p, vals(s), c) for s in np.linspace(max(11.2, f - 1.8), f, 60)]
            img = r.over(img, p.trail(states, "cleaver", (1420, 815), (1312, 872)))
        fs.append(img)
    out["attack"] = (fs, 30, False, 13)
    k = {"x": [(0, 0), (1.5, 18, "o"), (4, 14), (10, 0)], "lean": [(0, 0), (1.5, -9, "o"), (10, 0)], "head": [(0, 0), (1.2, -16, "o"), (4, 6), (10, 0)], "lu": [(0, 0), (2, -14, "o"), (10, 0)], "rf": [(0, 0), (2, 16, "o"), (10, 0)]}
    out["hurt"] = ([p.draw(pose(p, {**STAND, **tween(k, f)}, (3, 3))) for f in range(1, 11)], 30, False, -1)
    k = {"x": [(0, 0), (4, 16, "o"), (14, -14)], "y": [(0, 1), (4, -2), (11, 44, "i"), (12.5, 38, "o"), (14, 42)], "lean": [(0, 0), (4, -11, "o"), (12, 20, "i"), (18, 24)], "chest": [(0, 0), (12, 14)], "head": [(0, 0), (3, -18, "o"), (13, 20)], "lu": [(0, 0), (12, 14)], "ru": [(0, 0), (12, -14)], "rf": [(0, 0), (12, -20)], "lx": [(0, 0), (12, -14)], "rx": [(0, 0), (12, 26)]}
    fs = []
    for f in range(21):
        fs.append(dissolve(r, p.draw(pose(p, {**STAND, **tween(k, f)}, (0, 0))), min(.88, max(0, (f - 10) / 11))))
    out["down"] = (fs, 24, False, -1)
    return out


if __name__ == "__main__":
    puppet = build()
    bake(puppet, "ogre", 312, (1580, GROUND), frames(puppet))
