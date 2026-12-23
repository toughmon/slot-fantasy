"""기사, 궁수, 마법사 모델. 앞은 +x, 카메라는 +z 쪽."""
import sys
from pathlib import Path

import numpy as np

from shapes import *

LO, HI = V(-1.0, -0.05, -0.8), V(1.1, 2.3, 0.8)


def hand(p, c, axis, out):
    """무기를 쥔 건틀릿."""
    f = Frame(c, c + unit(axis) * 0.1, out)
    q = f(p)
    body = box(q, (0.043, 0.05, 0.036), 0.02)
    return body + 0.005 * np.cos(q[..., 1] / 0.025 * 2 * np.pi) * (q[..., 0] > -0.02)


def greatsword():
    blade_y = 1.22

    def blade(p):
        t = np.clip((p[..., 1]) / blade_y, 0, 1)
        w = 0.046 - 0.014 * t - 0.03 * np.clip((t - 0.9) / 0.1, 0, 1) ** 1.6
        d = np.abs(p[..., 0]) / w + np.abs(p[..., 2]) / 0.012 - 1
        fuller = np.hypot(p[..., 0], np.abs(p[..., 2]) - 0.015) - 0.011
        d = np.maximum(d * 0.0115, np.maximum(-p[..., 1], p[..., 1] - blade_y))
        d = np.maximum(d, -np.where(t < 0.62, fuller, 1))
        chip = noise(p, 38) * 0.004 * (np.abs(p[..., 0]) > w * 0.7)
        return d + np.maximum(chip - 0.0026, 0)

    def guard(p):
        x = np.abs(p[..., 0])
        q = np.stack([p[..., 0], p[..., 1] + 0.012 - 0.35 * x ** 2 * 3, p[..., 2]], -1)
        d = box(q, (0.17, 0.017 - 0.0, 0.02), 0.008) + 0.03 * np.clip(x - 0.05, 0, 1) * 0.3
        tips = np.minimum(ball(p, V(0.172, 0.022, 0), 0.026), ball(p, V(-0.172, 0.022, 0), 0.026))
        core = egg(p - V(0, -0.005, 0), (0.05, 0.045, 0.032))
        pommel = smin(egg(p - V(0, -0.36, 0), (0.036, 0.036, 0.024)), cone(p, V(0, -0.33, 0), V(0, -0.31, 0), 0.02), 0.02)
        return union(d, tips, core, pommel, k=0.012)

    def grip(p):
        tw = np.arctan2(p[..., 2], p[..., 0])
        return cone(p, V(0, -0.03, 0), V(0, -0.33, 0), 0.0185, 0.016) + 0.0022 * np.sin(p[..., 1] * 260 + tw)

    def gem(p):
        return egg(p - V(0, -0.005, 0), (0.02, 0.026, 0.038))

    b = (V(-0.24, -0.42, -0.06), V(0.24, 1.26, 0.06))
    return {"blade__sword": (blade, *b, 0.0032), "gold__guard": (guard, *b, 0.004), "leather__grip": (grip, *b, 0.0035), "gem__sword": (gem, *b, 0.004)}


