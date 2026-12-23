"""고목 거인, 숲, 폐허, 땅, 풀 모델."""
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from shapes import *


def branch(rng, start, direction, length, radius, depth, out, bend=.35, gravity=0.0, seg=10):
    n = max(8, int(length * 14))
    pts, d = [np.array(start, float)], unit(direction).astype(float)
    step = length / 5
    for _ in range(5):
        d = unit(d + rng.normal(0, bend, 3) + [0, gravity, 0]).astype(float)
        pts.append(pts[-1] + d * step)
    path = spline(pts, n)
    out.append(tube(path, radius * np.linspace(1, .18, n) ** .9, max(5, seg), .22, 2.0, seed=rng.random() * 50))
    if depth > 0:
        for _ in range(rng.integers(2, 5)):
            t = rng.uniform(.3, .95)
            i = int(t * (n - 1))
            tan = path[min(i + 1, n - 1)] - path[max(i - 1, 0)]
            branch(rng, path[i], unit(tan) + rng.normal(0, .75, 3), length * rng.uniform(.4, .65), radius * (1 - .75 * t) * .8, depth - 1, out, bend, gravity, seg - 2)


def tree(seed):
    rng = np.random.default_rng(seed)
    r = rng.uniform(.42, .62)
    lean = rng.normal(0, .5, 2)
    pts = [[0, -.4, 0]] + [[lean[0] * (h / 14) ** 1.5 * 2 + rng.normal(0, .22), h, lean[1] * h / 14 + rng.normal(0, .16)] for h in (1.6, 3.6, 6, 9, 12, 15)]
    n = 520
    path = spline(pts, n)
    y = path[:, 1]
    rad = r * (1.0 - .035 * y) * (1 + .75 * np.exp(-np.maximum(y, 0) / .55))
    ph = rng.random(3) * 6
    k = rng.integers(4, 7)

    def lobes(a, t):
        h = np.interp(t, np.linspace(0, 1, n), y)
        tw = a + h * .22
        return 1 + (.30 * np.cos(k * tw + ph[0]) + .16 * np.cos((k + 3) * tw + ph[1])) * np.exp(-np.maximum(h, 0) / 1.1) + .10 * np.cos(3 * tw + ph[2])

    parts = [tube(path, rad, 150, .20, 2.4, lobes, seed)]
    for i in range(7):
        a = i * .9 + rng.random()
        d = np.array([np.cos(a), 0, np.sin(a)])
        L = rng.uniform(1.0, 2.2)
        p = spline([d * r * .5 + [0, .75, 0], d * r * 1.25 + [0, .28, 0], d * (r * 1.3 + L * .4) + [0, .10, 0] + rng.normal(0, .08, 3), d * (r * 1.3 + L * .75) + [0, .03, 0] + rng.normal(0, .12, 3) * [1, .2, 1], d * (r * 1.3 + L) + [0, -.18, 0]], 60)
        parts.append(tube(p, np.linspace(.24, .05, 60), 20, .22, 1.6, seed=i))
    for i in range(6):
        h = rng.uniform(3.6, 11)
        j = int(np.argmin(np.abs(y - h)))
        a = rng.random() * 6.28
        branch(rng, path[j], [np.cos(a), rng.uniform(.1, .7), np.sin(a) * .6], rng.uniform(2.2, 4.2), rad[j] * .36, 2, parts, .3, .04)
    return {"bark__tree": join(parts)}


