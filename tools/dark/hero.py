"""검사: 달리기, 대기, 내려베기, 피격, 쓰러짐. 오른손에 칼, 몸 뒤쪽 왼손에 방패를 든다."""
from puppet import *
from shield import shield

GROUND = 916.0
#: 기준 그림에서 방패를 쥔 왼손의 위치
GRIP = (866, 742)


def build():
    r = Art("knight", (525, 610), 280)
    arm = [(778, 702), (806, 696), (822, 712), (848, 718), (856, 700), (862, 698), (872, 718), (916, 690), (916, 712), (886, 734), (896, 758), (886, 758), (866, 746), (846, 754), (826, 768), (814, 766), (838, 745), (806, 742), (786, 730)]
    pauldron = [(758, 700), (760, 682), (776, 669), (794, 669), (808, 684), (812, 704), (798, 712), (776, 708)]
    thigh = [(770, 794), (800, 782), (838, 810), (846, 836), (838, 850), (806, 850), (788, 842), (766, 826)]
    shin = [(795, 838), (838, 832), (843, 850), (827, 876), (815, 896), (788, 898), (790, 872), (794, 852)]
    rear = [(664, 842), (694, 838), (712, 858), (690, 880), (660, 892), (644, 912), (640, 932), (612, 932), (618, 902), (648, 872)]
    sheath = [(608, 870), (640, 842), (700, 802), (742, 774), (764, 764), (774, 780), (722, 816), (652, 860), (618, 874)]
    boot = r.solid(*BOOT, tone=.52, top=.17)
    steel = (40, 40, 46)
    # 칼: 휘두른 자국에 가려진 칼날을 이어 그린다.
    sword = r.empty()
    g, d = np.array([874.0, 727]), np.array([.874, -.485])
    n = np.array([-d[1], d[0]])
    L = 172
    r.paint(sword, r.P(*(g + n * 6.5, g + d * L * .86 + n * 4.6, g + d * L, g + d * L * .86 - n * 4.6, g - n * 6.5)), (156, 152, 144), 2, (14, 13, 15))
    r.paint(sword, r.P(*(g + n * 5, g + d * L * .86 + n * 3.4, g + d * L * .97, g + n * .5)), (84, 82, 82))
    sword[..., :3] *= .72 + .5 * r.brush[..., None]
    hilt = [(850, 716), (856, 696), (864, 696), (874, 716), (916, 688), (916, 714), (888, 734), (898, 760), (884, 760), (868, 744), (852, 750), (828, 770), (812, 766), (840, 746)]
    sword = r.over(r.grab(*hilt), sword)
    glove = r.grab(*arm)
    glove = r.without(glove, [(850, 690), (920, 680), (920, 770), (880, 770), (866, 744), (860, 724), (851, 716)], [(810, 746), (842, 744), (846, 756), (826, 774), (806, 772)])
    glove = r.limb((788, 700), (812, 724), 17, 14, steel, glove)
    body = r.without(r.art, arm, thigh, shin, rear, sheath, [(808, 744), (900, 744), (900, 775), (812, 772)], [(778, 880), (842, 880), (842, 922), (778, 922)], [(500, 872), (900, 872), (900, 960), (500, 960)])
    body = r.fill(r.despeck(body), (664, 834), (700, 802), (742, 774), (764, 764), (774, 780), (722, 816), (672, 846))
    body = r.fill(body, (776, 704), (806, 700), (812, 730), (800, 744), (784, 738))
    body = r.fill(body, (690, 836), (716, 842), (706, 862), (680, 866), (668, 850))
    # 치마 앞자락: 허벅지를 덮는다.
    body = r.fill(body, (766, 792), (790, 786), (806, 806), (800, 836), (782, 842), (764, 830), tone=.85)

    p = Puppet(r)
    p.bone("pelvis", None, (752, 800), (756, 778))
    p.bone("spine", "pelvis", (756, 782), (782, 706))
    p.bone("chest", "spine", (782, 706), (796, 676))
    p.bone("head", "chest", (800, 672), (812, 640))
    p.bone("hair", "head", (792, 646), (742, 638))
    p.bone("cape1", "chest", (770, 684), (712, 716))
    p.bone("cape2", "cape1", (712, 716), (656, 756))
    p.bone("cape3", "cape2", (656, 756), (602, 800))
    p.bone("cape4", "cape3", (602, 800), (548, 850))
    p.bone("skirt_b", "pelvis", (735, 800), (700, 862))
    p.bone("skirt_f", "pelvis", (768, 800), (776, 852))
    p.bone("sheath", "pelvis", (756, 772), (616, 868))
    p.bone("upper", "chest", (788, 700), (812, 724))
    p.bone("fore", "upper", (812, 724), (858, 738))
    p.bone("sword", "fore", (858, 740), (1024, 644))
    p.bone("pad", "chest", (784, 690), (800, 704))
    p.bone("upper_f", "chest", (794, 698), (820, 724))
    p.bone("fore_f", "upper_f", (820, 724), GRIP)
    p.bone("shield", "fore_f", GRIP, (GRIP[0], GRIP[1] + 80))
    for s, hip in (("n", (752, 798)), ("f", (746, 796))):
        o = np.subtract(hip, (752, 798))
        p.bone("thigh_" + s, "pelvis", hip, np.add((822, 836), o))
        p.bone("shin_" + s, "thigh_" + s, np.add((822, 836), o), np.add((801, 893), o))
        p.bone("foot_" + s, "shin_" + s, np.add((801, 893), o), np.add((838, 912), o))
    th = r.limb((752, 798), (820, 834), 25, 18, steel, r.grab(*thigh))
    sh = r.limb((821, 838), (802, 890), 14, 9, steel, r.grab(*shin))
    for s, tone in (("f", .55), ("n", 1.0)):
        o = np.subtract(p.bones["thigh_" + s][1], (752, 798))
        mv = lambda im: cv2.warpAffine(im, np.float32([[1, 0, o[0]], [0, 1, o[1]]]), (r.w, r.h))
        p.layer("foot_" + s, mv(boot), ["foot_" + s], tone=tone)
        p.layer("shin_" + s, mv(sh), ["shin_" + s], tone=tone)
        p.layer("thigh_" + s, mv(th), ["thigh_" + s], tone=tone)
        if s == "f":
            p.layer("arm_f", cv2.warpAffine(glove, np.float32([[1, 0, 7], [0, 1, 1]]), (r.w, r.h)), ["upper_f", "fore_f"], power=6, tone=.6)
    p.layer("body", body, ["pelvis", "spine", "chest", "head", "hair", "cape1", "cape2", "cape3", "cape4", "skirt_b", "skirt_f"], limit={"skirt_b": lambda x, y: x > 690, "cape4": lambda x, y: x < 640})
    p.layer("sheath", r.grab(*sheath), ["sheath"])
    guard, mid = shield()
    left, top = np.subtract(r.P(GRIP)[0], mid) + r.m
    p.layer("shield", cv2.warpAffine(guard, np.float32([[1, 0, left], [0, 1, top]]), (r.w, r.h)), ["shield"])
    p.layer("sword", sword, ["sword"])
    p.layer("arm", glove, ["upper", "fore"], power=6)
    p.layer("pad", r.grab(*pauldron), ["pad"])
    return p