def knight():
    hL, kL, aL, tL = V(.05, .87, -.12), V(.45, .68, -.17), V(.50, .12, -.18), V(.72, .045, -.19)
    hR, kR, aR, tR = V(-.05, .86, .12), V(-.17, .47, .19), V(-.56, .20, .22), V(-.43, .035, .24)
    pel, neck, head = V(0, .90, 0), V(.17, 1.47, 0), V(.245, 1.655, .012)
    sR, eR, wR = V(.13, 1.40, .235), V(.30, 1.20, .40), V(.58, 1.22, .24)
    sL, eL, wL = V(.19, 1.40, -.21), V(.42, 1.21, -.26), V(.66, 1.27, .02)
    T, H = Frame(pel, neck), Frame(head, head + V(-.10, 1, 0.0), (1, -.12, .28))
    blade_dir = unit(V(.88, .46, -.10))

    def mail(p):
        d = loft(T(p), [-.08, .1, .3, .52, .6], [.13, .115, .14, .11, .06], [.15, .135, .17, .17, .065])
        for a, b, r0, r1 in ((hL, kL, .088, .062), (hR, kR, .088, .062), (kL, aL, .056, .042), (kR, aR, .056, .042), (sR, eR, .06, .05), (sL, eL, .06, .05), (eR, wR, .046, .036), (eL, wL, .046, .036)):
            d = smin(d, cone(p, a, b, r0, r1), .03)
        return smin(d, cone(p, neck, head, .066), .03)

    def cuirass(p):
        q = T(p)
        keel = .016 * np.exp(-(q[..., 2] / .03) ** 2) * (q[..., 0] > 0)
        d = loft(q, [.15, .23, .38, .5, .575], [.128, .137, .178, .15, .098], [.15, .16, .205, .185, .115], [0, .003, .02, .01, 0], sq=2.3) - keel
        # 가슴의 새김 홈
        line = np.abs(np.abs(q[..., 2]) - (.055 + .5 * np.clip(q[..., 1] - .3, 0, 1)))
        d = d + .005 * np.exp(-(line / .0045) ** 2) * (q[..., 0] > 0) * (q[..., 1] > .26)
        gorget = loft(q, [.53, .575, .645], [.115, .088, .078], [.135, .098, .086]) + lames(q[..., 1], .04, .006)
        return np.minimum(d, gorget)

    def fauld(p):
        q = T(p)
        d = loft(q, [-.13, -.04, .08, .18], [.185, .165, .142, .13], [.215, .195, .168, .152], sq=2.2) + lames(-q[..., 1], .055, .012)
        inner = loft(q, [-.2, -.04, .08, .2], [.172, .150, .12, .1], [.2, .18, .15, .13], sq=2.2)
        return np.maximum(d, -inner)

    def tassets(p):
        d = 9.0
        for hip, knee, side in ((hR, kR, 1), (hL, kL, -1)):
            f = Frame(hip, knee, V(1, 0, side * .9))
            q = f(p) - V(.03, 0, 0)
            plate = loft(q, [-.03, .1, .2, .245], [.122, .118, .102, .07], [.12, .112, .09, .05]) + lames(q[..., 1], .062, .009)
            hollow = loft(q, [-.2, .1, .3], [.11, .102, .085], [.108, .098, .075])
            d = np.minimum(d, np.maximum(np.maximum(plate, -hollow), .028 - q[..., 0]))
        return d

    def legs(p):
        d = 9.0
        for h, k, a, t, s in ((hL, kL, aL, tL, -1), (hR, kR, aR, tR, 1)):
            q = Frame(h, k)(p)
            L = Frame(h, k).L
            d = np.minimum(d, loft(q, [.1 * L, .4 * L, .86 * L], [.1, .096, .076], [.098, .092, .073]))
            f = Frame(k, a, V(1, .1, 0))
            q, L = f(p), f.L
            g = loft(q, [.1 * L, .32 * L, .66 * L, .94 * L], [.068, .076, .056, .066], [.066, .072, .054, .062], [-.004, -.012, -.004, 0]) - .012 * np.exp(-(q[..., 2] / .014) ** 2) * (q[..., 0] > 0)
            d = np.minimum(d, g)
            # 무릎받이
            q = (p - k) @ Frame(h, a, V(1, 0, 0)).R.T
            cop = egg(q - V(.012, 0, 0), (.09, .082, .08)) - .012 * np.exp(-(q[..., 1] / .012) ** 2) * (q[..., 0] > 0)
            wing = egg(q - V(-.0, 0, s * .072), (.07, .075, .02))
            d = union(d, cop, wing, k=.004)
            # 철신
            f = Frame(a - unit(t - a) * .05, t, V(0, 1, 0))
            q = f(p)
            L = f.L
            shoe = loft(q, [0, .4 * L, .8 * L, L + .05], [.06, .058, .04, .014], [.05, .056, .05, .02], [.0, -.008, -.012, -.018]) + lames(-q[..., 1], .042, .007)
            d = np.minimum(d, np.minimum(shoe, cone(p, a + V(0, .05, 0), a, .058, .055)))
        return d

    def arms(p):
        d = 9.0
        for s, e, w, z in ((sR, eR, wR, 1), (sL, eL, wL, -1)):
            f = Frame(s, e, V(1, 0, z))
            q, L = f(p), f.L
            d = np.minimum(d, loft(q, [.3 * L, .6 * L, .85 * L], [.066, .066, .058], [.066, .066, .058]))
            f = Frame(e, w, V(0, 1, z))
            q, L = f(p), f.L
            d = np.minimum(d, loft(q, [.1 * L, .35 * L, .75 * L, 1.0 * L], [.06, .062, .047, .062], [.058, .06, .045, .06]))
            q = (p - e) @ Frame(s, w, V(1, 0, z)).R.T
            d = union(d, egg(q, (.07, .074, .07)), egg(q - V(0, 0, z * .05), (.055, .06, .025)), k=.004)
        d = np.minimum(d, hand(p, wR, blade_dir, V(.2, .2, 1)))
        return np.minimum(d, hand(p, wL, blade_dir, V(.2, .4, -1)))

    def pauldrons(p):
        d = 9.0
        for s, e, z in ((sR, eR, 1), (sL, eL, -1)):
            f = Frame(s + V(-.01, .05, -z * .035), e + V(-.02, 0, z * .1), V(1, 0, 0))
            q = f(p)
            for i in range(4):
                c = V(0, .045 + i * .042, 0)
                r = .128 - i * .009
                shell = np.abs(egg(q - c, (r, .098, r)) + .006) - .006
                d = np.minimum(d, np.maximum(shell, q[..., 1] - c[1] - .028))
            # 목을 지키는 깃
            fin = np.maximum(np.abs(np.hypot(q[..., 0], q[..., 2]) - .112) - .006, np.abs(q[..., 1] + .055) - .045)
            d = np.minimum(d, np.maximum(fin, -(q[..., 2] * -z) + .035))
        return d

    def helm_shape(q):
        skull = egg(q - V(-.012, .028, 0), (.128, .142, .108))
        snout = cone(q, V(.02, -.012, 0), V(.165, -.048, 0), .098, .022)
        jaw = loft(q, [-.17, -.1, .0], [.092, .1, .1], [.088, .092, .098], [-.02, 0, 0])
        d = union(skull, snout, jaw, k=.035)
        return d - .013 * np.exp(-(q[..., 2] / .009) ** 2) * (q[..., 1] > .0)

    def helm(p):
        q = H(p)
        d = helm_shape(q)
        slit = box(q - V(.13, .026 , 0), (.11, .0085, .082), .003)
        d = np.maximum(d, -slit)
        for i in range(4):
            for j in range(3):
                c = V(.085 + i * .021, -.045 - j * .019 + i * .003, .06)
                hole = np.hypot(q[..., 0] - c[0], q[..., 1] - c[1]) - .0048
                d = np.maximum(d, -np.where(q[..., 2] > .01, hole, 1))
        seam = np.abs(q[..., 0] - .012 + .25 * q[..., 1])
        return d + .004 * np.exp(-(seam / .004) ** 2) * (q[..., 1] < .1)

    def helm_dark(p):
        return helm_shape(H(p)) + .02

    def trims(p):
        q = H(p)
        band = np.maximum(helm_shape(q) - .005, np.maximum(np.abs(q[..., 1] - .047) - .008, .03 - q[..., 0]))
        rivet = ball(np.abs(q * V(1, 1, 1)) , V(.01, .03, .108), .012)
        t = T(p)
        belt = loft(t, [.115, .16], [.152, .148], [.176, .172], sq=2.2)
        buckle = box(t - V(.152, .138, 0), (.014, .034, .036), .006)
        edge = np.maximum(np.abs(cuirass(p)) - .006, np.abs(t[..., 1] - .235 - .3 * np.abs(t[..., 2])) - .006)
        d = union(band, rivet, buckle, edge)
        for s, e, z in ((sR, eR, 1), (sL, eL, -1)):
            f = Frame(s + V(-.01, .05, -z * .035), e + V(-.02, 0, z * .1), V(1, 0, 0))
            u = f(p)
            r = .128 - .027
            c = V(0, .045 + 3 * .042, 0)
            d = np.minimum(d, np.maximum(np.abs(egg(u - c, (r, .098, r)) + .003) - .008, np.abs(u[..., 1] - c[1] - .024) - .007))
        return d, belt

    def cape(u, v):
        a = (u - .5) * 2
        # 어깨를 감싸고 뒤로 휘날린다.
        line = spline([[.10, 1.50, 0], [-.06, 1.44, 0], [-.34, 1.26, 0], [-.74, 1.14, 0], [-1.16, 1.12, 0], [-1.55, 1.24, 0]], 400)
        c = line[(v * 399).astype(int)]
        w0, w1 = V(0, 0, 1), unit(V(-.30, -.78, .50))
        k = np.clip(v / .55, 0, 1)[..., None] ** 1.2
        wdir = unit(w0 * (1 - k) + w1 * k)
        width = .23 + .50 * v ** .8
        p = c + wdir * (a * width)[..., None]
        p[..., 0] += .10 * (1 - np.abs(a)) * -1 * (1 - v) + .05 * a ** 2 * (1 - v)
        fold = np.sin(a * 7.5 + v * 5.5 + 1.2 * np.sin(v * 6)) * .055 + np.sin(a * 15 - v * 8 + 1) * .022 + (noise(np.stack([a * 2, v * 3, a * 0], -1), 1.6, 3) - .5) * .12
        n = np.cross(wdir, V(-1, 0, 0))
        amp = np.clip(v * 2.2, .12, 1)
        p = p + n * (fold * amp)[..., None]
        p[..., 1] += .05 * np.sin(v * 9 + a * 1.5) * v
        return p

    def torn(u, v):
        n = noise(np.stack([u * 9, v * 2.0, u * 0], -1), 1.7, 3)
        holes = noise(np.stack([u * 14, v * 9, u * 0 + 5], -1), 1.0, 2)
        return (v < .72 + .42 * n) & ~((v > .45) & (holes > .78 - .1 * v))

    def tabard(u, v):
        a = (u - .5) * 2
        x = .165 + .03 * v + .035 * np.sin(v * 5 + a) * v - .10 * v ** 2
        base = np.stack([x - .05 * a ** 2, .06 - v * .52 * np.ones_like(a), a * (.085 + .03 * v)], -1)
        base[..., 0] += .016 * np.sin(a * 6 + v * 3) * v
        return T.out(base.astype(np.float32))

    plume = []
    rng = np.random.default_rng(3)
    for i in range(170):
        s = rng.normal(0, 1, 6)
        root = H.out(V(-.03 - .05 * rng.random(), .165, .008 * s[0]))
        d = rng.random()
        path = spline([root, root + [-.05 + .02 * s[1], .07 + .025 * s[2], .012 * s[3]], root + [-.2 + .03 * s[1], .06 + .05 * s[2], .03 * s[3]], root + [-.38 - .12 * d, -.03 + .06 * s[2], .05 * s[3] + .03 * s[4]]], 14)
        plume.append(tube(path, np.linspace(.0075, .0012, 14), 5))

    sw = Frame(wR - blade_dir * -.06 + unit(wL - wR) * .0, wR + blade_dir * 1.0, V(-.46, .88, .25))
    b = (LO, HI)
    parts = {
        "mail__under": (mail, *b, .009), "steel__cuirass": (cuirass, *b, .006), "steel__fauld": (fauld, *b, .006), "steel__tassets": (tassets, *b, .006),
        "steel__legs": (legs, *b, .006), "steel__arms": (arms, *b, .006), "steel__pauldrons": (pauldrons, *b, .005), "steel__helm": (helm, *b, .0045),
        "void__helm": (helm_dark, *b, .008), "gold__trim": (lambda p: trims(p)[0], *b, .005), "leather__belt": (lambda p: trims(p)[1], *b, .006),
        "red__cape": sheet(cape, 420, 260, torn), "red__plume": join(plume), "red__tabard": sheet(tabard, 120, 50, lambda u, v: v < .8 + .35 * noise(np.stack([u * 7, v, u * 0], -1), 1.6, 2)),
    }
    for k, p in greatsword().items():
        parts[k] = (*p, sw)
    return parts