def treant():
    """왼쪽(-x)을 보는 5m 거인."""
    rng = np.random.default_rng(5)
    pel, chest, head = V(.25, 2.0, 0), V(-.25, 3.35, .05), V(-1.08, 3.95, .42)
    sN, eN, wN = V(-.18, 3.75, 1.0), V(-.75, 2.35, 1.55), V(-1.45, 1.15, 1.35)
    sF, eF, wF = V(-.25, 3.85, -.95), V(-1.75, 3.95, -1.45), V(-2.55, 5.05, -1.05)
    H = Frame(head, head + V(.12, 1, 0), V(-1, -.20, .62))
    core = V(-.72, 3.02, .42)

    def bark(p, limb=1.0):
        q = p * V(1, .15, 1)
        w = noise(p, 1.3, 2)[..., None] * .8
        return (.105 * (ridge(q + w * .6, 3.4, 2) - .62) + .040 * (ridge(q + w * .4, 9.0, 2) - .55)) * limb

    def fingers(p, w, d, n, sc):
        out = 9.0
        d = unit(d)
        side = unit(np.cross(d, V(0, 0, 1)) + V(0, 0, .001))
        z = np.cross(d, side)
        for i in range(n):
            o = (i - (n - 1) / 2)
            a = w + z * o * .15 * sc
            b = a + (d + z * o * .22 + side * .10) * .34 * sc
            c = b + unit(d * .9 + z * o * .10 - side * .75) * .34 * sc
            e = c + unit(d * .35 - side * 1.0) * .26 * sc
            out = union(out, cone(p, a, b, .085 * sc, .07 * sc), cone(p, b, c, .07 * sc, .05 * sc), cone(p, c, e, .05 * sc, .012), k=.03)
        t = w - side * .06
        m = t + unit(d * .4 - side * .9 - z * .5) * .32 * sc
        return union(out, cone(p, t, m, .08 * sc, .06 * sc), cone(p, m, m + unit(d - side * .2) * .26 * sc, .06 * sc, .012), k=.03)

    def body(p):
        d = union(cone(p, pel, chest, .56, .86), ball(p, chest + V(.22, .28, 0), .80), cone(p, pel - V(0, .2, .35), pel + V(0, -.2, .35), .42), k=.4)
        for s, e, w, dr, sc in ((sN, eN, wN, V(-.25, -1, .05), 1.15), (sF, eF, wF, V(-.55, .75, .1), 1.05)):
            d = smin(d, ball(p, s, .47), .3)
            d = smin(d, cone(p, s, e, .36, .25), .22)
            d = smin(d, cone(p, e, w, .25, .30), .14)
            d = smin(d, ball(p, w, .25), .1)
            d = smin(d, fingers(p, w, dr, 4, sc), .06)
        for hz, s in ((.45, 1), (-.45, -1)):
            h, k, a = V(.2, 1.85, hz), V(-.18 + .3 * (s < 0), 1.05, hz * 1.55), V(.10 + .45 * (s < 0), .22, hz * 1.7)
            d = smin(d, cone(p, h, k, .46, .34), .2)
            d = smin(d, cone(p, k, a, .33, .40), .14)
            for i in range(5):
                an = np.pi + (i - 2) * .75
                d = smin(d, cone(p, a - V(0, .05, 0), a + V(np.cos(an) * .75, -.24, np.sin(an) * .7), .22, .05), .12)
        d = smin(d, cone(p, chest + V(-.2, .35, .05), head, .42, .30), .2)
        d = d + bark(p)
        # 가슴의 갈라진 구멍
        q = p - core
        hole = egg(q @ Frame(core, core + V(.25, 1, 0), V(-1, 0, .8)).R.T, (.42, .46, .15)) + .10 * (noise(p, 4, 2) - .5)
        return smax(d, -hole, .05)

    K = 1.42

    def skull(p):
        """사슴을 닮은 짐승 두개골. x가 주둥이 쪽."""
        q = H(p) / K
        z = np.abs(q[..., 2])
        m = np.stack([q[..., 0], q[..., 1], z], -1)
        d = egg(q - V(-.05, .06, 0), (.30, .23, .22))
        f = np.stack([q[..., 0], q[..., 1] * .92, q[..., 2] * 1.25], -1)
        d = smin(d, cone(f, V(.12, .01, 0), V(.80, -.15, 0), .175, .078), .07)
        d = smin(d, cone(m, V(.06, .19, .15), V(.27, .11, .13), .05, .04), .04)
        d = smin(d, cone(m, V(.32, -.05, .12), V(-.14, -.08, .235), .04, .035), .03)
        d = smax(d, -egg(m - V(.135, .045, .20), (.115, .088, .125)), .015)
        d = smax(d, -egg(q - V(.70, -.055, 0), (.17, .060, .042)), .015)
        d = smax(d, -egg(m - V(.42, .0, .15), (.10, .022, .04)), .01)
        jaw = np.minimum(cone(m, V(-.06, -.16, .17), V(.12, -.33, .13), .06, .055), cone(m, V(.12, -.33, .13), V(.70, -.47, .03), .055, .036))
        d = np.minimum(d, jaw)
        for i in range(8):
            x = .27 + i * .062
            w = np.interp(x, [.2, .75], [.115, .052])
            y = np.interp(x, [.12, .8], [-.145, -.225])
            L = .06 + .075 * (i in (5, 6)) + .02 * (i % 2)
            d = np.minimum(d, cone(m, V(x, y + .02, w), V(x - .012, y - L, w), .021, .004))
            yj = np.interp(x, [.12, .7], [-.33, -.47])
            d = np.minimum(d, cone(m, V(x, yj + .03, np.interp(x, [.12, .7], [.13, .035])), V(x, yj + .085 + .03 * (i % 3 == 0), np.interp(x, [.12, .7], [.12, .035])), .017, .004))
        fissure = ridge(q * V(.6, 1, 1) + 4, 5.5, 2)
        return (d + .016 * np.clip((fissure - .90) * 12, 0, 1) + .012 * (noise(q, 16, 2) - .5)) * K

    def ember(p):
        q = H(p) / K
        m = np.stack([q[..., 0], q[..., 1], np.abs(q[..., 2])], -1)
        d = np.minimum(ball(m, V(.115, .045, .125), .046), egg(q - V(.10, -.19, 0), (.20, .05, .08)))
        return np.minimum(d * K, egg((p - core - V(.14, 0, -.10)), (.26, .36, .24)) + .06 * noise(p, 7, 2))

    horns, antlers = [], []
    for s in (-1, 1):
        beam = spline([H.out(V(*o) * K) for o in ((-.10, .20, s * .11), (-.26, .46, s * .26), (-.30, .82, s * .52), (-.10, 1.16, s * .66), (.12, 1.42, s * .58))], 90)
        antlers.append(tube(beam, np.linspace(.095, .020, 90), 16, .22, 2.0, seed=s))
        for t, o, L in ((.10, (.55, .55, s * .1), .50), (.36, (.55, .8, s * .05), .62), (.55, (-.55, .75, s * .5), .52), (.72, (.75, .55, s * .2), .46), (.84, (-.35, .9, s * .4), .36)):
            a = beam[int(t * 89)]
            d = unit(H.R.T @ np.array(o, float)).astype(float)
            tine = spline([a, a + d * L * .5 + rng.normal(0, .02, 3), a + d * L + np.array([0, .13, 0])], 26)
            antlers.append(tube(tine, np.linspace(.052, .008, 26), 10, .2, 2.0, seed=t))

    def vine(a, b, r, turns, phase, w, out, sag=0.0):
        """팔다리를 휘감는 뿌리."""
        f = Frame(a, b, (0, 0, 1))
        t = np.linspace(0, 1, 70)
        an = phase + turns * 2 * np.pi * t + .5 * np.sin(t * 7 + phase)
        rr = np.interp(t, np.linspace(0, 1, len(r)), r) * (1 + .06 * np.sin(t * 11 + phase * 3))
        pts = f.out(np.stack([np.cos(an) * rr, t * f.L, np.sin(an) * rr], -1))
        out.append(tube(pts, w * (.55 + .6 * np.sin(np.pi * np.clip(t * .9 + .1, 0, 1))), 10, .25, 2.0, seed=phase))
    for a, b, r in ((sN, eN, (.46, .37, .28)), (eN, wN, (.27, .28, .30)), (sF, eF, (.44, .36, .28)), (eF, wF, (.27, .28, .29)), (V(.2, 1.9, .45), V(-.18, 1.05, .70), (.50, .42, .37)), (V(-.18, 1.05, .70), V(.10, .15, .77), (.36, .37, .46)),
                    (V(.2, 1.9, -.45), V(.12, 1.05, -.70), (.50, .42, .37)), (V(.12, 1.05, -.70), V(.55, .15, -.77), (.36, .37, .46)), (V(.25, 1.7, 0), V(-.2, 3.7, .05), (.62, .66, .90))):
        for i in range(7):
            vine(a, b, r, rng.uniform(-.7, .7), i * .9 + rng.random(), rng.uniform(.035, .085), horns)
    # 허리에서 늘어진 뿌리
    for i in range(46):
        an = rng.uniform(0, 2 * np.pi)
        p = V(.22 + .60 * np.cos(an), rng.uniform(1.75, 2.25), .66 * np.sin(an))
        L = rng.uniform(.6, 1.5)
        o = np.array([np.cos(an), 0, np.sin(an)])
        pts = spline([p + [0, .35, 0] - o * .12, p, p + o * .10 + [rng.normal(0, .06), -L * .5, rng.normal(0, .06)], p + o * .06 + [rng.normal(0, .14), -L, rng.normal(0, .1)]], 34)
        horns.append(tube(pts, np.linspace(.065, .006, 34) * rng.uniform(.5, 1.1), 8, .25, 2.0, seed=i))
    for i in range(12):
        a = chest + V(rng.uniform(.0, .8), rng.uniform(.5, 1.0), rng.uniform(-.9, .9))
        branch(rng, a, (rng.uniform(.2, 1), rng.uniform(.4, 1), rng.uniform(-.5, .5)), rng.uniform(.7, 1.7), rng.uniform(.05, .1), 2, horns, .3, .04)
    moss = []
    for i in range(520):
        k = i % 4
        t = rng.random()
        a = [sN + (eN - sN) * t, sF + (eF - sF) * t, chest + V(rng.uniform(-.5, .9), rng.uniform(.0, .6), rng.uniform(-.8, .9)), eN + (wN - eN) * t][k]
        o = unit(V(rng.normal(), -.3, rng.normal())) * [.30, .27, .55, .22][k]
        L = rng.uniform(.15, .75) * (.6 if k == 3 else 1)
        s = rng.normal(0, .035, 4)
        p = a + o
        moss.append(tube(spline([p, p + [s[0], -L * .4, s[1]], p + [s[2], -L, s[3]]], 7), np.linspace(.014, .002, 7), 4))
    lo, hi = V(-3.0, -.15, -2.2), V(1.8, 6.6, 2.4)
    return {"bark__body": (body, lo, hi, .022, .12), "skull__head": (skull, lo, hi, .010, .1), "antler__head": join(antlers), "ember__core": (ember, lo, hi, .02), "bark__horns": join(horns), "moss__hang": join(moss)}


