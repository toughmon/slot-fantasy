"""컨셉아트용 3D 모델링 도구: 거리 함수(SDF)를 메시로 바꾸고, 천과 나무줄기 같은 곡면을 만든다."""
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import trimesh
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates
from skimage import measure

RNG = np.random.default_rng(7)
_VOL = RNG.random((64, 64, 64)).astype(np.float32)


def V(*a):
    return np.array(a, np.float32)


def unit(v):
    v = np.asarray(v, np.float32)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def noise(p, f=1.0, octaves=1):
    out, amp, total = 0, 1.0, 0
    p = np.asarray(p, np.float32) * f
    for _ in range(octaves):
        q = np.moveaxis(p, -1, 0)
        i = np.floor(q)
        t = q - i
        out = out + amp * map_coordinates(_VOL, i + t * t * (3 - 2 * t), order=1, mode="grid-wrap")
        total += amp
        amp *= 0.5
        p = p * 2.03 + 11.3
    return out / total


def ridge(p, f=1.0, octaves=1):
    return 1 - np.abs(noise(p, f, octaves) * 2 - 1)


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def union(*ds, k=0.0):
    out = ds[0]
    for d in ds[1:]:
        out = smin(out, d, k) if k > 0 else np.minimum(out, d)
    return out


def ball(p, c, r):
    return np.linalg.norm(p - c, axis=-1) - r


def cone(p, a, b, ra, rb=None):
    rb = ra if rb is None else rb
    a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
    ab = b - a
    t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(p - a - t[..., None] * ab, axis=-1) - (ra + (rb - ra) * t)


def egg(q, r):
    r = np.asarray(r, np.float32)
    k0 = np.linalg.norm(q / r, axis=-1)
    k1 = np.linalg.norm(q / (r * r), axis=-1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)


def box(q, half, r=0.0):
    d = np.abs(q) - (np.asarray(half, np.float32) - r)
    return np.linalg.norm(np.maximum(d, 0), axis=-1) + np.minimum(d.max(-1), 0) - r


class Frame:
    """뼈대 좌표계. y는 a에서 b 쪽, x는 앞쪽."""

    def __init__(self, a, b, front=(1, 0, 0)):
        self.o = np.asarray(a, np.float32)
        d = np.asarray(b, np.float32) - self.o
        self.L = float(np.linalg.norm(d))
        y = d / self.L
        f = np.asarray(front, np.float32)
        x = unit(f - y * (f @ y))
        self.R = np.stack([x, y, np.cross(x, y)]).astype(np.float32)

    def __call__(self, p):
        return (p - self.o) @ self.R.T

    def out(self, q):
        return np.asarray(q, np.float32) @ self.R + self.o


def loft(q, ys, rx, rz, ox=None, oz=None, r=0.008, sq=2.0, grow=0.0):
    """높이별 반지름을 이은 타원 기둥."""
    y = np.clip(q[..., 1], ys[0], ys[-1])
    cx = PchipInterpolator(ys, rx)(y).astype(np.float32) + grow
    cz = PchipInterpolator(ys, rz)(y).astype(np.float32) + grow
    x = q[..., 0] - (PchipInterpolator(ys, ox)(y).astype(np.float32) if ox is not None else 0)
    z = q[..., 2] - (PchipInterpolator(ys, oz)(y).astype(np.float32) if oz is not None else 0)
    k = (np.abs(x / cx) ** sq + np.abs(z / cz) ** sq) ** (1 / sq)
    side = (k - 1) * np.minimum(cx, cz) + r
    cap = np.maximum(ys[0] - q[..., 1], q[..., 1] - ys[-1]) + r - grow
    return np.hypot(np.maximum(side, 0), np.maximum(cap, 0)) + np.minimum(np.maximum(side, cap), 0) - r


def lames(y, period, step):
    """겹친 철판 모양의 단차."""
    return -step * ((y / period) % 1.0)