def folds(q, n, amp, seed=0.0):
    a = np.arctan2(q[..., 2], q[..., 0])
    y = q[..., 1]
    w = a + .25 * np.sin(y * 3 + seed) + .12 * np.sin(y * 7 + a * 2)
    return amp * (np.sin(w * n + seed) * .6 + np.sin(w * (n * 1.7) + 2 * seed + y * 2) * .4)


def face(q):
    """그늘 속 얼굴. x가 앞."""
    d = egg(q, (.092, .118, .078))
    d = smin(d, egg(q - V(.03, -.05, 0), (.058, .066, .054)), .03)
    d = smin(d, cone(q, V(.088, .012, 0), V(.108, -.022, 0), .009, .013), .014)
    d = smin(d, egg(q - V(.076, .03, 0), (.022, .012, .05)), .015)
    for s in (-1, 1):
        d = smax(d, -egg(q - V(.094, .008, s * .032), (.018, .011, .018)), .012)
    d = smax(d, -egg(q - V(.1, -.057, 0), (.02, .0028, .022)), .004)
    return smin(d, cone(q, V(-.012, -.06, 0), V(-.03, -.22, 0), .048), .02)


def archer():
    hL, kL, aL, tL = V(.09, .92, .0), V(.24, .52, .07), V(.36, .10, .03), V(.53, .04, .10)
    hR, kR, aR, tR = V(-.09, .92, .0), V(-.23, .52, .07), V(-.36, .10, -.02), V(-.32, .04, .16)
    pel, neck, head = V(-.01, .93, 0), V(-.02, 1.46, .0), V(.015, 1.625, .03)
    sL, eL, wL = V(.15, 1.415, .0), V(.42, 1.43, .03), V(.67, 1.455, .05)
    sR, eR, wR = V(-.18, 1.42, .0), V(-.45, 1.475, .0), V(-.135, 1.485, .115)
    T, H = Frame(pel, neck, V(.25, 0, 1)), Frame(head, head + V(-.08, 1, 0), V(1, -.03, .30))

    def body(p):
        d = loft(T(p), [-.08, .1, .22, .38, .5, .56], [.12, .1, .098, .118, .09, .05], [.15, .132, .125, .155, .16, .06])
        for a, b, r0, r1 in ((hL, kL, .083, .056), (hR, kR, .083, .056), (sL, eL, .052, .042), (sR, eR, .052, .042), (eL, wL, .042, .03), (eR, wR, .042, .03)):
            d = smin(d, cone(p, a, b, r0, r1), .03)
        return d + .004 * np.sin(p[..., 1] * 60 + 3 * np.sin(p[..., 0] * 20))

    def leather(p):
        q = T(p)
        d = loft(q, [.06, .2, .36, .47], [.118, .11, .132, .108], [.146, .138, .168, .165], sq=2.2)
        seam = np.abs(np.abs(q[..., 2]) - .06)
        d = d + .004 * np.exp(-(seam / .004) ** 2) + .003 * np.exp(-((q[..., 1] % .06 - .03) / .004) ** 2)
        for k, a, t in ((kL, aL, tL), (kR, aR, tR)):
            f = Frame(k, a)
            u, L = f(p), f.L
            boot = loft(u, [.02, .1, .35 * L, .7 * L, L + .02], [.078, .068, .068, .05, .052], [.076, .066, .065, .048, .05]) + .005 * np.sin(u[..., 1] * 75)
            f = Frame(a - unit(t - a) * .05, t, V(0, 1, 0))
            u = f(p)
            d = union(d, boot, loft(u, [0, .1, .19, .25], [.05, .046, .034, .02], [.045, .05, .045, .025], [0, -.01, -.015, -.02]), k=.006)
        for e, w in ((eL, wL), (eR, wR)):
            f = Frame(e, w)
            u, L = f(p), f.L
            d = np.minimum(d, loft(u, [.2 * L, .5 * L, .92 * L], [.05, .046, .04], [.05, .046, .04]) + .004 * np.sin(u[..., 1] * 110))
        strap = np.maximum(np.abs(loft(q, [.0, .2, .36, .5], [.125, .118, .14, .115], [.152, .145, .175, .172])) - .005, np.abs(q[..., 1] - .28 - q[..., 2] * .95) - .016)
        belt = loft(q, [.02, .065], [.13, .127], [.16, .157], sq=2.2)
        pouch = box(q - V(.11, -.02, -.1), (.035, .045, .045), .014)
        d = union(d, strap, belt, pouch)
        d = np.minimum(d, hand(p, wL, V(0, 1, 0), V(1, 0, .2)))
        return np.minimum(d, hand(p, wR, V(.2, 1, 0), V(1, 0, .4)) + .006)

    def plates(p):
        d = 9.0
        for s, e, z in ((sL, eL, 1), (sR, eR, -1)):
            f = Frame(s + V(0, .045, .02), e + V(0, -.12, .05), V(0, 0, 1))
            q = f(p)
            for i in range(3):
                c = V(0, .03 + i * .034, 0)
                r = .088 - i * .006
                d = np.minimum(d, np.maximum(np.abs(egg(q - c, (r, .07, r)) + .005) - .005, q[..., 1] - c[1] - .02))
        for k in (kL, kR):
            d = np.minimum(d, np.maximum(egg(p - k - V(0, 0, .02), (.066, .08, .07)), -(p[..., 2] - k[2] - .02)))
        return d

    def coat(p):
        q = T(p)
        y = q[..., 1]
        sw = np.stack([q[..., 0], y, q[..., 2] - .35 * np.clip(-y, 0, 1) ** 1.5 * -1], -1)
        d = loft(sw, [-.52, -.3, -.05, .06], [.27, .2, .14, .115], [.36, .27, .175, .148], r=.004) + folds(sw, 9, .028, 1.0) * np.clip(-y * 3, 0, 1)
        d = np.abs(d + .008) - .007
        slit = np.abs(np.arctan2(q[..., 2], q[..., 0])) - .42 - .5 * np.clip(-y, 0, 1)
        d = np.maximum(d, -np.where(q[..., 0] > 0, slit * .2, 1))
        return np.maximum(d, -.47 - y + .1 * noise(p, 14, 2))

    def hood(p):
        q = H(p)
        d = smin(egg(q - V(-.03, .015, 0), (.152, .178, .138)), cone(q, V(-.09, .10, 0), V(-.235, .03, 0), .07, .022), .07)
        d = smin(d, loft(q, [-.27, -.17, -.07], [.17, .125, .12], [.215, .14, .115], [-.03, -.02, -.02]), .05)
        d = d + folds(q, 7, .010, 2.0) * (q[..., 0] < .06)
        d = np.abs(d + .009) - .009
        opening = egg(q - V(.165, -.012, 0), (.125, .128, .086))
        return smax(d, -opening, .012)

    def mask(p):
        q = H(p)
        d = face(q) - .010 + .004 * np.sin(q[..., 1] * 130 + 10 * q[..., 0])
        return np.maximum(d, q[..., 1] + .012 - .25 * np.clip(q[..., 0] - .04, 0, 1))

    def cloak(u, v):
        a = (u - .5) * 2
        line = spline([[-.02, 1.49, -.05], [-.12, 1.42, -.12], [-.30, 1.16, -.17], [-.56, .86, -.18], [-.86, .62, -.15], [-1.10, .52, -.1]], 400)
        c = line[(v * 399).astype(int)]
        w0, w1 = V(1, -.10, .05), unit(V(.62, -.62, .42))
        k = np.clip(v / .7, 0, 1)[..., None]
        wdir = unit(w0 * (1 - k) + w1 * k)
        p = c + wdir * (a * (.19 + .34 * v))[..., None]
        p[..., 2] += .10 * a ** 2 * (1 - v)
        fold = np.sin(a * 8 + v * 4) * .05 + np.sin(a * 17 - v * 6) * .02 + (noise(np.stack([a * 2, v * 3, a * 0 + 3], -1), 1.6, 3) - .5) * .1
        return p + np.cross(wdir, unit(V(-.7, -.7, 0))) * (fold * np.clip(v * 2.5, .1, 1))[..., None]

    grip = V(.71, 1.455, .05)
    tips = V(.40, 2.24, .05), V(.40, .70, .05)
    limb = spline([tips[1] + V(.06, -.03, 0), tips[1], [.60, .90, .05], [.70, 1.2, .05], grip, [.70, 1.72, .05], [.60, 2.04, .05], tips[0], tips[0] + V(.06, .03, 0)], 140)
    th = np.interp(np.linspace(0, 1, 140), [0, .06, .3, .46, .54, .7, .94, 1], [.006, .011, .017, .021, .021, .017, .011, .006])
    nock = V(-.095, 1.475, .13)
    quiver = Frame(V(-.12, 1.02, -.17), V(-.26, 1.55, -.20), V(0, 0, 1))
    shafts = []
    rng = np.random.default_rng(4)
    for i in range(9):
        o = V(*(rng.random(2) * .07 - .035), 0)
        a, b = quiver.out(V(o[0], .3, o[1])), quiver.out(V(o[0] * 1.6, .66 + .05 * rng.random(), o[1] * 1.6))
        shafts.append(tube(np.linspace(a, b, 4), .005, 6))
        for s in range(3):
            t = np.linspace(0, 1, 6)[:, None]
            ang = s * 2.09
            side = quiver.R[0] * np.cos(ang) + quiver.R[2] * np.sin(ang)
            pa = b + (a - b) * (.05 + .25 * t)
            pb = pa + side * .022 * np.sin(np.pi * np.clip(t + .15, 0, 1))
            shafts.append(trimesh.Trimesh(np.r_[pa, pb], [[i, i + 6, i + 1] for i in range(5)] + [[i + 1, i + 6, i + 7] for i in range(5)], process=False))
    hair = []
    for i in range(46):
        s = rng.normal(0, 1, 5)
        r = H.out(V(.05, -.03, .06 * np.sign(s[0])) + V(.01 * s[1], .02 * s[2], .008 * s[3]))
        hair.append(tube(spline([r, r + [.02 + .01 * s[1], -.09, .02], r + [-.02 + .03 * s[2], -.2, .035 + .01 * s[3]], r + [-.08 + .04 * s[4], -.31 - .03 * s[1], .03]], 12), np.linspace(.006, .001, 12), 5))
    tip = V(.93, 1.452, .05)
    b = (LO, HI)
    return {
        "cloth__body": (body, *b, .007), "leather__armor": (leather, *b, .005), "steel__plates": (plates, *b, .005), "blue__coat": (coat, *b, .007),
        "blue__hood": (hood, *b, .005), "skin__face": (lambda p: face(H(p)), *b, .0045), "leather__mask": (mask, *b, .005), "blue__cloak": sheet(cloak, 380, 220, lambda u, v: v < .78 + .36 * noise(np.stack([u * 8, v * 2, u * 0], -1), 1.7, 3)),
        "wood__bow": tube(limb, th, 14, .05), "gold__bow": join([tube(limb[i:i + 7], th[i:i + 7] + .004, 14) for i in (10, 26, 60, 73, 108, 122)]),
        "string__bow": join([tube(np.linspace(tips[0], nock, 3), .0022, 5), tube(np.linspace(nock, tips[1], 3), .0022, 5)]),
        "wood__arrow": tube(np.linspace(nock, tip, 6), .0052, 8), "arrow__head": tube(np.array([tip, tip + V(.02, 0, 0), tip + V(.10, 0, 0)]), [.006, .02, .001], 4),
        "leather__quiver": (lambda p: loft(quiver(p), [0, .1, .42, .46], [.045, .058, .062, .066], [.045, .058, .062, .066]), *b, .006),
        "wood__shafts": join(shafts), "blond__hair": join(hair),
    }