def wolf():
    """왼쪽으로 달려드는 늑대."""
    J = dict(ch=V(-.42, .80, 0), hp=V(.42, .82, 0), nk=V(-.70, .98, 0), hd=V(-.93, 1.02, .02))
    H = Frame(J["hd"], J["hd"] + V(.10, 1, 0), V(-1, -.14, .28))
    legs = [((-.45, .72, .13), (-.62, .46, .15), (-.92, .30, .15), (-1.08, .20, .15), .085), ((-.42, .70, -.13), (-.50, .42, -.15), (-.70, .16, -.15), (-.82, .06, -.15), .085),
            ((.44, .78, .13), (.36, .48, .16), (.66, .30, .16), (.74, .05, .16), .115), ((.48, .78, -.13), (.58, .46, -.15), (.90, .34, -.15), (1.02, .10, -.15), .115)]

    def body(p):
        d = union(egg(p - J["ch"], (.34, .25, .19)), egg(p - J["hp"] - V(0, .0, 0), (.27, .20, .16)), cone(p, J["ch"] + V(0, .06, 0), J["hp"] + V(0, .06, 0), .17, .14), cone(p, J["ch"] + V(-.05, .10, 0), J["nk"], .20, .15), k=.12)
        for h, k, a, f, r in legs:
            d = smin(d, cone(p, h, k, r, r * .55), .07)
            d = smin(d, cone(p, k, a, r * .52, .030), .03)
            d = smin(d, cone(p, a, f, .032, .042), .02)
        q = H(p)
        d = smin(d, egg(q - V(-.03, 0, 0), (.15, .115, .11)), .06)
        d = smin(d, cone(q, V(.06, -.005, 0), V(.235, -.035, 0), .068, .038), .04)
        d = smin(d, cone(q, V(.02, -.085, 0), V(.17, -.145, 0), .042, .022), .025)
        for s in (-1, 1):
            d = smin(d, cone(q, V(-.07, .08, s * .06), V(-.16, .24, s * .085), .048, .005), .02)
            d = smax(d, -ball(q, V(.075, .038, s * .078), .021), .01)
        fur = ridge(p * V(.5, 1, 1) + noise(p, 3)[..., None] * .6, 16, 2) - .6
        return d - .030 * fur

    rng = np.random.default_rng(2)
    fur = []
    for i in range(2600):
        t = rng.random()
        sp = spline([J["hd"] + V(.06, .1, 0), J["nk"], J["ch"], V(0, .84, 0), J["hp"], V(.70, .84, 0)], 50)
        c = sp[int(t * 49)]
        a = rng.uniform(-1.2, 4.3)
        r = np.interp(t, [0, .2, .4, .6, .85, 1], [.09, .15, .21, .15, .15, .06])
        o = np.array([0, np.sin(a), np.cos(a)]) * r * [1, 1.05, .85]
        L = np.interp(t, [0, .25, .5, 1], [.13, .27, .15, .13]) * rng.uniform(.6, 1.2)
        d = unit(o * 2.0 / r * .25 + [.85, -.12, 0] + rng.normal(0, .12, 3))
        p = c + o * .93
        fur.append(tube(spline([p, p + d * L * .5, p + d * L + [0, -.03, 0]], 5), [.011, .009, .006, .003, .0008], 3))
    for i in range(900):
        t = rng.random()
        sp = spline([V(.62, .88, 0), V(.86, .96, .02), V(1.10, 1.06, .0), V(1.34, 1.08, .02)], 40)
        c = sp[int(t * 39)]
        o = rng.normal(0, 1, 3) * .035 * np.sin(np.pi * min(t + .25, 1))
        p = c + o
        d = unit(np.array([.9, .18, 0]) + o * 9)
        L = rng.uniform(.10, .22)
        fur.append(tube(spline([p, p + d * L * .5, p + d * L], 5), [.013, .011, .008, .004, .001], 3))
    eye = lambda p: np.minimum(ball(H(p), V(.075, .035, .068), .017), ball(H(p), V(.075, .035, -.068), .017))
    teeth = join([tube(np.array([H.out(V(x, -.045 - .055 * u, z)), H.out(V(x + .004, -.045 - .055 * u + (.035 if u else -.035), z))]), [.008, .0008], 5) for u in (0, 1) for x in (.09, .125, .16, .20) for z in (-.028, .028)])
    b = (V(-1.35, -.02, -.4), V(1.3, 1.4, .4))
    return {"fur__body": (body, *b, .009), "fur__hair": join(fur), "beast__eyes": (eye, *b, .004), "bone__teeth": teeth}


