"""뼈대 인형: 그림 조각을 그물로 나눠 뼈를 따라 휘게 하고, 다리는 역운동학(IK)으로 땅을 딛게 한다.

좌표는 기준 그림(1920x1080) 기준. 각도는 도 단위, 반시계 방향이 +.
"""
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sprites"))
from rig import ROOT, Rig  # noqa: E402

REF = cv2.cvtColor(cv2.imread(str(ROOT / "design/dark/reference.png")), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
CLEAN = cv2.cvtColor(cv2.imread(str(ROOT / "design/dark/layers/clean.png")), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
FPS = 30


def smooth(lo, hi, x):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def shift(x, y):
    return np.array([[1, 0, x], [0, 1, y], [0, 0, 1.0]])


def spin(p, angle, scale=1.0):
    a = np.radians(angle)
    c, s = np.cos(a) * scale, np.sin(a) * scale
    return np.array([[c, s, p[0] - c * p[0] - s * p[1]], [-s, c, p[1] + s * p[0] - c * p[1]], [0, 0, 1.0]])


def carry(a0, b0, a1, b1):
    """선분 a0-b0을 a1-b1 위치로 옮기는 회전+이동"""
    d0, d1 = np.subtract(b0, a0), np.subtract(b1, a1)
    ang = np.degrees(np.arctan2(d0[1], d0[0]) - np.arctan2(d1[1], d1[0]))
    return shift(*np.subtract(a1, a0)) @ spin(a0, ang)


def stretch(a0, b0, a1, b1):
    """carry와 같지만 길이가 다르면 그 방향으로만 늘인다. 굵기는 그대로다."""
    d0, d1 = np.subtract(b0, a0), np.subtract(b1, a1)
    l0, l1 = np.linalg.norm(d0), np.linalg.norm(d1)
    frame = lambda d, l: np.array([[d[0] / l, -d[1] / l], [d[1] / l, d[0] / l]])
    m = np.eye(3)
    m[:2, :2] = frame(d1, l1) @ np.diag([l1 / l0, 1.0]) @ frame(d0, l0).T
    m[:2, 2] = np.array(a1, float) - m[:2, :2] @ np.array(a0, float)
    return m


def at(m, p):
    return (m @ np.array([p[0], p[1], 1.0]))[:2]


class Art(Rig):
    """기준 그림에서 조각을 떼어 내는 도구"""

    def __init__(self, name, box, margin):
        super().__init__(f"design/dark/cutouts/{name}.png", margin)
        self.x0, self.y0 = box
        rng = np.random.default_rng(5)
        self.grain = cv2.resize(rng.random((self.h // 7 + 2, self.w // 7 + 2)).astype(np.float32), (self.w, self.h), interpolation=cv2.INTER_CUBIC)
        self.brush = cv2.resize(rng.random((self.h // 3 + 2, self.w // 14 + 2)).astype(np.float32), (self.w, self.h), interpolation=cv2.INTER_CUBIC)

    def P(self, *pts):
        return [(x - self.x0, y - self.y0) for x, y in pts]

    def area(self, *pts, soft=0.8):
        m = self.mask(self.P(*pts))
        return cv2.GaussianBlur(m, (0, 0), soft)[..., None] if soft else m

    def grab(self, *pts, soft=0.8, source=None):
        return (self.art if source is None else source) * self.area(*pts, soft=soft)

    def without(self, layer, *polys, soft=0.8):
        for p in polys:
            layer = layer * (1 - self.area(*p, soft=soft))
        return layer

    def source(self, image):
        out = np.zeros((self.h, self.w, 3), np.float32)
        m = self.m
        ys, xs = max(0, self.y0 - m), max(0, self.x0 - m)
        ye, xe = min(1080, self.y0 - m + self.h), min(1920, self.x0 - m + self.w)
        out[ys - self.y0 + m:ye - self.y0 + m, xs - self.x0 + m:xe - self.x0 + m] = image[ys:ye, xs:xe]
        return out

    def solid(self, *pts, tone=.7, top=.24, soft=1.2):
        a = self.area(*pts, soft=soft)
        src = cv2.GaussianBlur(self.source(REF), (0, 0), .9)
        return np.dstack([np.minimum(src * tone, top) * a, a])

    def smoke(self, *pts, lo=.05, hi=.22, soft=4.0):
        src, back = self.source(REF), self.source(CLEAN)
        a = smooth(lo, hi, (back - src).max(2))[..., None] * self.area(*pts, soft=soft)
        rgb = np.clip((src - (1 - a) * back) / np.maximum(a, .1), 0, 1) * np.array([.75, .78, .85])
        return np.dstack([rgb * a, a])

    def despeck(self, layer, keep=90):
        _, labels, stats, _ = cv2.connectedComponentsWithStats(np.uint8(layer[..., 3] > .12))
        small = np.isin(labels, [i for i in range(1, len(stats)) if stats[i, cv2.CC_STAT_AREA] < keep])
        return layer * (1 - cv2.dilate(np.uint8(small), np.ones((3, 3), np.uint8)))[..., None]

    def fill(self, layer, *pts, tone=1.0):
        """떼어 낸 자리를 주변 색으로 메운다."""
        hole = np.uint8(self.area(*pts, soft=0)[..., 0] > .1)
        near = cv2.dilate(hole, np.ones((9, 9), np.uint8))
        rgb = np.uint8(np.clip(layer[..., :3] / np.maximum(layer[..., 3:], 1e-3), 0, 1) * 255)
        bad = np.uint8((hole > 0) | ((near > 0) & (layer[..., 3] < .6)))
        done = cv2.inpaint(rgb, bad, 4, cv2.INPAINT_TELEA).astype(np.float32) / 255 * (.70 + .6 * self.brush[..., None]) * tone
        a = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), .7)[..., None]
        return np.dstack([done * a, a]) * (1 - layer[..., 3:]) + layer

    def transplant(self, pts, a0, b0, a1, b1, tone=.6, top=.2, width=1.0):
        """기준 그림의 다른 곳(pts)에 있는 조각을 a0-b0 → a1-b1로 옮겨 온다."""
        m = np.zeros((1080, 1920), np.uint8)
        cv2.fillPoly(m, [np.int32(pts)], 255, cv2.LINE_AA)
        a = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), .9)[..., None]
        img = np.dstack([np.minimum(cv2.GaussianBlur(REF, (0, 0), .7) * tone, top) * a, a])
        a0, b0, a1, b1 = (np.array(q, float) for q in (a0, b0, a1, b1))
        d0, d1 = b0 - a0, b1 - a1
        L0, L1 = np.linalg.norm(d0), np.linalg.norm(d1)
        B0 = np.stack([d0 / L0, np.array([-d0[1], d0[0]]) / L0], 1)
        B1 = np.stack([d1 / L0, np.array([-d1[1], d1[0]]) / L1 * width], 1)
        A = B1 @ np.linalg.inv(B0)
        t = a1 - A @ a0 - [self.x0, self.y0] + self.m
        return np.clip(cv2.warpAffine(img, np.float32(np.column_stack([A, t])), (self.w, self.h), flags=cv2.INTER_CUBIC), 0, 1)

    def limb(self, a, b, ra, rb, color, over=None, fur=0.0):
        """가려져 있던 팔다리를 붓질로 채운다. over가 있으면 그 아래에 깐다."""
        a, b = np.array(self.P(a)[0], float) + self.m, np.array(self.P(b)[0], float) + self.m
        gy, gx = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        d = b - a
        t = np.clip(((gx - a[0]) * d[0] + (gy - a[1]) * d[1]) / (d @ d), 0, 1)
        n = ((gx - a[0]) * -d[1] + (gy - a[1]) * d[0]) / np.linalg.norm(d)
        dist = np.hypot(gx - a[0] - t * d[0], gy - a[1] - t * d[1])
        r = ra + (rb - ra) * t + 2.5 * (self.grain - .5) + fur * (self.grain * .75 + self.brush * .25 - .5)
        al = smooth(r + .8 + fur * .25, r - .8 - fur * .25, dist)
        lit = .55 + .55 * smooth(r * .9, -r * .7, n) + .5 * (self.brush - .5)
        lit = .62 + .30 * smooth(r, -r, n) + .7 * (self.brush - .5) if fur else np.where(dist > r - 2.2, .25, lit)
        base = np.dstack([np.full_like(gx, c / 255) * lit * al for c in color] + [al]).astype(np.float32)
        return base if over is None else self.over(over, base)

    def over(self, top, base):
        return top + base * (1 - top[..., 3:])


class Puppet:
    def __init__(self, art):
        self.art, self.bones, self.layers, self.gain = art, {}, [], {}

    def bone(self, name, parent, head, tail):
        self.bones[name] = (parent, np.array(head, float), np.array(tail, float))

    def layer(self, name, image, bones, power=4.0, tone=1.0, step=7, limit={}):
        """bones: 이 조각을 움직일 뼈 이름들 (하나면 단단하게, 여럿이면 거리로 섞는다)"""
        r = self.art
        if tone != 1.0:
            image = np.dstack([image[..., :3] * tone, image[..., 3]])
        solid = cv2.dilate(np.uint8(image[..., 3] > .01), np.ones((5, 5), np.uint8))
        ys, xs = np.where(solid)
        gx, gy = np.arange(xs.min() - step, xs.max() + 2 * step, step), np.arange(ys.min() - step, ys.max() + 2 * step, step)
        vx, vy = np.meshgrid(gx, gy)
        cols = len(gx)
        verts = np.stack([vx, vy], -1).reshape(-1, 2).astype(np.float32)
        tri = []
        for j in range(len(gy) - 1):
            for i in range(cols - 1):
                cell = solid[max(0, gy[j]):gy[j + 1] + 1, max(0, gx[i]):gx[i + 1] + 1]
                if cell.size and cell.any():
                    a = j * cols + i
                    tri += [(a, a + 1, a + cols), (a + 1, a + cols + 1, a + cols)]
        p = verts - r.m + [r.x0, r.y0]
        w = []
        for b in bones:
            _, h, t = self.bones[b]
            d = t - h
            k = np.clip(((p - h) @ d) / max(d @ d, 1e-6), 0, 1)
            v = 1 / (np.linalg.norm(p - h - k[:, None] * d, axis=1) + 4) ** power
            w.append(v * np.where(limit[b](p[:, 0], p[:, 1]), 1, 1e-5) if b in limit else v)
        w = np.array(w)
        self.layers.append(dict(name=name, image=image.astype(np.float32), bones=bones, w=w / w.sum(0), verts=verts, rest=p, tri=np.array(tri)))

    def solve(self, pose):
        """pose: {뼈: 각도 또는 행렬, 'root': (dx, dy)}"""
        out = {}
        for name, (parent, head, tail) in self.bones.items():
            base = out[parent] if parent else shift(*pose.get("root", (0, 0)))
            v = pose.get(name, 0.0)
            if callable(v):
                out[name] = v(out, base)
            else:
                out[name] = base @ (spin(head, v) if np.isscalar(v) else spin(head, v[0], v[1]))
        return out

    def draw(self, mats, only=None, hide=()):
        r = self.art
        out = np.zeros((r.h, r.w, 4), np.float32)
        for L in self.layers:
            if L["name"] in hide or (only and L["name"] not in only):
                continue
            q = np.concatenate([L["rest"], np.ones((len(L["rest"]), 1))], 1)
            pos = sum(w[:, None] * (q @ mats[b].T)[:, :2] for w, b in zip(L["w"], L["bones"])) - [r.x0, r.y0] + r.m
            m = self._raster(pos.astype(np.float32), L["verts"], L["tri"])
            img = cv2.remap(L["image"], m[..., 0], m[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
            img = np.clip(img, 0, 1) * self.gain.get(L["name"], 1.0)
            out = img + out * (1 - img[..., 3:])
        return out

    def _raster(self, pos, uv, tri):
        r = self.art
        out = np.full((r.h, r.w, 2), -10, np.float32)
        P, U = pos[tri], uv[tri]
        lo = np.floor(P.min(1)).astype(int)
        K = int(min(60 if len(tri) > 900 else 180, np.ceil((P.max(1) - lo).max()) + 1))
        oy, ox = np.mgrid[0:K, 0:K]
        px = lo[:, 0, None] + ox.reshape(-1)[None]
        py = lo[:, 1, None] + oy.reshape(-1)[None]
        a, b, c = P[:, 0], P[:, 1], P[:, 2]
        den = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
        den = np.where(np.abs(den) < 1e-6, 1e-6, den)[:, None]
        w0 = ((b[:, 1] - c[:, 1])[:, None] * (px - c[:, 0, None]) + (c[:, 0] - b[:, 0])[:, None] * (py - c[:, 1, None])) / den
        w1 = ((c[:, 1] - a[:, 1])[:, None] * (px - c[:, 0, None]) + (a[:, 0] - c[:, 0])[:, None] * (py - c[:, 1, None])) / den
        w2 = 1 - w0 - w1
        ok = (w0 >= -.002) & (w1 >= -.002) & (w2 >= -.002) & (px >= 0) & (py >= 0) & (px < r.w) & (py < r.h)
        t, k = np.where(ok)
        val = w0[t, k, None] * U[t, 0] + w1[t, k, None] * U[t, 1] + w2[t, k, None] * U[t, 2]
        out[py[t, k], px[t, k]] = val
        return out

    def trail(self, states, bone, inner, outer, power=1.0, hot=None):
        """무기가 지나간 자리에 남는 먹 붓자국. states: 시간순 뼈 상태, inner/outer: 무기 위의 두 점. hot은 달아오른 검의 색"""
        r = self.art
        n, m = len(states), 7
        tex = np.zeros((r.h, r.w, 4), np.float32)
        th, tw = 90, 300
        v, u = np.mgrid[0:th, 0:tw].astype(np.float32)
        v, u = v / th, u / tw
        rng = np.random.default_rng(8)
        s = cv2.resize(rng.random((46, 9)).astype(np.float32), (tw, th), interpolation=cv2.INTER_CUBIC) * .6 + cv2.resize(rng.random((90, 22)).astype(np.float32), (tw, th), interpolation=cv2.INTER_CUBIC) * .4
        a = smooth(.02, .7, u) * smooth(.02, .34, v + .5 * (s - .5)) * smooth(1.04, .92, v + .10 * (s - .5)) * smooth(.40, .56, s + .46 * u - .16 * np.abs(v - .6))
        white = smooth(.40, .56, v + .7 * (s - .5)) * smooth(.90, .74, v + .5 * (s - .5)) * smooth(.30, .75, u + .3 * (s - .5))
        rgb = .05 + white[..., None] * np.array([.88, .86, .80])
        if hot is not None:
            # 붉은 기운 속에 하얗게 단 심지
            red = smooth(.12, .45, v + .5 * (s - .5))[..., None]
            rgb = .04 + red * np.array(hot) * (1 - white[..., None]) + white[..., None] * np.array([.96, .92, .82])
        tex[:th, :tw] = np.dstack([rgb * (a * power)[..., None], a * power])
        pos, uv, tri = [], [], []
        for i, mats in enumerate(states):
            p0, p1 = at(mats[bone], inner), at(mats[bone], outer)
            for j in range(m):
                k = j / (m - 1)
                pos.append(p0 + (p1 - p0) * k - [r.x0, r.y0] + r.m)
                uv.append((i / (n - 1) * (tw - 2), k * (th - 2)))
                if i and j:
                    q = i * m + j
                    tri += [(q - m - 1, q - m, q - 1), (q - m, q, q - 1)]
        f = self._raster(np.float32(pos), np.float32(uv), np.array(tri))
        return cv2.remap(tex, f[..., 0], f[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)

    # ---- 다리 ----
    def leg(self, pose, names, ankle, foot_angle, bend=1):
        """발목이 ankle(월드 좌표)에 오도록 허벅지와 정강이를 푼다. bend=1이면 무릎이 오른쪽.
        몸을 따라가야 하는 팔은 ankle에 {뼈: 행렬}을 받아 위치를 주는 함수를 넣는다."""
        thigh, shin, foot = names
        _, hip, knee = self.bones[thigh]
        _, knee2, ank = self.bones[shin]
        l1, l2 = np.linalg.norm(knee - hip), np.linalg.norm(ank - knee2)
        state = {}

        def do_thigh(out, base):
            h = at(base, hip)
            d = np.array(ankle(out) if callable(ankle) else ankle, float) - h
            L = np.clip(np.linalg.norm(d), abs(l1 - l2) + 2, (l1 + l2) * .995)
            u = d / max(np.linalg.norm(d), 1e-6)
            c = (l1 ** 2 + L ** 2 - l2 ** 2) / (2 * l1 * L)
            s = np.sqrt(max(0, 1 - c * c)) * bend
            k = h + l1 * (c * u + s * np.array([u[1], -u[0]]))
            state.update(k=k, a=h + u * L)
            return carry(hip, knee, h, k)

        pose[thigh] = do_thigh
        pose[shin] = lambda out, base: carry(knee2, ank, state["k"], state["a"])
        if foot:
            f = self.bones[foot][1]
            pose[foot] = lambda out, base: shift(*(state["a"] - f)) @ spin(f, foot_angle)


# ---- 시간 ----
def curve(keys, t):
    """[(시간, 값, 이징)] 이징은 그 시간에 도착하는 방식: s 부드럽게, i 점점 빠르게, o 튀어나가 멈춤, l 일정, b 지나쳤다 돌아옴"""
    if t <= keys[0][0]:
        return np.asarray(keys[0][1], float)
    for (t0, a, *_), (t1, b, *e) in zip(keys, keys[1:]):
        if t <= t1:
            k = (t - t0) / max(t1 - t0, 1e-6)
            e = e[0] if e else "s"
            k = {"s": k * k * (3 - 2 * k), "i": k ** 2.6, "o": 1 - (1 - k) ** 3, "l": k, "b": 1 + 2.4 * (k - 1) ** 3 + 1.4 * (k - 1) ** 2}[e]
            return np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * k
    return np.asarray(keys[-1][1], float)


def stride(p, reach, lift, duty=.40, kick=1.0):
    """달리기에서 발목의 (앞뒤, 높이, 발 각도). p=0에서 앞발이 땅에 닿는다."""
    p = p % 1.0
    if p < duty:
        k = p / duty
        x = reach * (1 - 2 * k)
        up = 12 * smooth(.62, 1, k)
        ang = 10 * (1 - smooth(0, .22, k)) - 38 * smooth(.55, 1, k)
        return x, up, ang
    k = (p - duty) / (1 - duty)
    x = curve([(0, -reach), (.16, -reach * 1.16, "o"), (.55, reach * .15), (.86, reach * 1.14), (1, reach, "l")], k)
    y = curve([(0, 12), (.30, lift * kick, "s"), (.58, lift * .74), (.86, lift * .26), (1, 0, "i")], k)
    a = curve([(0, -38), (.28, -72), (.62, -22), (.88, 14), (1, 10)], k)
    return float(x), float(y), float(a)


def springs(drive, count, stiff=(120, 85, 60, 45), damp=9.0, gain=1.0, flutter=0.0, cycles=1, loop=False):
    """몸이 움직인 뒤 늦게 따라오는 사슬. drive: 프레임별 (앞뒤, 위아래) 위치. 프레임별 각도 목록을 돌려준다."""
    d = np.asarray(drive, float)
    n = len(d)
    reps = 5 if loop else 1
    seq = np.concatenate([d] * reps)
    if loop:
        acc = np.array([np.roll(d, -1, 0)[i % n] - 2 * d[i % n] + np.roll(d, 1, 0)[i % n] for i in range(n * reps)]) * FPS ** 2
    else:
        pad = np.concatenate([seq[:1], seq, seq[-1:]])
        acc = (pad[2:] - 2 * pad[1:-1] + pad[:-2]) * FPS ** 2
    th, om = np.zeros(count), np.zeros(count)
    out = []
    for f in range(len(seq)):
        for s in range(6):
            tt = (f + s / 6) / n * cycles * 2 * np.pi
            for i in range(count):
                k = stiff[min(i, len(stiff) - 1)]
                want = flutter * (1 + i * .55) * np.sin(tt - i * 1.05)
                push = gain * (.018 * acc[f, 0] * .35 + .030 * acc[f, 1]) * (1 + .4 * i)
                lag = (th[i - 1] * .55 if i else 0)
                om[i] += (-k * (th[i] - want - lag) - damp * om[i] - push) / (FPS * 6)
                th[i] += om[i] / (FPS * 6)
        out.append(np.clip(th, -38, 38).copy())
    return out[-n:]


def bake(p, name, height, foot, anims, **points):
    """points: 게임에 알려 줄 지점 (기준 그림 좌표). 발 기준으로 바꿔 저장한다."""
    r = p.art
    r.extra = {k: [float(v[0] - foot[0]), float(v[1] - foot[1])] for k, v in points.items()}
    r.art_height = height
    for key, (fs, fps, loop, hit) in anims.items():
        r.add(key, fs, fps, loop, hit)
    r.export(name, (foot[0] - r.x0, foot[1] - r.y0))


def tween(keys, f):
    return {k: float(curve(v, f)) for k, v in keys.items()}


BOOT = [(788, 884), (812, 883), (819, 898), (840, 911), (839, 918), (781, 918), (779, 904)]


def dissolve(art, frame, t):
    fine = cv2.resize(np.random.default_rng(1).random((art.h // 3 + 2, art.w // 5 + 2)).astype(np.float32), (art.w, art.h), interpolation=cv2.INTER_CUBIC)
    n = fine * .5 + art.grain * .3 + cv2.GaussianBlur(art.grain, (0, 0), 9) * 1.4
    n = (n - n.min()) / np.ptp(n)
    keep = smooth(t * 1.25 - .22, t * 1.25, n)[..., None]
    up = art.warp(frame, lambda x, y: (np.zeros_like(x) + 30 * t * np.sin(y / 17), -50 * t * art.grain))
    edge = np.dstack([np.zeros((art.h, art.w, 3), np.float32) + .05, np.ones((art.h, art.w), np.float32)]) * up[..., 3:]
    mix = smooth(0, .5, t)
    return (up * (1 - mix * .6) + edge * mix * .6) * keep