def mage():
    pel, neck, head = V(0, .93, 0), V(.045, 1.45, 0), V(.085, 1.61, .01)
    sR, eR, wR = V(.05, 1.38, .17), V(.24, 1.19, .27), V(.50, 1.30, .24)
    sL, eL, wL = V(.07, 1.38, -.16), V(.27, 1.16, -.22), V(.46, 1.10, -.10)
    T, H = Frame(pel, neck), Frame(head, head + V(-.05, 1, 0), V(1, -.06, .32))

    def drape(p):
        y = p[..., 1]
        back = .34 * np.clip((.95 - y), 0, 1) ** 1.6
        return np.stack([p[..., 0] + back - .02, y, p[..., 2]], -1)

    def robe_shape(p):
        q = drape(p)
        d = loft(q, [.0, .12, .5, .92, 1.0], [.50, .44, .27, .155, .13], [.40, .36, .245, .165, .148], r=.01)
        return d + folds(q, 8, .042, .6) * np.clip((1.0 - p[..., 1]) * 1.4, 0, 1)

    def robe(p):
        q = T(p)
        top = loft(q, [-.02, .1, .22, .38, .5, .56], [.14, .112, .108, .13, .1, .058], [.158, .135, .128, .158, .15, .07]) + .005 * np.sin(q[..., 1] * 45 + 4 * np.arctan2(q[..., 2], q[..., 0]))
        d = smin(robe_shape(p), top, .03)
        ragged = p[..., 1] - .03 - .09 * noise(p, 11, 2)
        d = np.maximum(d, -ragged)
        # 앞트임
        return d

    def sleeve(p, s, e, w, z):
        f = Frame(e, w, V(0, 1, 0))
        q, L = f(p), f.L
        drop = np.stack([q[..., 0] + .30 * np.clip(q[..., 1] / L, 0, 1.2) ** 2 * .35, q[..., 1], q[..., 2]], -1)
        cuff = loft(drop, [-.02, .3 * L, .9 * L], [.06, .08, .165], [.055, .066, .09], r=.004) + folds(np.stack([drop[..., 0], drop[..., 1], drop[..., 2]], -1), 6, .010, z)
        cuff = np.maximum(cuff, -(cuff + .010 + .2 * np.clip(.3 * L - q[..., 1], 0, 1)))
        return smin(cone(p, s, e, .07, .062) + .005 * np.sin(p[..., 1] * 70), cuff, .02)

    def sleeves(p):
        return np.minimum(sleeve(p, sR, eR, wR, 1), sleeve(p, sL, eL, wL, 2))

    def mantle_shape(p):
        q = T(p)
        return loft(q, [.27, .36, .47, .55, .6], [.215, .19, .15, .1, .085], [.29, .27, .215, .125, .095], [-.01, 0, 0, 0, 0], r=.008) + folds(q, 7, .012, 2.2) * np.clip((.5 - q[..., 1]) * 6, 0, 1)

    def mantle(p):
        q = T(p)
        return np.maximum(mantle_shape(p), .285 + .035 * np.cos(np.arctan2(q[..., 2], q[..., 0]) * 10) - q[..., 1])

    def gold(p):
        q = T(p)
        ang = np.arctan2(q[..., 2], q[..., 0])
        rim = np.maximum(mantle_shape(p) - .005, np.abs(q[..., 1] - .295 - .035 * np.cos(ang * 10)) - .009)
        hem = np.maximum(robe_shape(p) - .005, np.abs(p[..., 1] - .17) - .010)
        hem2 = np.maximum(robe_shape(p) - .004, np.abs(p[..., 1] - .20) - .004)
        belt = loft(q, [.03, .075], [.142, .136], [.165, .158])
        brooch = egg(q - V(.115, .51, 0), (.022, .034, .034))
        h = H(p)
        band = np.maximum(hat_shape(h) - .006, np.abs(h[..., 1] - .115) - .014)
        chain = np.abs(np.hypot(q[..., 1] - .03, q[..., 2] * .8) - .1)
        return union(rim, hem, hem2, belt, brooch, band)

    def hat_shape(q):
        """챙이 넓고 끝이 꺾인 모자."""
        rr = np.hypot(q[..., 0], q[..., 2] * 1.08)
        ang = np.arctan2(q[..., 2], q[..., 0])
        brim_y = .075 - .05 * (rr / .3) ** 2 + .035 * np.cos(2 * ang + .6) * (rr / .3) ** 2 + .012 * np.sin(5 * ang) * (rr / .3) ** 2
        brim = np.maximum(np.abs(q[..., 1] - brim_y) * .85 - .006, rr - .33 - .012 * np.sin(7 * ang + 1))
        d = brim
        path = [V(0, .08, 0), V(-.012, .20, 0), V(-.05, .32, .0), V(-.13, .42, .012), V(-.235, .46, .03), V(-.33, .425, .045)]
        rad = [.122, .1, .074, .048, .028, .008]
        for i in range(5):
            d = smin(d, cone(q, path[i], path[i + 1], rad[i], rad[i + 1]), .022)
        return d + .006 * np.sin(q[..., 1] * 48 + 3 * ang) * (q[..., 1] > .14)

    def hat(p):
        q = H(p)
        return np.maximum(hat_shape(q), -egg(q - V(0, .02, 0), (.115, .13, .1)))

    def hands(p):
        return np.minimum(hand(p, wR, V(.06, 1, 0), V(1, 0, .3)) + .008, egg((p - wL) @ Frame(eL, wL + V(0, .05, .02)).R.T - V(0, .03, 0), (.022, .055, .036)))

    top = V(.60, 2.12, .22)
    base = V(.40, .02, .28)
    st = spline([base, [.435, .5, .27], [.47, .95, .25], wR, [.535, 1.65, .235], [.575, 1.95, .225]], 160)
    staff = [tube(st, np.interp(np.linspace(0, 1, 160), [0, .5, .9, 1], [.013, .017, .021, .026]), 16, .22, 1.6)]
    for i in range(6):
        a = i * np.pi / 3 + .3
        o = V(np.cos(a), 0, np.sin(a))
        big = 1.0 + .3 * (i % 2)
        staff.append(tube(spline([st[-6], st[-1] + o * .045 + [0, .03, 0], top + o * .085 + [0, .0, 0], top + o * .07 * big + [0, .10 * big, 0], top + o * .02 + [0, .17 * big, 0]], 40), np.linspace(.017, .003, 40), 10, .2, 1.4, seed=i))
    hair = []
    rng = np.random.default_rng(9)
    for i in range(420):
        s = rng.normal(0, 1, 6)
        a = rng.uniform(.75, 2 * np.pi - .75)
        r = H.out(V(.085 * np.cos(a) - .015, .05 + .03 * rng.random(), .082 * np.sin(a)))
        back = np.clip(-np.cos(a), -.3, 1)
        L = .8 + .25 * rng.random()
        hair.append(tube(spline([r, r + [-.03 - .03 * back, -.11, .022 * np.sin(a)], r + [-.11 - .06 * back + .015 * s[1], -.29 * L, .05 * np.sin(a) + .012 * s[2]], r + [-.27 - .08 * back + .03 * s[1], -.44 * L + .02 * s[5], .06 * np.sin(a) + .022 * s[2]], r + [-.48 - .1 * back + .05 * s[3], -.52 * L + .05 * s[5], .06 * np.sin(a) + .035 * s[4]]], 22), np.interp(np.linspace(0, 1, 22), [0, .5, 1], [.006, .0065, .0008]), 5))

    def crystal(p):
        q = p - top
        return np.maximum(np.maximum.reduce([np.abs(q[..., 0] * np.cos(k * np.pi / 3) + q[..., 2] * np.sin(k * np.pi / 3)) for k in range(3)]) * 1.0 + np.abs(q[..., 1]) * .42 - .046, np.abs(q[..., 1]) - .1)

    b = (V(-1.0, -.02, -.7), V(1.0, 2.4, .7))
    return {
        "violet__robe": (robe, *b, .007), "violet__sleeves": (sleeves, *b, .006), "dviolet__mantle": (mantle, *b, .006), "dviolet__hat": (hat, *b, .0055), "gold__trim": (gold, *b, .005),
        "skin__face": (lambda p: face(H(p)), *b, .0045), "skin__hands": (hands, *b, .005), "wood__staff": join(staff), "crystal__staff": (crystal, *b, .005), "silver__hair": join(hair),
    }


if __name__ == "__main__":
    out = Path(sys.argv[1])
    for name in sys.argv[2:]:
        export(out / f"{name}.glb", {"sword": greatsword}.get(name, globals().get(name))())