def gothic(p, cx, w, spring):
    """뾰족 아치 구멍: 안쪽이 음수."""
    x, y = np.abs(p[..., 0] - cx), p[..., 1]
    top = np.hypot(x + w * .75, np.maximum(y - spring, 0)) - w * 1.75
    return np.where(y > spring, top, x - w)


def ruin():
    def wall(p):
        broken = p[..., 1] - (7.2 - .52 * np.abs(p[..., 0] + 1.2) ** 1.35 + 2.4 * (noise(p * V(1, .6, 0), .9, 3) - .5))
        d = np.maximum(np.abs(p[..., 2]) - .42, np.abs(p[..., 0]) - 5.2)
        d = np.maximum(d, broken * .5)
        d = np.maximum(d, -gothic(p, 0, 1.35, 3.0))
        for c in (-3.45, 3.45):
            d = np.maximum(d, -gothic(p, c, .72, 2.5))
        # 돌 쌓은 줄눈
        row = np.floor(p[..., 1] / .42)
        jx = np.abs(((p[..., 0] + (row % 2) * .42) / .84) % 1 - .5) * .84
        jy = np.abs((p[..., 1] / .42) % 1 - .5) * .42
        joint = np.minimum(.42 - jx, .21 - jy)
        d = d + .035 * np.exp(-(joint / .022) ** 2)
        for c, w, s in ((0, 1.35, 3.0), (-3.45, .72, 2.5), (3.45, .72, 2.5)):
            for k, (o, t) in enumerate(((.10, .10), (.30, .07))):
                rib = np.hypot(gothic(p, c, w, s) - o, np.abs(p[..., 2]) - .42) - t
                d = np.minimum(d, np.maximum(rib, broken * .5))
        for c in (-5.2, -2.1, 2.1, 5.2):
            col = np.maximum(np.hypot(p[..., 0] - c, p[..., 2] - .38) - .30 - .05 * np.cos(np.arctan2(p[..., 2] - .38, p[..., 0] - c) * 8), np.maximum(broken * .5, p[..., 1] - 6.4))
            cap = np.maximum(np.hypot(p[..., 0] - c, p[..., 2] - .38) - .42, np.minimum(np.abs(p[..., 1] - .2) - .25, np.abs(p[..., 1] - 3.05) - .12))
            d = np.minimum(d, np.minimum(col, np.maximum(cap, broken * .5)))
        return d + .05 * (noise(p, 2.5, 3) - .5) + .018 * (noise(p, 14, 2) - .5)
    return {"stone__ruin": (wall, V(-5.9, -.3, -1.0), V(5.9, 8.6, 1.1), .035, .1)}