def solid(f, lo, hi, v, margin=0.0):
    """거리 함수를 메시로 바꾼다. 표면 근처 블록만 계산한다."""
    B = 12
    lo, hi = np.asarray(lo, np.float32), np.asarray(hi, np.float32)
    nb = (np.ceil((hi - lo) / v).astype(int) + B) // B
    ii = np.stack(np.meshgrid(*[np.arange(n) for n in nb], indexing="ij"), -1)
    centers = lo + (ii * B + (B - 1) / 2) * v
    dc = f(centers.reshape(-1, 3).astype(np.float32)).reshape(nb)
    vol = np.broadcast_to(dc[..., None, None, None], (*nb, B, B, B)).astype(np.float32).copy()
    near = np.argwhere(np.abs(dc) < B * v * 1.7 + margin)
    o = np.stack(np.meshgrid(*[np.arange(B)] * 3, indexing="ij"), -1).reshape(-1, 3) * v
    for s in range(0, len(near), 200):
        b = near[s:s + 200]
        pts = (lo + b[:, None] * B * v + o[None]).reshape(-1, 3).astype(np.float32)
        vol[b[:, 0], b[:, 1], b[:, 2]] = f(pts).reshape(-1, B, B, B)
    vol = vol.transpose(0, 3, 1, 4, 2, 5).reshape(nb * B)
    vol = np.pad(vol, 1, constant_values=1.0)
    vs, fs, _, _ = measure.marching_cubes(vol, 0.0, gradient_direction="ascent")
    m = trimesh.Trimesh((vs - 1) * v + lo, fs, process=False)
    if m.volume < 0:
        m.invert()
    return m


def spline(points, n):
    points = np.asarray(points, float)
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    t /= t[-1]
    from scipy.interpolate import CubicSpline
    return CubicSpline(t, points)(np.linspace(0, 1, n))


def grid_faces(n, m, wrap=False):
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m if wrap else m - 1), indexing="ij")
    k = (j + 1) % m
    a, b, c, d = i * m + j, i * m + k, (i + 1) * m + j, (i + 1) * m + k
    return np.concatenate([np.stack([a, c, b], -1).reshape(-1, 3), np.stack([b, c, d], -1).reshape(-1, 3)])


def tube(path, radii, seg=16, bark=0.0, bark_f=3.0, lobes=None, seed=0.0):
    """줄기, 가지, 머리카락용 관."""
    path = np.asarray(path, float)
    n = len(path)
    radii = np.broadcast_to(np.asarray(radii, float), n)
    tan = unit(np.gradient(path, axis=0)).astype(float)
    up = np.array([0.0, 0, 1]) if abs(tan[0][2]) < 0.9 else np.array([1.0, 0, 0])
    u = np.cross(tan[0], up)
    u /= np.linalg.norm(u)
    us = []
    for t in tan:
        u = u - t * (u @ t)
        u /= np.linalg.norm(u)
        us.append(u)
    us = np.array(us)
    ws = np.cross(tan, us)
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    ring = us[:, None] * np.cos(a)[None, :, None] + ws[:, None] * np.sin(a)[None, :, None]
    r = np.repeat(radii[:, None], seg, 1)
    if lobes is not None:
        r = r * lobes(a[None], np.arange(n)[:, None] / (n - 1))
    if bark > 0:
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
        q = np.stack([np.cos(a)[None] * bark_f + seed, np.repeat(s[:, None], seg, 1) * 0.5, np.sin(a)[None] * bark_f * np.ones((n, 1))], -1) if False else \
            np.stack([np.broadcast_to(np.cos(a) * bark_f + seed, (n, seg)), np.repeat(s[:, None] * 0.7, seg, 1), np.broadcast_to(np.sin(a) * bark_f, (n, seg))], -1)
        r = r * (1 + bark * (ridge(q + noise(q, 0.7)[..., None] * 1.5, 1.0, 3) - 0.6) * 2)
    verts = path[:, None] + ring * r[..., None]
    m = trimesh.Trimesh(verts.reshape(-1, 3), grid_faces(n, seg, True), process=False)
    if m.volume < 0:
        m.invert()
    return m


def sheet(fn, n, m, keep=None):
    """fn(u, v)가 돌려주는 점으로 천을 만든다. u는 폭, v는 길이."""
    v, u = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing="ij")
    pts = fn(u, v)
    faces = grid_faces(n, m)
    if keep is not None:
        ok = keep(u, v).reshape(-1)
        faces = faces[ok[faces].all(1)]
    return trimesh.Trimesh(pts.reshape(-1, 3), faces, process=False)


def join(meshes):
    return trimesh.util.concatenate(list(meshes))


def export(path, parts):
    """parts: {재질__이름: 메시 또는 (함수, lo, hi, 해상도[, 변환])}"""
    def run(item):
        key, p = item
        if isinstance(p, tuple):
            frame = p[4] if len(p) > 4 and isinstance(p[4], Frame) else None
            m = solid(*p[:4], *([] if frame else p[4:]))
            if frame:
                m.vertices = frame.out(m.vertices)
            p = m
        return key, p
    scene = trimesh.Scene()
    with ThreadPoolExecutor(8) as ex:
        done = list(ex.map(run, parts.items()))
    tris = 0
    for key, m in done:
        m.vertex_normals
        tris += len(m.faces)
        scene.add_geometry(m, node_name=key, geom_name=key)
    scene.export(str(path), include_normals=True)
    print(f"{path}: {tris // 1000}k tris")
