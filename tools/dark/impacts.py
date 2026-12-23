"""맞는 순간의 이펙트를 먹 붓질풍 프레임 시트로 굽는다.

밝기는 색이 아니라 단계다: 0 먹, 0.5 몬스터의 색, 1 밝은 심지. 색은 impact.gdshader가 입힌다.
청소년도 하는 게임이라 피로 보이는 것은 그리지 않는다. 방울 대신 불똥과 별빛이 튄다.
실행: python tools/dark/impacts.py [cut pierce arcane crush]   (모두 왼쪽에서 오른쪽으로 때리는 방향)
"""
import sys
from pathlib import Path

import cv2
import numpy as np

OUT = Path(__file__).resolve().parents[2] / "assets/images/effects"
FRAMES, COLS = 12, 4
SS = 2  # 크게 그려 줄인다.


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def out(t, k=4):
    return 1 - (1 - np.clip(t, 0, 1)) ** k


class Frame:
    def __init__(self, w, h, center, seed):
        self.w, self.h = w * SS, h * SS
        self.c = np.array(center, float) * SS
        y, x = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        self.x, self.y = x - self.c[0], y - self.c[1]
        self.v = np.zeros((self.h, self.w), np.float32)
        self.a = np.zeros((self.h, self.w), np.float32)
        r = np.random.default_rng(seed)
        big = lambda n: cv2.resize(r.random((max(2, self.h // n), max(2, self.w // n))).astype(np.float32), (self.w, self.h), interpolation=cv2.INTER_CUBIC)
        self.grain = np.clip(.55 * big(28) + .30 * big(12) + .15 * big(5), 0, 1)

    def over(self, v, a):
        a = np.clip(a, 0, 1)
        self.v = v * a + self.v * (1 - a)
        self.a = a + self.a * (1 - a)

    def splash(self, t, radius, rng, spikes, aim=None, cone=np.pi, body=.34, hole=.22, narrow=1.0, squash=1.0, wild=0.0):
        """삐죽하게 튀는 먹 얼룩. 가운데부터 비어 가며 끝만 남아 흩어진다."""
        radius *= SS
        x, y = self.x, self.y / squash
        rho, th = np.hypot(x, y), np.arctan2(-y, x)
        reach = np.full_like(rho, body)
        base = 0 if aim is None else aim
        for k in range(spikes):
            a = base + (2 * (k + rng.uniform(.1, .9)) / spikes - 1) * cone + wild * rng.normal()
            d = np.abs((th - a + np.pi) % (2 * np.pi) - np.pi)
            wide = rng.uniform(.07, .19) * narrow
            reach = np.maximum(reach, rng.uniform(.5 - .32 * min(1, wild * 2), 1.0) ** .8 * np.clip(1 - d / wide, 0, 1) ** .75)
        edge = radius * out(.16 + t * .9) * reach * (.86 + .28 * self.grain)
        d = edge - rho
        q = rho / np.maximum(edge, 1)
        v = 1.10 - .85 * smooth(.12, .80, q) - .95 * smooth(.06, .62, t) + .50 * (self.grain - .5)
        v = np.clip(v, .42 * (1 - t), 1) * (.35 + .65 * smooth(0, 6 * SS, d))
        # 먹이 마르듯 얼룩덜룩하게 지워지고 바깥 끝이 가장 늦게 남는다.
        gone = 1.25 * smooth(hole, 1.0, t)
        keep = smooth(gone - .10, gone + .08, .85 * self.grain + .42 * np.clip(rho / radius, 0, 1) + .04) if t > hole else 1.0
        self.over(v, smooth(-1.0 * SS, 1.0 * SS, d) * keep)

    def stroke(self, lo, hi, shape):
        """lo~hi 칸에만 그린다. shape(x, y)는 (밝기, 불투명도)를 준다."""
        lo, hi = np.floor(lo + self.c).astype(int), np.ceil(hi + self.c).astype(int)
        x0, y0, x1, y1 = max(0, lo[0]), max(0, lo[1]), min(self.w, hi[0]), min(self.h, hi[1])
        if x0 >= x1 or y0 >= y1:
            return
        w = np.s_[y0:y1, x0:x1]
        v, a = shape(self.x[w], self.y[w])
        self.v[w] = v * a + self.v[w] * (1 - a)
        self.a[w] = a + self.a[w] * (1 - a)

    def sparks(self, t, rng, n, reach, size, aim=None, cone=np.pi, start=.12):
        """쇠가 부딪칠 때처럼 곧게 튀는 불똥. 방울지거나 떨어지지 않고 가늘어지며 꺼진다."""
        base = 0 if aim is None else aim
        for _ in range(n):
            a = base + rng.uniform(-1, 1) * cone
            far, s = rng.uniform(.4, 1.0) * reach * SS, rng.uniform(.5, 1.0) * size * SS
            late, life = rng.uniform(0, .10), rng.uniform(.45, .85)
            k = (t - late) / life
            if not 0 <= k < 1:
                continue
            way = np.array([np.cos(a), -np.sin(a)])
            tip = far * (start + (1 - start) * out(k, 3))
            long = min(tip, far * .42 * (1 - k) + 6 * SS)
            half = s * (1 - k) ** .6
            p1, p0 = way * tip, way * (tip - long)

            def line(px, py):
                u = ((px - p0[0]) * way[0] + (py - p0[1]) * way[1]) / long
                off = np.abs((px - p0[0]) * way[1] - (py - p0[1]) * way[0])
                wide = half * np.clip(u, 0, 1) ** .7 * np.clip((1 - u) / .16, 0, 1) ** .6
                d = wide - off
                return (1.0 - .4 * k) * (.55 + .45 * smooth(0, 1.6 * SS, d)), smooth(-.6 * SS, .6 * SS, d) * ((u > 0) & (u < 1))
            self.stroke(np.minimum(p0, p1) - half - 2 * SS, np.maximum(p0, p1) + half + 2 * SS, line)

    def stars(self, t, rng, n, reach, size, aim=None, cone=np.pi):
        """잠깐 반짝이는 네 갈래 별빛"""
        base = 0 if aim is None else aim
        for _ in range(n):
            a, far = base + rng.uniform(-1, 1) * cone, rng.uniform(.25, .95) * reach * SS
            late, life = rng.uniform(0, .45), rng.uniform(.3, .5)
            k = (t - late) / life
            if not 0 < k < 1:
                continue
            r = rng.uniform(.5, 1.0) * size * SS * np.sin(np.pi * k) ** .7
            p = np.array([np.cos(a), -np.sin(a)]) * far

            def star(px, py):
                d = 1 - (np.sqrt(np.abs(px - p[0]) / r) + np.sqrt(np.abs(py - p[1]) / r))
                return .6 + .4 * smooth(0, .35, d), smooth(-.04, .08, d)
            self.stroke(p - r, p + r, star)

    def blade(self, t, length, width, angle, bend=.10, tone=1.0):
        """칼이 베고 지나간 틈. 한쪽 끝에서 벌어져 반대쪽으로 닫힌다."""
        L, W = length * SS / 2, width * SS / 2
        c, s = np.cos(angle), np.sin(angle)
        u, n = (self.x * c - self.y * s) / L, (self.x * s + self.y * c)
        n = n + bend * L * (u * u - .35)
        head, tail = -1.05 + 2.1 * out(t / .16 + .35, 2), -1.05 + 2.1 * smooth(.22, .95, t)
        streak = cv2.resize(np.random.default_rng(5).random((64, 6)).astype(np.float32), (self.w, self.h), interpolation=cv2.INTER_CUBIC)
        w = W * np.clip(1 - u * u, 0, 1) ** 1.25 * (1 - .72 * smooth(.12, .9, t)) * (.80 + .40 * self.grain)
        w = w * smooth(head + .02, head - .25, u) * smooth(tail - .02, tail + .35, u)
        d = w - np.abs(n)
        q = np.abs(n) / np.maximum(w, 1)
        v = (tone - .62 * smooth(.25, .78, q + .45 * (streak - .5)) - .25 * t) * (.25 + .75 * smooth(0, 5 * SS, d))
        dry = smooth(.10, .34, streak * .7 + self.grain * .5 + .35 * (1 - q) - .55 * smooth(.35, 1, t))
        self.over(v, smooth(-.9 * SS, .9 * SS, d) * (w > 1) * dry)

    def ring(self, t, radius, thick, squash=1.0, twist=0.0, seed=3, tone=.72, gap=0.0):
        """마른 붓으로 휘두른 듯 가닥가닥 갈라지는 충격파"""
        x, y = self.x, self.y / squash
        rho, th = np.hypot(x, y), np.arctan2(y, x)
        r = np.random.default_rng(seed)
        n, m = 40, 26
        tex = r.random((m, n)).astype(np.float32)
        tex = cv2.resize(np.hstack([tex, tex, tex]), (n * 3 * 8, m * 8), interpolation=cv2.INTER_CUBIC)
        R = radius * SS * (.22 + .78 * out(t, 3)) * (1 + .05 * np.sin(2 * th + seed) + .03 * np.sin(5 * th + seed * 2))
        half = thick * SS * (.55 + .9 * out(t, 2))
        u = (rho - R) / half  # -1 안쪽 ~ 1 바깥쪽
        a = ((th + np.pi) / (2 * np.pi) + twist * t + .05 * twist * u) % 1.0
        hair = cv2.remap(tex, np.float32((1 + a) * n * 8), np.float32(np.clip(.5 + .46 * u, 0, 1) * (m * 8 - 1)), cv2.INTER_LINEAR)
        sweep = .5 + .5 * np.sin(2 * np.pi * a * 2 + seed)  # 붓을 눌렀다 뗀 두 획
        body = smooth(1.0, .35, np.abs(u + .25)) * (.35 + .65 * sweep)
        gone = .34 + gap + (.75 - gap) * smooth(.12, 1, t)  # gap이 클수록 획이 끊긴다.
        al = smooth(gone, gone + .16, .62 * hair + .62 * body)
        v = np.clip(tone * (1.15 - .9 * t) - .35 * np.abs(u) + .35 * (hair - .5), .08, 1)
        self.over(v, al * .92 * smooth(1.0, .8, np.abs(u)))

    def shards(self, t, rng, n, reach, size):
        """돌면서 튀는 수정 조각"""
        for k in range(n):
            a = 2 * np.pi * (k + rng.uniform(0, .8)) / n
            far, s, spin = rng.uniform(.5, 1.0) * reach * SS, rng.uniform(.5, 1) * size * SS, a + rng.uniform(-3, 3) * t
            s *= 1 - smooth(.45, 1, t)
            p = self.c + np.array([np.cos(a), -np.sin(a)]) * far * (.12 + .88 * out(t, 3)) + [0, 30 * SS * t * t]
            f, g = np.array([np.cos(spin), -np.sin(spin)]) * s, np.array([np.sin(spin), np.cos(spin)]) * s * .24
            if s < 1.5:
                continue
            for pts, v in (((p + f * 1.12, p + g * 1.2, p - f * .7, p - g * 1.2), .12), ((p + f, p + g, p - f * .6), .46), ((p + f, p - g * .8, p - f * .6), .60 + .35 * (1 - t))):
                m = np.zeros((self.h, self.w), np.uint8)
                cv2.fillPoly(m, [np.int32(np.round(np.array(pts) * 16))], 255, cv2.LINE_AA, 4)
                self.over(np.float32(v), m.astype(np.float32) / 255)

    def done(self):
        v, a = (cv2.resize(m, (self.w // SS, self.h // SS), interpolation=cv2.INTER_AREA) for m in (self.v, self.a))
        g = np.uint8(np.clip(v / np.maximum(a, 1e-3), 0, 1) * 255)
        return np.dstack([g, g, g, np.uint8(np.clip(a, 0, 1) * 255)])


def cut(t, seed):
    f = Frame(460, 340, (200, 170), seed)
    r = lambda k: np.random.default_rng(seed * 10 + k)
    f.splash(t, 170, r(1), 9, aim=-.15, cone=1.15, body=.12, hole=.10, narrow=.7)
    f.sparks(t, r(2), 24, 240, 4.5, aim=.12, cone=1.0)
    f.blade(t, 390, 50, -.62)
    f.blade(max(0, t - .06), 250, 17, -.40, bend=-.05, tone=.8)
    f.stars(t, r(3), 6, 190, 30, aim=.12, cone=1.3)
    return f.done()


def pierce(t, seed):
    f = Frame(420, 260, (130, 130), seed)
    r = lambda k: np.random.default_rng(seed * 10 + k)
    f.splash(t, 265, r(1), 7, aim=.03, cone=.34, body=.08, hole=.12, narrow=.45)
    f.splash(t, 105, r(3), 9, body=.18, hole=.06, narrow=.6)
    f.sparks(t, r(2), 18, 275, 4, aim=.06, cone=.42)
    f.sparks(t, r(4), 7, 115, 3, aim=np.pi, cone=.7)
    f.stars(t, r(5), 4, 200, 24, aim=.06, cone=.4)
    return f.done()


def arcane(t, seed):
    f = Frame(400, 400, (200, 200), seed)
    r = lambda k: np.random.default_rng(seed * 10 + k)
    f.ring(t, 138, 24, squash=.86, twist=.55, seed=seed, tone=.72, gap=.24)
    f.splash(t, 192, r(1), 13, body=.15, hole=.06, narrow=.6, wild=.45)
    f.shards(t, r(2), 11, 190, 27)
    f.sparks(t, r(3), 20, 190, 3)
    f.stars(t, r(4), 7, 180, 24)
    return f.done()


def crush(t, seed):
    f = Frame(620, 520, (310, 290), seed)
    r = lambda k: np.random.default_rng(seed * 10 + k)
    f.ring(t, 225, 34, squash=.62, twist=.2, seed=seed, tone=.72, gap=.24)
    f.splash(t, 290, r(1), 12, aim=.45, cone=1.5, body=.08, hole=.06, narrow=.5, wild=.35)
    f.splash(min(1, t * 1.2), 170, r(3), 8, body=.16, hole=.04, narrow=.7, wild=.6)
    f.sparks(t, r(2), 34, 300, 5.5, aim=.5, cone=1.3)
    f.sparks(t, r(5), 18, 230, 4)
    f.stars(t, r(6), 9, 250, 38, aim=.5, cone=2.2)
    return f.done()


def tail():
    """마법이 지나간 빛줄기. 오른쪽 끝이 머리다. 색까지 입혀 저장한다."""
    w, h = 640, 128
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u, n = x / w, (y - h / 2) / (h / 2)
    r = np.random.default_rng(4)
    hair = cv2.resize(r.random((34, 7)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * .6 + cv2.resize(r.random((64, 18)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * .4
    half = .10 + .62 * u ** 1.5
    q = np.abs(n + .05 * np.sin(u * 9)) / half
    body = smooth(1.0, .25, q) * smooth(.0, .85, u) * smooth(1.0, .95, u)
    a = body * smooth(.30, .62, hair + .55 * u - .35 * q + .10)
    core = smooth(.55, .05, q) * smooth(.25, .95, u)
    rgb = np.array([.42, .24, .95]) * (1 - core[..., None]) + np.array([.97, .92, 1.0]) * core[..., None]
    cv2.imwrite(str(OUT / "magic_tail.png"), np.uint8(np.clip(np.dstack([rgb[..., ::-1], a]), 0, 1) * 255))


if __name__ == "__main__":
    if sys.argv[1:] == ["tail"]:
        tail()
        sys.exit()
    for name in sys.argv[1:] or ["cut", "pierce", "arcane", "crush"]:
        for variant, seed in enumerate((11, 23)):
            fs = [globals()[name](i / (FRAMES - 1) * .97, seed) for i in range(FRAMES)]
            rows = [np.hstack(fs[i:i + COLS]) for i in range(0, FRAMES, COLS)]
            cv2.imwrite(str(OUT / f"hit_{name}_{variant + 1}.png"), np.vstack(rows))
        print(name, fs[0].shape[1::-1])