def cathedral():
    def shape(p):
        def spire(cx, cz, w, h, t):
            q = p - V(cx, 0, cz)
            b = np.maximum(np.maximum(np.abs(q[..., 0]), np.abs(q[..., 2])) - w, q[..., 1] - h)
            r = np.maximum((np.maximum(np.abs(q[..., 0]), np.abs(q[..., 2])) - w * 1.05 * (1 - (q[..., 1] - h) / t)) * .9, h - q[..., 1])
            g = np.maximum(gothic(p, cx, w * .28, h * .72), np.abs(p[..., 1] - h * .74) - h * .17)
            return np.maximum(np.minimum(b, np.maximum(r, q[..., 1] - h - t)), -g)
        d = np.minimum(spire(-4, 0, 1.7, 15, 11), spire(4, 0, 1.7, 12.5, 8))
        for x, h, t in ((-6.2, 9, 5), (6.2, 8, 5), (-1.9, 12, 3.6), (1.9, 12, 3.6), (9.5, 6, 5), (-9.5, 6.5, 4)):
            d = np.minimum(d, spire(x, 0, .42, h, t))
        nave = np.maximum(np.maximum(np.abs(p[..., 0]) - 3.5, np.abs(p[..., 2]) - 1.5), p[..., 1] - 13.5 + np.abs(p[..., 0]) * 1.25)
        rose = np.hypot(p[..., 0], p[..., 1] - 8.4) - 1.35
        rose = np.maximum(rose, -np.abs(np.sin(np.arctan2(p[..., 1] - 8.4, p[..., 0]) * 4)) * .5 + .08)
        nave = np.maximum(np.maximum(nave, -rose), -gothic(p, 0, 1.0, 2.6))
        side = np.maximum(np.maximum(np.abs(p[..., 0]) - 11, np.abs(p[..., 2]) - 1.2), p[..., 1] - 6.4 + np.abs(np.abs(p[..., 0]) - 6) * .35)
        for c in (-8, 8, -6.9, 6.9, -9.1, 9.1):
            side = np.maximum(side, -gothic(p, c, .3, 3.2))
        return np.minimum(d, np.minimum(nave, side)) + .1 * (noise(p, 1.5, 2) - .5)
    return {"stone__far": (shape, V(-12, -.5, -2.4), V(12, 27, 2.4), .11, .3)}


