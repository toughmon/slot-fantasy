"""마법사: 걷기, 대기, 주문, 피격, 쓰러짐"""
from puppet import *

GROUND = 897.0


def build():
    r = Art("mage", (100, 430), 190)
    r.art = r.without(r.art, [(470, 560), (530, 560), (530, 930), (412, 930), (412, 760), (380, 700), (420, 640)], soft=0)
    staff = [(400, 486), (460, 486), (464, 546), (434, 572), (430, 600), (408, 632), (404, 644), (396, 657), (391, 658), (384, 673), (377, 692), (370, 707), (364, 721), (358, 738), (355, 751), (350, 749), (348, 741), (354, 724), (361, 708), (368, 692), (375, 672), (380, 661), (374, 662), (362, 664), (358, 640), (370, 638), (376, 630), (388, 630), (396, 596), (394, 540)]
    body = r.despeck(r.without(r.art, staff, [(400, 660), (390, 676), (382, 696), (370, 724), (361, 742), (358, 755), (349, 751), (345, 738), (349, 724), (357, 708), (364, 690), (371, 670), (377, 660)], [(344, 878), (420, 878), (420, 910), (344, 910)]))
    shoe = r.over(r.solid((350, 866), (376, 864), (388, 878), (408, 887), (396, 897), (356, 897), (350, 884), tone=.75, top=.16), r.limb((362, 850), (366, 884), 9, 8, (24, 24, 34)))
    sw = cv2.cvtColor(cv2.imread(str(ROOT / "assets/images/effects/swirl.png"), cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA).astype(np.float32) / 255
    swirl = r.empty()
    ty, tx = 446 - r.y0 + r.m, 366 - r.x0 + r.m
    swirl[ty:ty + sw.shape[0], tx:tx + sw.shape[1]] = np.dstack([sw[..., :3] * sw[..., 3:], sw[..., 3]])
    gy, gx = np.mgrid[0:r.h, 0:r.w].astype(np.float32)
    a = smooth(78, 0, np.hypot(gx - r.m - 435 + r.x0, gy - r.m - 520 + r.y0)) ** 1.5
    halo = np.dstack([c * a for c in (.56, .32, .98)] + [a]).astype(np.float32)
    p = Puppet(r)
    p.bone("pelvis", None, (310, 748), (312, 722))
    p.bone("spine", "pelvis", (312, 724), (318, 652))
    p.bone("chest", "spine", (318, 652), (322, 612))
    p.bone("head", "chest", (322, 602), (326, 572))
    p.bone("hat1", "head", (324, 560), (304, 520))
    p.bone("hat2", "hat1", (304, 520), (258, 532))
    p.bone("scarf1", "chest", (264, 608), (208, 612))
    p.bone("scarf2", "scarf1", (208, 612), (150, 640))
    p.bone("cape1", "chest", (276, 650), (222, 700))
    p.bone("cape2", "cape1", (222, 700), (172, 762))
    p.bone("cape3", "cape2", (172, 762), (132, 832))
    p.bone("robe_b1", "pelvis", (284, 772), (252, 830))
    p.bone("robe_b2", "robe_b1", (252, 830), (228, 884))
    p.bone("robe_f1", "pelvis", (324, 754), (360, 802))
    p.bone("robe_f2", "robe_f1", (360, 802), (378, 866))
    p.bone("arm", "chest", (296, 628), (354, 650))
    p.bone("cuff", "arm", (342, 658), (318, 738))
    p.bone("staff", "arm", (390, 646), (432, 540))
    p.bone("swirl", "staff", (435, 520), (470, 520))
    for s in "nf":
        p.bone("shoe_" + s, None, (366, 880), (398, 894))
    p.layer("shoe_f", shoe, ["shoe_f"], tone=.6)
    p.layer("shoe_n", shoe, ["shoe_n"])
    p.layer("body", body, ["pelvis", "spine", "chest", "head", "hat1", "hat2", "scarf1", "scarf2", "cape1", "cape2", "cape3", "robe_b1", "robe_b2", "robe_f1", "robe_f2", "arm", "cuff"])
    p.layer("halo", halo, ["staff"])
    p.layer("swirl", swirl, ["swirl"])
    p.layer("staff", r.grab(*staff), ["staff"])
    return p


STAND = dict(x=0, y=0, lean=0, chest=0, head=0, arm=0, staff=0, nx=30, ny=0, na=0, fx=-30, fy=0, fa=-4, power=.36, spin=0.0)


def pose(p, v, c, breathe=1.0):
    q = {"root": (v["x"], v["y"]), "pelvis": v.get("tilt", 0.0), "spine": (v["lean"], breathe), "chest": v["chest"], "head": v["head"], "arm": v["arm"], "staff": v["staff"] - v["arm"] * .4, "swirl": -360 * v["spin"],
         "cape1": c[0], "cape2": c[1], "cape3": c[2], "scarf1": c[0] * 1.3, "scarf2": c[1] * 1.6, "hat1": c[0] * .35, "hat2": c[1] * 1.1, "cuff": c[1] * .8 - v["arm"] * .8}
    # 옷자락은 앞선 다리에 밀리고 뒤처진 다리에 끌린다.
    lead, last = max(v["nx"], v["fx"]), min(v["nx"], v["fx"])
    q["robe_f1"], q["robe_f2"] = np.clip((lead - 30) * .26, -14, 14), np.clip((lead - 30) * .20, -14, 12) + c[0] * .4
    q["robe_b1"], q["robe_b2"] = np.clip((last + 30) * .20, -12, 10), np.clip((last + 30) * .16, -10, 8) + c[1] * .6
    for s in "nf":
        q["shoe_" + s] = (lambda s: lambda out, base: shift(312 + v[s + "x"] - 366 + v["x"] * .2, -v[s + "y"]) @ spin((366, 880), v[s + "a"]))(s)
    p.gain = {"halo": v["power"], "swirl": min(1.0, .45 + v["power"]) * (1 - v.get("spent", 0.0))}
    return p.solve(q)


CAST = 15


def cast_values(f):
    k = {
        "x": [(0, 0), (7, -16, "o"), (13, -21, "l"), (15, 36, "i"), (17, 44, "o"), (23, 40), (34, 0)], "y": [(0, 0), (7, -12, "o"), (13, -16, "l"), (15, 10, "i"), (18, 7), (34, 0)],
        "lean": [(0, 0), (7, 11, "o"), (13, 14, "l"), (15, -11, "i"), (17, -14, "o"), (23, -12), (34, 0)], "chest": [(0, 0), (7, 7, "o"), (13, 9, "l"), (15, -6, "i"), (23, -5), (34, 0)], "head": [(0, 0), (7, -11, "o"), (13, -14, "l"), (15, 10, "i"), (23, 8), (34, 0)],
        "arm": [(0, 0), (7, 40, "o"), (13, 45, "l"), (15, 38, "i"), (17, 34, "o"), (23, 33), (34, 0)], "staff": [(0, 0), (7, 12, "o"), (13, 21, "l"), (15, -22, "i"), (17, -28, "o"), (23, -25), (34, 0)],
        "nx": [(0, 30), (7, 20), (13, 18), (15, 86, "s"), (25, 86, "l"), (31, 30), (34, 30)], "ny": [(0, 0), (7, 6), (13, 14), (15, 0, "i"), (25, 0, "l"), (28, 10), (31, 0)], "na": [(0, 0), (13, 12), (15, 0, "i")], "fx": [(0, -30), (8, -42), (26, -42), (34, -30)], "fa": [(0, -4), (15, -26, "i"), (23, -20), (34, -4)],
        "power": [(0, .36), (13, 1.0, "i"), (15, 1.0), (17, .25, "o"), (24, .15), (34, .36)], "spent": [(0, 0), (14.9, 0, "l"), (15.5, 1, "l"), (22, .9), (34, 0)], "spin": [(0, 0), (15, 2.2, "i"), (34, 4, "o")],
    }
    return {**STAND, **tween(k, f)}


#: 하늘에서 불을 불러내는 동작: 치켜드는 프레임, 버티는 한 바퀴, 바퀴 수
RAISE, HOLD, TURNS = 14, 16, 3


def summon_values(f):
    """지팡이를 머리 위로 치켜든 채 버티다가 내린다. 버티는 동안은 HOLD 프레임마다 되풀이된다."""
    v = cast_values(float(curve([(0, 0), (RAISE - 2, 13, "o"), (RAISE, 13)], f)))
    b = lambda ph=0.0: np.sin(2 * np.pi * (f - RAISE) / HOLD - ph) * smooth(RAISE - 4, RAISE, f)
    v.update(arm=v["arm"] + 7 * smooth(4, RAISE, f) + 2.0 * b(.4), staff=v["staff"] - 6 * smooth(4, RAISE, f) + 1.6 * b(1.0), lean=v["lean"] + .8 * b(), y=v["y"] - 2.5 * b(), power=float(curve([(0, .36), (RAISE, 1.0, "i")], f)) + .0, spin=float(curve([(0, 0), (RAISE, 2, "i")], f)) + max(0, f - RAISE) / HOLD * 2)
    return v


def frames(p):
    out = {}
    n = 24
    b = lambda i, ph=0.0: np.sin(2 * np.pi * i / n - ph)
    vs = [{**STAND, "y": -1.6 * b(i), "lean": .7 * b(i), "chest": 1.0 * b(i, .5), "head": -1.2 * b(i, .8), "arm": 1.6 * b(i, .7), "staff": 1.2 * b(i, 1.1), "power": .36 + .10 * b(i), "spin": i / n} for i in range(n)]
    ch = springs([(0, v["y"]) for v in vs], 3, flutter=3.2, cycles=2, loop=True)
    out["idle"] = ([p.draw(pose(p, v, c, 1 + .006 * b(i))) for i, (v, c) in enumerate(zip(vs, ch))], 12, True, -1)
    n = 20
    vs = []
    for i in range(n):
        t = i / n
        c = lambda k, ph=0.0: np.cos(2 * np.pi * (k * t - ph))
        nx, ny, na = stride(t, 66, 24, duty=.45, kick=.8)
        fx, fy, fa = stride(t + .5, 66, 24, duty=.45, kick=.8)
        # 앞으로 숙이고 발은 몸 뒤쪽에서 밀어낸다.
        vs.append(dict(x=0, y=-3 - 5 * c(2, .45), tilt=-8 + 1.2 * c(2, .15), lean=-7 + 1.6 * c(2, .2), chest=-3 + 2 * c(1, .05), head=10 - 1.4 * c(2, .3), arm=7 + 5 * c(1, .55), staff=9 + 3 * c(1, .65), nx=nx - 22, ny=ny, na=na * .6, fx=fx - 22, fy=fy, fa=fa * .6, power=.36, spin=t))
    ch = springs([(0, v["y"]) for v in vs], 3, flutter=5.5, cycles=2, loop=True)
    out["run"] = ([p.draw(pose(p, v, np.add(c, (-3, -4, -3)))) for v, c in zip(vs, ch)], 30, True, -1)
    # 주문: 지팡이를 머리 위로 치켜들어 힘을 모으고, CAST에서 앞으로 내뻗는다.
    # 수정이 앞에 선 궁수의 머리보다 높아야 구슬이 지팡이에서 나가는 것이 보인다.
    vs = [cast_values(f) for f in range(35)]
    ch = springs([(v["x"], v["y"]) for v in vs], 3, gain=1.0, flutter=4, cycles=2)
    out["attack"] = ([p.draw(pose(p, v, c)) for v, c in zip(vs, ch)], 30, False, CAST)
    # 불비 부르기 (슬롯 3개 일치)
    rise = [summon_values(f) for f in range(RAISE)]
    hold = [summon_values(RAISE + i) for i in range(HOLD)]
    top = summon_values(RAISE + HOLD)
    fall = [{q: top[q] + (STAND.get(q, 0) - top[q]) * float(smooth(0, 13, i)) if q != "spin" else i / 14 for q in top} for i in range(1, 14)]
    draw = lambda vs, ch: [p.draw(pose(p, v, c)) for v, c in zip(vs, ch)]
    first = springs([(v["x"], v["y"]) for v in rise], 3, gain=1.0, flutter=4, cycles=1)
    loop = springs([(0, v["y"]) for v in hold], 3, flutter=8, cycles=2, loop=True)
    round_ = draw(hold, loop)
    out["skill"] = (draw(rise, first) + round_ * TURNS + draw(fall, springs([(v["x"], v["y"]) for v in fall], 3, flutter=4, cycles=1)), 30, False, RAISE)
    k = {"x": [(0, 0), (1.5, -17, "o"), (4, -13), (9, 0)], "lean": [(0, 0), (1.5, 11, "o"), (9, 0)], "head": [(0, 0), (1, 13, "o"), (3, -7), (9, 0)], "arm": [(0, 0), (2, 14, "o"), (9, 0)], "staff": [(0, 0), (2, 12, "o"), (9, 0)]}
    vs = [{**STAND, **tween(k, f)} for f in range(1, 10)]
    ch = springs([(v["x"], v["y"]) for v in vs], 3, flutter=2)
    out["hurt"] = ([p.draw(pose(p, v, c)) for v, c in zip(vs, ch)], 30, False, -1)
    # 쓰러짐: 지팡이에 매달리듯 주저앉는다.
    k = {"x": [(0, 0), (4, -10, "o"), (12, 6)], "lean": [(0, 0), (4, 10, "o"), (11, -20, "i"), (16, -18)], "chest": [(0, 0), (11, -14, "i"), (16, -13)], "head": [(0, 0), (3, 12, "o"), (12, -22), (16, -20)], "arm": [(0, 0), (4, 12), (11, 26, "i"), (16, 25)], "staff": [(0, 0), (11, 14)], "power": [(0, .36), (10, 0)], "drop": [(0, 0), (4, 0), (11, 1, "i"), (12.5, .94, "o"), (14, 1)]}
    vs = [{**STAND, **tween(k, f)} for f in range(17)]
    ch = springs([(v["x"], v["y"]) for v in vs], 3, gain=.8, flutter=1)
    fs = []
    for v, c in zip(vs, ch):
        img = p.draw(pose(p, v, c * .5))
        # 옷자락이 바닥에 뭉개지며 키가 낮아진다.
        d = v["drop"]
        lim = GROUND - r_y(p)
        fs.append(p.art.warp(img, lambda x, y: (np.zeros_like(x), 92 * d * smooth(lim, lim - 230, y))) if d > 0 else img)
    out["down"] = (fs, 26, False, -1)
    return out


def r_y(p):
    return p.art.y0


if __name__ == "__main__":
    puppet = build()
    m = pose(puppet, cast_values(CAST), (0, 0, 0))
    bake(puppet, "mage", 390, (330, GROUND), frames(puppet), muzzle=at(m["staff"], (435, 512)), skill_point=at(pose(puppet, summon_values(RAISE), (0, 0, 0))["staff"], (435, 512)))