KEYS = ("x", "y", "lean", "chest", "head", "up", "fore", "sword", "nx", "ny", "na", "fx", "fy", "fa")
# 대기: 두 발을 벌려 버티고, 방패를 앞세운 채 칼을 치켜든다. 팔이 얼굴을 가리지 않게 한다. sx, sy, sa는 방패의 앞뒤, 위아래, 기울기
STAND = dict(x=0, y=-10, tilt=-3, lean=1, chest=1, head=2, up=35, fore=12, sword=3, nx=50, ny=0, na=0, fx=-58, fy=0, fa=-10, sx=2, sy=8, sa=-3)


def pose(p, v, chain, hair=0.0, sheath=0.0, breathe=1.0):
    q = {"root": (v["x"], v["y"]), "pelvis": v.get("tilt", 0.0), "spine": (v["lean"], breathe), "chest": v["chest"], "head": v["head"], "upper": v["up"], "fore": v["fore"], "sword": v["sword"], "pad": v["up"] * .35, "hair": hair, "sheath": sheath}
    for i in range(4):
        q[f"cape{i + 1}"] = chain[i]
    p.leg(q, ("thigh_n", "shin_n", "foot_n"), (752 + v["nx"], 893 - v["ny"]), v["na"])
    p.leg(q, ("thigh_f", "shin_f", "foot_f"), (746 + v["fx"], 892 - v["fy"]), v["fa"])
    p.leg(q, ("upper_f", "fore_f", "shield"), lambda out: at(out["chest"], GRIP) + (v.get("sx", 0), v.get("sy", 0)), v.get("sa", 0), bend=-1)
    # 치맛자락은 허벅지를 반쯤 따라간다.
    q["skirt_f"] = np.clip((max(v["nx"], v["fx"]) - 50) * .22, -14, 16)
    q["skirt_b"] = np.clip((min(v["nx"], v["fx"]) + 50) * .20, -16, 12)
    return p.solve(q)


