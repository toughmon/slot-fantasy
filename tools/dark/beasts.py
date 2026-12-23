"""그림자 늑대(네발 질주, 덮치기)와 망령 늑대(떠다니기). 왼쪽을 본다."""
import sys

from puppet import *


def wolf():
    ground = 876.0
    r = Art("wolf", (1075, 685), 190)
    rear = r.smoke((1205, 740), (1290, 730), (1345, 760), (1345, 800), (1318, 812), (1240, 806), (1205, 800))
    hair = r.smoke((1170, 690), (1250, 690), (1300, 735), (1300, 760), (1200, 730))
    gx = np.mgrid[0:r.h, 0:r.w][1] - r.m + r.x0
    rear = rear * smooth(1344, 1296, gx + 26 * (r.grain - .5))[..., None]
    whole = r.over(r.art, r.over(rear, hair * .8))
    far_leg = [(1112, 812), (1142, 804), (1150, 824), (1130, 840), (1112, 850), (1106, 878), (1076, 878), (1078, 862), (1098, 844), (1104, 824)]
    near_leg = [(1156, 826), (1184, 804), (1216, 800), (1222, 820), (1196, 832), (1174, 842), (1170, 868), (1140, 868), (1144, 848), (1154, 836)]
    body = r.without(whole, [(1108, 822), (1150, 822), (1140, 846), (1112, 856), (1106, 882), (1070, 882), (1072, 860), (1096, 842)], [(1146, 834), (1174, 818), (1190, 822), (1224, 820), (1224, 836), (1180, 846), (1174, 872), (1136, 872), (1140, 846)])
    body = r.without(body, [(1210, 812), (1350, 812), (1350, 890), (1210, 890)], soft=5)
    body = r.despeck(body, 30)
    fur = (42, 44, 54)
    p = Puppet(r)
    p.bone("pelvis", None, (1262, 772), (1236, 766))
    p.bone("spine", "pelvis", (1236, 766), (1192, 758))
    p.bone("chest", "spine", (1192, 758), (1162, 760))
    p.bone("neck", "chest", (1162, 762), (1134, 768))
    p.bone("head", "neck", (1134, 770), (1100, 788))
    p.bone("tail1", "pelvis", (1272, 764), (1302, 772))
    p.bone("tail2", "tail1", (1302, 772), (1338, 786))
    fl = r.limb((1150, 790), (1112, 836), 15, 9, fur, r.limb((1112, 836), (1092, 868), 7, 5, fur, r.grab(*far_leg), fur=4), fur=7)
    fr = r.limb((1204, 796), (1164, 830), 16, 9, fur, r.limb((1164, 830), (1158, 858), 7, 6, fur, r.grab(*near_leg), fur=4), fur=7)
    dark = (36, 38, 48)
    hind = r.limb((1258, 782), (1289, 828), 27, 10, dark, r.limb((1290, 828), (1271, 864), 10, 6, dark, r.limb((1274, 867), (1256, 871), 6, 5, dark, fur=4), fur=6), fur=11)
    for s, tone, dx in (("f", .7, 8), ("n", 1.0, 0)):
        h = np.array((1262.0 + dx, 788.0))
        p.bone("h_thigh_" + s, "pelvis", h, (1290 + dx, 830))
        p.bone("h_shin_" + s, "h_thigh_" + s, (1290 + dx, 830), (1272 + dx, 866))
        p.layer("hind_" + s, cv2.warpAffine(hind, np.float32([[1, 0, dx], [0, 1, 0]]), (r.w, r.h)), ["h_thigh_" + s, "h_shin_" + s], power=6, tone=tone)
    p.bone("f_up_f", "chest", (1150, 790), (1112, 836))
    p.bone("f_low_f", "f_up_f", (1112, 836), (1092, 868))
    p.bone("f_up_n", "chest", (1204, 796), (1164, 830))
    p.bone("f_low_n", "f_up_n", (1164, 830), (1158, 860))
    p.layer("front_f", fl, ["f_up_f", "f_low_f"], power=6, tone=.8)
    p.layer("front_n", fr, ["f_up_n", "f_low_n"], power=6)
    p.layer("body", body, ["pelvis", "spine", "chest", "neck", "head", "tail1", "tail2"])

    stand = dict(x=0, y=0, pel=0, sp=0, ch=0, neck=0, head=0, hn=(4, 0), hf=(14, 0), fn=(-6, 0), ff=(-14, 0))

    def pose(v, tail):
        q = {"root": (v["x"], v["y"]), "pelvis": v["pel"], "spine": v["sp"], "chest": v["ch"], "neck": v["neck"], "head": v["head"], "tail1": tail[0], "tail2": tail[1]}
        g = 868
        p.leg(q, ("h_thigh_n", "h_shin_n", None), (1266 + v["hn"][0], g - 1 - v["hn"][1]), 0, bend=1)
        p.leg(q, ("h_thigh_f", "h_shin_f", None), (1274 + v["hf"][0], g - 1 - v["hf"][1]), 0, bend=1)
        p.leg(q, ("f_up_n", "f_low_n", None), (1186 + v["fn"][0], g - 6 - v["fn"][1]), 0, bend=-1)
        p.leg(q, ("f_up_f", "f_low_f", None), (1132 + v["ff"][0], g - v["ff"][1]), 0, bend=-1)
        return p.solve(q)

    def paw(t, reach, lift, duty):
        x, y, _ = stride(t, reach, lift, duty)
        return -x, y

    out = {}
    n = 24
    b = lambda i, ph=0.0: np.sin(2 * np.pi * i / n - ph)
    vs = [{**stand, "y": 2 + 1.8 * b(i), "neck": 3 * b(i, .4), "head": -2 - 3 * b(i, .8), "sp": 1.2 * b(i)} for i in range(n)]
    ch = springs([(0, v["y"]) for v in vs], 2, flutter=7, cycles=2, loop=True)
    out["idle"] = ([p.draw(pose(v, c)) for v, c in zip(vs, ch)], 14, True, -1)
    n = 15
    vs = []
    for i in range(n):
        t = i / n
        s = lambda ph: np.sin(2 * np.pi * (t - ph))
        vs.append(dict(x=6 * s(.1), y=-8 + 9 * s(.30), pel=9 * s(.12), sp=-10 * s(.16), ch=-5 * s(.22), neck=8 * s(.30), head=-5 * s(.36), hn=paw(t, 40, 26, .35), hf=paw(t - .10, 40, 26, .35), fn=paw(t - .48, 40, 30, .35), ff=paw(t - .60, 40, 30, .35)))
    ch = springs([(0, v["y"]) for v in vs], 2, gain=-1.6, flutter=8, loop=True)
    out["run"] = ([p.draw(pose(v, c)) for v, c in zip(vs, ch)], 30, True, -1)
    # 덮치기: 몸을 낮췄다가 뛰어올라 9에서 문다.
    k = {"x": [(0, 0), (4, 34, "o"), (6, 38, "l"), (9, -96, "i"), (11, -108, "o"), (14, -100), (19, -20), (23, 0)], "y": [(0, 2), (4, 20, "o"), (6, 22, "l"), (7.6, -36, "o"), (9, -20, "i"), (11, 4, "i"), (14, 8), (17, -14), (20, 6, "i"), (23, 2)],
         "pel": [(0, 0), (4, 12, "o"), (6, 14, "l"), (7.6, -16, "o"), (9, -6), (11, 10, "o"), (16, 4), (23, 0)], "sp": [(0, 0), (4, -8, "o"), (6, -10, "l"), (7.6, 8, "o"), (11, -6), (23, 0)], "ch": [(0, 0), (6, -6), (8, 6), (23, 0)],
         "neck": [(0, 0), (4, -10, "o"), (6, -14, "l"), (8, -8), (9, 20, "i"), (11, 24, "o"), (13, 12), (23, 0)], "head": [(0, -2), (6, 8), (8, -22, "o"), (9, 16, "i"), (12, 12), (23, -2)]}
    legs = {"hn": [(0, (4, 0)), (6, (-4, 0)), (7.2, (44, 2), "o"), (9, (30, 24)), (11, (-90, 0), "s"), (15, (-90, 0)), (18, (-20, 16)), (20, (4, 0)), (23, (4, 0))], "hf": [(0, (14, 0)), (6, (8, 0)), (7.2, (54, 0), "o"), (9, (44, 20)), (11, (-80, 0), "s"), (15, (-80, 0)), (18, (-10, 12)), (20, (14, 0)), (23, (14, 0))],
            "fn": [(0, (-6, 0)), (4, (-14, 0)), (6, (-14, 0)), (7.6, (-66, 46), "o"), (9, (-140, 26), "s"), (11, (-128, 0), "i"), (14, (-120, 0)), (17, (-60, 26)), (19, (-6, 0)), (23, (-6, 0))], "ff": [(0, (-14, 0)), (4, (-24, 0)), (6, (-24, 0)), (7.6, (-76, 54), "o"), (9, (-154, 34), "s"), (11, (-138, 0), "i"), (14, (-130, 0)), (17, (-70, 30)), (19, (-14, 0)), (23, (-14, 0))]}
    vs = [{**stand, **tween(k, f), **{a: tuple(curve(b2, f)) for a, b2 in legs.items()}} for f in range(24)]
    ch = springs([(v["x"], v["y"]) for v in vs], 2, gain=-.8, flutter=3)
    out["attack"] = ([p.draw(pose(v, c)) for v, c in zip(vs, ch)], 30, False, 9)
    k = {"x": [(0, 0), (1.5, 24, "o"), (4, 18), (9, 0)], "pel": [(0, 0), (1.5, -7, "o"), (9, 0)], "neck": [(0, 0), (1.2, -24, "o"), (4, 8), (9, 0)], "y": [(0, 2), (2, 9, "o"), (9, 2)]}
    vs = [{**stand, **tween(k, f)} for f in range(1, 10)]
    ch = springs([(v["x"], v["y"]) for v in vs], 2, gain=-.8, flutter=2)
    out["hurt"] = ([p.draw(pose(v, c)) for v, c in zip(vs, ch)], 30, False, -1)
    k = {"x": [(0, 0), (3, 20, "o"), (12, 34)], "y": [(0, 2), (3, -6), (9, 26, "i")], "pel": [(0, 0), (10, -8)], "neck": [(0, 0), (2, -26, "o"), (10, 20)], "head": [(0, -2), (10, 14)]}
    fs = []
    for f in range(15):
        img = p.draw(pose({**stand, **tween(k, f)}, (0, 0)))
        fs.append(dissolve(r, img, min(.88, max(0, (f - 2) / 13))))
    out["down"] = (fs, 26, False, -1)
    bake(p, "wolf", 178, (1195, ground), out)