def ground():
    rng = np.random.default_rng(1)
    out = {}
    # 가까운 길: 젖은 포석
    xs, zs = np.arange(-9, 9.5, .017), np.arange(-3.2, 4.2, .017)
    X, Z = np.meshgrid(xs, zs, indexing="ij")
    g = np.stack(np.meshgrid(np.arange(-9.4, 9.9, .40), np.arange(-3.6, 4.6, .30), indexing="ij"), -1)
    g[:, ::2, 0] += .20
    g = g.reshape(-1, 2) + rng.normal(0, .055, (g.size // 2, 2))
    d, idx = cKDTree(g).query(np.stack([X, Z], -1).reshape(-1, 2) + (noise(np.stack([X, Z, X * 0], -1).reshape(-1, 3), 6, 2)[:, None] - .5) * .09, k=2)
    edge = (d[:, 1] - d[:, 0]).reshape(X.shape)
    tilt = rng.random(len(g))[idx[:, 0]].reshape(X.shape)
    P = np.stack([X, X * 0, Z], -1)
    path = np.clip(1.35 - np.abs(Z - .15 - .25 * np.sin(X * .5)) / 1.05, 0, 1) * np.clip(1.6 * noise(P, 1.1, 2) + .15, 0, 1)
    lost = rng.random(len(g))[idx[:, 0]].reshape(X.shape) < .16
    path = np.where(lost, path * .1, path)
    stone = np.clip(edge / .055, 0, 1) ** .5 * path
    base = .10 * (noise(P, .7, 3) - .5) + .05 * (noise(P, 4, 3) - .5) + .10 * np.clip(np.abs(Z) - 1.4, 0, 3) * noise(P, .5)
    Y = base * (1 - .75 * path) + stone * (.045 + .035 * tilt) + .010 * noise(P, 22, 2) * stone - .02
    c = np.zeros((*X.shape, 4))
    mud = np.array([.055, .050, .045]) * (.6 + .9 * noise(P, 7, 3)[..., None])
    rock = np.array([.17, .18, .195]) * (.55 + .55 * tilt[..., None] + .35 * noise(P, 18, 3)[..., None])
    moss = np.array([.06, .095, .05]) * (.6 + .8 * noise(P, 25, 2)[..., None])
    k = np.clip(stone * 1.3, 0, 1)[..., None]
    c[..., :3] = mud * (1 - k) + rock * k
    mk = np.clip((noise(P, 1.9, 3) - .50) * 5, 0, 1)[..., None] * (1 - .55 * k)
    c[..., :3] = c[..., :3] * (1 - mk) + moss * mk
    # 알파: 젖은 정도
    c[..., 3] = np.clip((.52 - noise(P + 9, .9, 2)) * 5 + (1 - k[..., 0]) * .35, 0, 1) * (1 - .8 * mk[..., 0])
    m = trimesh.Trimesh(np.stack([X, Y, Z], -1).reshape(-1, 3), grid_faces(len(xs), len(zs))[:, ::-1], process=False)
    if m.face_normals[:, 1].mean() < 0:
        m.invert()
    m.visual.vertex_colors = np.uint8(np.clip(c.reshape(-1, 4), 0, 1) * 255)
    out["ground__path"] = m
    xs, zs = np.arange(-26, 26, .16), np.arange(-40, 11, .16)
    X, Z = np.meshgrid(xs, zs, indexing="ij")
    P = np.stack([X, X * 0, Z], -1)
    inside = (np.abs(X) < 8.8) & (Z > -3.0) & (Z < 4.0)
    Y = .10 * (noise(P, .7, 3) - .5) + .10 * np.clip(np.abs(Z) - 1.4, 0, 3) * noise(P, .5) + .5 * np.clip((-Z - 5) / 20, 0, 1) * noise(P, .25, 2) - .3 * inside - .02
    c = np.ones((*X.shape, 4))
    c[..., :3] = np.array([.05, .058, .045]) * (.6 + .9 * noise(P, 3, 3)[..., None])
    c[..., 3] = np.clip((.5 - noise(P + 9, .9, 2)) * 4, 0, 1)
    m = trimesh.Trimesh(np.stack([X, Y, Z], -1).reshape(-1, 3), grid_faces(len(xs), len(zs)), process=False)
    if m.face_normals[:, 1].mean() < 0:
        m.invert()
    m.visual.vertex_colors = np.uint8(np.clip(c.reshape(-1, 4), 0, 1) * 255)
    out["ground__far"] = m

    def blades(n, xr, zr, h, w, dens, seed):
        r = np.random.default_rng(seed)
        x, z = r.uniform(*xr, n), r.uniform(*zr, n)
        p = np.stack([x, x * 0, z], -1).astype(np.float32)
        keep = r.random(n) < np.clip((noise(p, 1.6, 2) - .40) * 4, 0, 1) * dens(x, z)
        x, z, p = x[keep], z[keep], p[keep]
        n = len(x)
        H = h * r.uniform(.45, 1.25, n) * (.6 + .8 * noise(p, 1.6, 2))
        a, b = r.uniform(0, 6.28, n), r.normal(.35, .25, n)
        side = np.stack([np.cos(a), a * 0, np.sin(a)], -1)
        bend = np.stack([np.ones(n) * b, a * 0, r.normal(0, .3, n)], -1)
        base = np.stack([x, .10 * (noise(p, .7, 3) - .5) + .10 * np.clip(np.abs(z) - 1.4, 0, 3) * noise(p, .5) - .03, z], -1)
        vs = []
        for t, k in ((0, 1), (.4, .8), (.75, .5), (1, .04)):
            c = base + np.stack([a * 0, H * t * (1 - .2 * t), a * 0], -1) + bend * (H * t ** 2)[:, None] * .8
            vs += [c - side * w * k, c + side * w * k]
        v = np.stack(vs, 1).reshape(-1, 3)
        f = np.concatenate([[[2 * i, 2 * i + 1, 2 * i + 2], [2 * i + 1, 2 * i + 3, 2 * i + 2]] for i in range(3)])
        return trimesh.Trimesh(v, (f[None] + np.arange(n)[:, None, None] * 8).reshape(-1, 3), process=False)
    out["grass__path"] = blades(150000, (-9, 9), (-4, 3.6), .20, .006, lambda x, z: np.clip((np.abs(z - .15) - .75) * 1.1, .05, 1), 1)
    out["grass__far"] = blades(90000, (-16, 16), (-16, -4), .42, .012, lambda x, z: 1.0, 2)
    out["grass__front"] = blades(5200, (-7, 7), (4.7, 6.4), .55, .012, lambda x, z: np.clip((np.abs(x) - 1.2) * .5, .15, 1), 3)
    rocks = []
    for i in range(46):
        s = rng.uniform(.06, .26)
        z = rng.choice([rng.uniform(-3.5, -1.2), rng.uniform(1.5, 3.2)])
        o = V(rng.uniform(-8, 8), 0, z)
        rocks.append(solid(lambda p, s=s, o=o, i=i: egg(p - o, (s * 1.3, s * .7, s)) + s * .7 * (noise(p + i, 2.2 / s * .4, 3) - .5), o - 1.7 * s, o + 1.7 * s, s / 14))
    out["stone__rocks"] = join(rocks)
    return out


if __name__ == "__main__":
    out = Path(sys.argv[1])
    for name in sys.argv[2:]:
        parts = tree(int(name[4:])) if name.startswith("tree") else globals()[name]()
        export(out / f"{name}.glb", parts)