def run_values(t):
    c = lambda k, ph=0.0: np.cos(2 * np.pi * (k * t - ph))
    nx, ny, na = stride(t, 59, 56)
    fx, fy, fa = stride(t + .5, 59, 56)
    # 디딘 직후 가장 낮고, 두 발이 뜰 때 가장 높다.
    # 골반부터 앞으로 숙이고 발은 몸 뒤쪽에서 길게 밀어낸다. 발이 몸보다 앞서면 뒤로 주저앉아 보인다.
    back = -24
    return dict(x=0, y=-13 - 7 * c(2, .45), tilt=-9 + 1.5 * c(2, .15), lean=-6 + 1.8 * c(2, .2), chest=-2 + 3 * c(1, .05), head=10 - 1.6 * c(2, .25), up=43 + 5 * c(1, .55), fore=16 + 3 * c(1, .62), sword=7 + 3 * c(1, .70) + 2.5 * c(2, .4), sx=2 + 5 * c(1, .1), sy=6 + 3 * c(2, .3), sa=-6 + 3 * c(1, .2), nx=nx + back, ny=ny, na=na, fx=fx + back, fy=fy, fa=fa)


def attack_values(f):
    """f: 30fps 프레임. 9에서 칼이 닿는다."""
    # 칼을 치켜드는 동안은 조금 천천히, 내려치는 순간은 그대로 빠르게
    f = f * 5.4 / 7.4 if f < 7.4 else f - 2
    k = {
        "tilt": [(0, -3), (4, 2, "o"), (5.4, 3, "l"), (7, -8, "i"), (13, -8), (22, -3)],
        "x": [(0, 0), (4, -24, "o"), (5.4, -27, "l"), (7, 88, "i"), (9, 96, "o"), (13, 92), (22, 0)],
        "y": [(0, -10), (4, -4, "o"), (5.4, -3, "l"), (6.4, -18, "s"), (7.4, 8, "i"), (9, 4, "o"), (13, 2), (22, -10)],
        "lean": [(0, 1), (4, 13, "o"), (5.4, 15, "l"), (7, -13, "i"), (8.5, -17, "o"), (13, -14), (22, 1)],
        "chest": [(0, 1), (4, 9, "o"), (5.4, 10, "l"), (7, -7, "i"), (9, -9, "o"), (13, -7), (22, 1)],
        "head": [(0, 2), (4, -13, "o"), (5.4, -14, "l"), (7, 18, "i"), (13, 16), (22, 2)],
        "up": [(0, 35), (4, 80, "o"), (5.4, 86, "l"), (7, 0, "i"), (8.5, -8, "o"), (13, -5), (22, 35)],
        "fore": [(0, 12), (4, 32, "o"), (5.4, 38, "l"), (7, 0, "i"), (9, -4, "o"), (13, -3), (22, 12)],
        "sword": [(0, 3), (4, 16, "o"), (5.4, 28, "l"), (6.4, 26, "s"), (7, -2, "i"), (8.5, -9, "o"), (13, -5), (22, 3)],
        # 칼을 내려치는 동안 방패는 몸 쪽으로 당겨 균형을 잡는다.
        "sx": [(0, 2), (4, 8, "o"), (5.4, 10, "l"), (7, -26, "i"), (9, -34, "o"), (13, -30), (22, 2)],
        "sy": [(0, 8), (4, -4, "o"), (5.4, -6, "l"), (7, 10, "i"), (9, 14, "o"), (13, 12), (22, 8)],
        "sa": [(0, -3), (4, 5, "o"), (5.4, 7, "l"), (7, -16, "i"), (9, -22, "o"), (13, -18), (22, -3)],
        "nx": [(0, 50), (4, 38, "o"), (5.4, 38, "l"), (7, 148, "s"), (14, 148, "l"), (20, 50), (22, 50)],
        "ny": [(0, 0), (4, 10, "o"), (5.4, 16, "l"), (6.4, 20, "s"), (7, 0, "i"), (14, 0, "l"), (17, 14), (20, 0), (22, 0)],
        "na": [(0, 0), (4, 14), (6.4, 16), (7, 0, "i"), (14, 0), (17, -14), (20, 0), (22, 0)],
        "fx": [(0, -58), (5.6, -58, "l"), (7.4, -14, "s"), (14, -14, "l"), (20.5, -58), (22, -58)], "fy": [(0, 0), (5.4, 0), (7, 10, "s"), (13, 9), (19, 0), (22, 0)], "fa": [(0, -10), (5.4, -4), (7, -46, "s"), (13, -44), (19, -10), (22, -10)],
    }
    return {n: float(curve(v, f)) for n, v in k.items()}