def wraith():
    r = Art("wolf_leap", (1275, 570), 180)
    tail = r.without(r.smoke((1330, 600), (1370, 500), (1500, 470), (1505, 560), (1474, 596), (1458, 690), (1440, 728), (1400, 735), soft=7), [(1296, 566), (1414, 566), (1414, 596), (1296, 596)], soft=2)
    whole = r.over(r.art, tail)
    leg_a = [(1300, 722), (1338, 716), (1342, 740), (1328, 756), (1328, 778), (1300, 778)]
    leg_b = [(1340, 742), (1366, 722), (1406, 716), (1412, 738), (1378, 750), (1368, 792), (1336, 792)]
    fur = (46, 48, 60)
    la = r.limb((1342, 706), (1318, 738), 14, 9, fur, r.grab(*leg_a), fur=7)
    lb = r.limb((1404, 712), (1356, 742), 15, 9, fur, r.grab(*leg_b), fur=7)
    body = r.despeck(r.without(whole, [(1296, 730), (1340, 730), (1340, 780), (1296, 780)], [(1336, 748), (1362, 736), (1412, 736), (1412, 800), (1330, 800)]), 20)
    p = Puppet(r)
    p.bone("hips", None, (1440, 670), (1420, 668))
    p.bone("spine", "hips", (1420, 668), (1372, 660))
    p.bone("neck", "spine", (1372, 660), (1340, 660))
    p.bone("head", "neck", (1340, 662), (1296, 684))
    p.bone("smoke1", "spine", (1396, 600), (1420, 560))
    p.bone("smoke2", "smoke1", (1420, 560), (1470, 510))
    p.bone("rear", "hips", (1440, 670), (1476, 690))
    p.bone("a_up", "spine", (1342, 706), (1318, 740))
    p.bone("a_low", "a_up", (1318, 740), (1314, 772))
    p.bone("b_up", "spine", (1404, 712), (1354, 744))
    p.bone("b_low", "b_up", (1354, 744), (1350, 784))
    p.layer("leg_a", la, ["a_up", "a_low"], power=6, tone=.8)
    p.layer("leg_b", lb, ["b_up", "b_low"], power=6)
    p.layer("body", body, ["hips", "spine", "neck", "head", "smoke1", "smoke2", "rear"])

    def pose(v, c):
        q = {"root": (v["x"], v["y"]), "hips": v["pel"], "spine": v["sp"], "neck": v["neck"], "head": v["head"], "smoke1": c[0], "smoke2": c[1], "rear": -c[0], "a_up": v["a"], "a_low": v["a2"], "b_up": v["b"], "b_low": v["b2"]}
        return p.solve(q)

    zero = dict(x=0, y=0, pel=0, sp=0, neck=0, head=0, a=0, a2=0, b=0, b2=0)
    out = {}

    def drift(n, amp, paddle, fps, flutter, tilt=0):
        vs = []
        for i in range(n):
            s = lambda ph=0.0: np.sin(2 * np.pi * i / n - ph)
            vs.append(dict(x=0, y=-amp * s(), pel=tilt + 3 * s(.6), sp=-3 * s(.9), neck=4 * s(1.2), head=-4 * s(1.6), a=paddle * s(.4), a2=-paddle * .9 * s(1.3) - paddle * .3, b=-paddle * s(.4), b2=-paddle * .9 * s(1.3 + np.pi) - paddle * .3))
        ch = springs([(0, v["y"]) for v in vs], 2, gain=-1, flutter=flutter, cycles=2, loop=True)
        return ([p.draw(pose(v, c)) for v, c in zip(vs, ch)], fps, True, -1)
    out["idle"] = drift(26, 8, 9, 15, 7)
    out["run"] = drift(20, 10, 30, 28, 10, tilt=5)
    k = {"x": [(0, 0), (4, 32, "o"), (6, 36, "l"), (9, -104, "i"), (11, -114, "o"), (14, -104), (22, 0)], "y": [(0, 0), (4, -26, "o"), (6, -30, "l"), (9, 34, "i"), (12, 38, "o"), (22, 0)], "pel": [(0, 0), (4, -12, "o"), (6, -14, "l"), (9, 14, "i"), (13, 10), (22, 0)], "sp": [(0, 0), (6, -6), (9, 8, "i"), (22, 0)],
         "neck": [(0, 0), (6, -20), (9, 18, "i"), (11, 22, "o"), (22, 0)], "head": [(0, 0), (6, -14), (9, 14, "i"), (22, 0)], "a": [(0, 0), (6, 24), (8, -52, "s"), (12, -40), (22, 0)], "a2": [(0, 0), (6, -44), (8, -6), (22, 0)], "b": [(0, 0), (6, 30), (8.5, -58, "s"), (12, -44), (22, 0)], "b2": [(0, 0), (6, -50), (8.5, -4), (22, 0)]}
    vs = [{**zero, **tween(k, f)} for f in range(23)]
    ch = springs([(v["x"], v["y"]) for v in vs], 2, gain=-.7, flutter=5, cycles=2)
    out["attack"] = ([p.draw(pose(v, c)) for v, c in zip(vs, ch)], 30, False, 9)
    k = {"x": [(0, 0), (1.5, 26, "o"), (9, 0)], "pel": [(0, 0), (1.5, -9, "o"), (9, 0)], "neck": [(0, 0), (1.2, -22, "o"), (4, 8), (9, 0)]}
    out["hurt"] = ([p.draw(pose({**zero, **tween(k, f)}, (4, 6))) for f in range(1, 10)], 30, False, -1)
    k = {"x": [(0, 0), (12, 30, "o")], "y": [(0, 0), (12, -12)], "pel": [(0, 0), (4, -14, "o")], "neck": [(0, 0), (3, -26, "o"), (12, 10)]}
    out["down"] = ([dissolve(r, p.draw(pose({**zero, **tween(k, f)}, (f, f * 2))), min(.88, max(0, (f - 1) / 14))) for f in range(15)], 26, False, -1)
    bake(p, "wraith", 215, (1370, 822), out)


if __name__ == "__main__":
    for name in sys.argv[1:] or ["wolf", "wraith"]:
        globals()[name]()