#: 연속 베기에서 칼이 나가는 프레임
WAVES = (12, 24, 36)
RED = (.98, .16, .10)


def wave_values(f):
    """연속 베기. 내려베고, 되올려 베고, 힘을 모아 크게 내려벤다. 팔과 다리의 때를 따로 잡는다."""
    arms = float(curve([(0, 0), (8, 7.0, "o"), (10.2, 7.4, "l"), (12, 9, "i"), (15, 10.6, "o"), (21.4, 10.9, "l"), (24, 7.5, "i"), (31, 6.6, "s"), (34.2, 7.3, "l"), (36, 9, "i"), (41, 12.5, "o"), (46, 13.5, "l"), (56, 24, "s")], f))
    legs = float(curve([(0, 0), (8, 7.0, "o"), (10.2, 7.4, "l"), (12, 9, "i"), (16, 10, "o"), (45, 12.5, "l"), (56, 24, "s")], f))
    v, low = attack_values(arms), attack_values(legs)
    for k in ("x", "y", "tilt", "nx", "ny", "na", "fx", "fy", "fa"):
        v[k] = low[k]
    v["x"] += float(curve([(20, 0), (24, 14, "i"), (32, -34, "s"), (34.2, -38, "l"), (36, 22, "i"), (39, 30, "o"), (46, 24), (56, 0)], f))
    v["y"] += float(curve([(22, 0), (24, -10, "o"), (33, -4), (36, 14, "i"), (40, 10, "o"), (56, 0)], f))
    if 28 <= f < 35:
        v["sword"] += 1.3 * (-1) ** int(f)  # 힘을 모으는 떨림
    return v


def burning(p, m, heat):
    """칼날이 붉게 달아오른다."""
    r = p.art
    sword = p.draw(m, only=("sword",))
    a = sword[..., 3:]
    wide, near = cv2.GaussianBlur(a, (0, 0), 15)[..., None], cv2.GaussianBlur(a, (0, 0), 4)[..., None]
    halo = np.clip(wide * 1.7 + near * .9, 0, 1) * heat * .85
    glow = np.concatenate([np.array(RED) * halo, halo], 2).astype(np.float32)
    core = np.concatenate([a * np.array([1.0, .90, .80]), a], 2).astype(np.float32) * heat * .9
    return glow, core


def frames(p):
    r = p.art
    out = {}
    # 대기
    n = 24
    vs = []
    for i in range(n):
        b = np.sin(2 * np.pi * i / n)
        vs.append({**STAND, "y": STAND["y"] - 2.2 * b, "lean": 1 + .9 * b, "chest": 1 + 1.2 * np.sin(2 * np.pi * i / n - .5), "head": 2 - 1.2 * np.sin(2 * np.pi * i / n - .8), "up": 35 + 1.8 * np.sin(2 * np.pi * i / n - .7), "sword": 3 + 2.6 * np.sin(2 * np.pi * i / n - 1.2), "sy": 8 - 1.6 * np.sin(2 * np.pi * i / n - .4), "sa": -3 + 1.2 * np.sin(2 * np.pi * i / n - .9)})
    ch = springs([(0, v["y"]) for v in vs], 4, gain=1, flutter=3.2, cycles=2, loop=True)
    out["idle"] = ([p.draw(pose(p, v, c, hair=c[1] * 1.4, breathe=1 + .008 * np.sin(2 * np.pi * i / n))) for i, (v, c) in enumerate(zip(vs, ch))], 12, True, -1)
    # 달리기
    n = 20
    vs = [run_values(i / n) for i in range(n)]
    ch = springs([(0, v["y"]) for v in vs], 4, gain=1.0, flutter=5.5, cycles=2, loop=True)
    out["run"] = ([p.draw(pose(p, v, np.add(c, (-3, -4, -3, -2)), hair=c[1] * 1.6, sheath=c[0] * .5)) for v, c in zip(vs, ch)], 30, True, -1)
    # 내려베기
    fs, times = [], list(range(0, 25))
    vs = [attack_values(f) for f in times]
    ch = springs([(v["x"], v["y"]) for v in vs], 4, gain=.8, flutter=3, cycles=1.5)
    for f, v, c in zip(times, vs, ch):
        m = pose(p, v, c, hair=c[1], sheath=c[0] * .4)
        if 8 <= f <= 10:
            # 가장 빠른 순간은 칼날이 번진 자국으로 보인다.
            states = [pose(p, attack_values(s), c) for s in np.linspace(max(7.6, f - 1.9), f, 60)]
            fs.append(r.over(p.draw(m), p.trail(states, "sword", (915, 707), (1020, 646))))
        else:
            fs.append(p.draw(m))
    out["attack"] = (fs, 30, False, 9)
    # 검기 연속 베기 (슬롯 3개 일치)
    fs = []
    vs = [wave_values(f) for f in range(57)]
    ch = springs([(v["x"], v["y"]) for v in vs], 4, gain=.8, flutter=5, cycles=4)
    for f, (v, c) in enumerate(zip(vs, ch)):
        m = pose(p, v, c, hair=c[1], sheath=c[0] * .4)
        heat = float(curve([(0, 0), (9, .8), (15, .7), (22, .7), (26, .6), (34, 1.25, "i"), (38, 1), (50, 0)], f))
        glow, core = burning(p, m, min(1.0, heat))
        img = r.over(core, r.over(p.draw(m), glow))
        for k in WAVES:
            if k - 1 <= f <= k + 2:
                states = [pose(p, wave_values(s), c) for s in np.linspace(max(k - 1.9, f - 2.4), min(f, k + .6), 150)]
                far = 1.32 if k == WAVES[-1] else 1.22
                tip = np.array((915, 707)) + (np.array((1024, 644)) - (915, 707)) * far
                img = r.over(img, p.trail(states, "sword", (905, 712), tip, power=(1, 1, .75, .4)[f - k + 1], hot=RED))
        fs.append(img)
    out["skill"] = (fs, 30, False, WAVES[0])
    # 피격: 방패를 치켜들어 막는다.
    fs = []
    hit = {"x": [(0, 0), (1.5, -20, "o"), (4, -16), (9, 0)], "lean": [(0, 1), (1.5, 15, "o"), (4, 11), (9, 1)], "chest": [(0, 1), (1.5, 10, "o"), (9, 1)], "head": [(0, 2), (1, 16, "o"), (3, -5), (9, 2)], "up": [(0, 35), (2, 46, "o"), (9, 35)], "sword": [(0, 3), (2, 20, "o"), (9, 3)], "y": [(0, -10), (2, -3, "o"), (9, -10)],
           "sx": [(0, 2), (1.2, 14, "o"), (4, 4), (9, 2)], "sy": [(0, 8), (1.2, -16, "o"), (4, -12), (9, 8)], "sa": [(0, -3), (1.2, 16, "o"), (4, 9), (9, -3)]}
    vs = [{**STAND, **{k: float(curve(v, f)) for k, v in hit.items()}} for f in range(1, 10)]
    ch = springs([(v["x"], v["y"]) for v in vs], 4, gain=.8, flutter=2)
    out["hurt"] = ([p.draw(pose(p, v, c, hair=c[1])) for v, c in zip(vs, ch)], 30, False, -1)
    # 쓰러짐: 비틀거리다 한쪽 무릎을 꿇고 칼을 짚는다.
    fall = {"x": [(0, 0), (4, -16, "o"), (12, -6)], "y": [(0, -10), (4, -2), (10, 46, "i"), (11.5, 40, "o"), (13, 44)], "lean": [(0, 1), (4, 16, "o"), (10, -20, "i"), (13, -16), (16, -18)], "chest": [(0, 2), (4, 8), (11, -12), (16, -13)],
            "head": [(0, 2), (3, 16, "o"), (10, -14), (13, -30, "o"), (16, -28)], "up": [(0, 35), (4, 42, "o"), (10, 14, "i"), (16, 12)], "fore": [(0, 12), (4, 14), (10, 0)], "sword": [(0, 3), (4, 24, "o"), (10, -46, "i"), (16, -45)],
            "sx": [(0, 2), (4, -4, "o"), (10, 10, "i"), (16, 8)], "sy": [(0, 8), (4, 14), (10, 26, "i"), (16, 26)], "sa": [(0, -3), (4, 12, "o"), (10, -14, "i"), (13, -9), (16, -10)],
            "nx": [(0, 50), (6, 44), (10, 44)], "fx": [(0, -58), (8, -72), (16, -74)], "na": [(0, 0)], "fa": [(0, -10), (10, -74, "i"), (16, -76)], "fy": [(0, 0), (10, 5)]}
    vs = [{**STAND, **tween(fall, f)} for f in range(17)]
    ch = springs([(v["x"], v["y"]) for v in vs], 4, gain=.8, flutter=1)
    out["down"] = ([p.draw(pose(p, v, c + np.array([8, 6, 4, 2]) * min(1, i / 11), hair=c[1])) for i, (v, c) in enumerate(zip(vs, ch))], 26, False, -1)
    return out


if __name__ == "__main__":
    puppet = build()
    blow = pose(puppet, attack_values(9), (0, 0, 0, 0))
    bake(puppet, "hero", 290, (735, GROUND), frames(puppet), reach=at(blow["sword"], (1024, 644)), skill_point=at(pose(puppet, wave_values(34), (0, 0, 0, 0))["sword"], (980, 670)), guard_point=at(pose(puppet, STAND, (0, 0, 0, 0))["shield"], GRIP))
