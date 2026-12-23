"""한 장짜리 그림을 파츠로 나눠 관절 애니메이션 프레임을 굽는 공용 도구.

각도는 도 단위이고 반시계 방향이 +. 오른쪽을 보는 캐릭터의 늘어진 팔다리는 +가 앞이다.
"""
import json
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
INK = (18, 22, 52)


def sin(turn):
    return float(np.sin(turn * 2 * np.pi))


def cos(turn):
    return float(np.cos(turn * 2 * np.pi))


def ease(points, t):
    """[(시간, 값)...] 사이를 부드럽게 잇는다."""
    for (t0, a), (t1, b) in zip(points, points[1:]):
        if t <= t1:
            k = 0.0 if t1 == t0 else np.clip((t - t0) / (t1 - t0), 0, 1)
            k = k * k * (3 - 2 * k)
            return a + (b - a) * k
    return points[-1][1]


class Rig:
    def __init__(self, source, margin, scale=1.0):
        image = cv2.imread(str(ROOT / source), cv2.IMREAD_UNCHANGED)
        image = cv2.cvtColor(image, cv2.COLOR_BGRA2RGBA).astype(np.float32) / 255
        self.m, self.scale, self.art_height = margin, scale, image.shape[0]
        self.art = np.pad(image, ((margin, margin), (margin, margin), (0, 0)))
        self.art[..., :3] *= self.art[..., 3:]
        self.h, self.w = self.art.shape[:2]
        self.anims = {}

    # ---- 파츠 만들기 ----
    def empty(self):
        return np.zeros_like(self.art)

    def mask(self, points, soft=True):
        big = np.zeros((self.h, self.w), np.uint8)
        cv2.fillPoly(big, [np.int32(np.array(points) + self.m)], 255, cv2.LINE_AA if soft else cv2.LINE_8)
        return big.astype(np.float32)[..., None] / 255

    def cut(self, points):
        return self.art * self.mask(points)

    def rest(self, *polygons):
        """주어진 영역을 뺀 나머지"""
        out = self.art.copy()
        for points in polygons:
            out *= 1 - self.mask(points)
        return self.clean(out)

    def clean(self, layer, keep=900):
        """잘라 낸 자리에 남은 작은 조각을 지운다."""
        solid = (layer[..., 3] > 0.45).astype(np.uint8)
        solid = cv2.morphologyEx(solid, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        _, labels, stats, _ = cv2.connectedComponentsWithStats(solid)
        good = np.isin(labels, [i for i in range(1, len(stats)) if stats[i, cv2.CC_STAT_AREA] >= keep]).astype(np.uint8)
        near = cv2.dilate(good, np.ones((13, 13), np.uint8))
        return layer * near[..., None].astype(np.float32)

    def paint(self, layer, points, color, outline=0, ink=INK, closed=True):
        pts = [np.int32((np.array(points, np.float32) + self.m) * 8)]
        rgba = np.zeros((self.h, self.w, 4), np.uint8)
        cv2.fillPoly(rgba, pts, (*color, 255), cv2.LINE_AA, 3)
        if outline:
            cv2.polylines(rgba, pts, closed, (*ink, 255), outline, cv2.LINE_AA, 3)
        self._over(layer, rgba)

    def capsule(self, layer, a, b, width, color, outline=5, width_b=None):
        a, b = np.array(a, float), np.array(b, float)
        for grow, tone in ((outline, INK), (0, color)):
            if grow == 0 and tone is INK:
                continue
            rgba = np.zeros((self.h, self.w, 4), np.uint8)
            n = max(24, int(np.hypot(*(b - a)) / 2))
            for i in range(n + 1):
                p = a + (b - a) * i / n
                r = (width + ((width_b or width) - width) * i / n) / 2 + grow
                cv2.circle(rgba, tuple(np.int32((p + self.m) * 8)), int(r * 8), (*tone, 255), -1, cv2.LINE_AA, 3)
            self._over(layer, rgba)

    def line(self, layer, a, b, width, color=INK):
        rgba = np.zeros((self.h, self.w, 4), np.uint8)
        cv2.line(rgba, tuple(np.int32((np.array(a) + self.m) * 8)), tuple(np.int32((np.array(b) + self.m) * 8)),
                 (*color, 255), width, cv2.LINE_AA, 3)
        self._over(layer, rgba)

    def _over(self, layer, rgba):
        top = rgba.astype(np.float32) / 255
        # cv2는 색을 섞지 않은 채 가장자리를 그리므로 알파로 정리한다.
        alpha = top[..., 3:]
        layer[:] = top * 1.0 * (alpha > 0) + layer * (1 - alpha)

    # ---- 변환 ----
    def turn(self, pivot, angle, move=(0, 0), stretch=(1, 1)):
        px, py = pivot[0] + self.m, pivot[1] + self.m
        r = np.vstack([cv2.getRotationMatrix2D((px, py), angle, 1), [0, 0, 1]])
        s = np.array([[stretch[0], 0, px * (1 - stretch[0])], [0, stretch[1], py * (1 - stretch[1])], [0, 0, 1]])
        t = np.array([[1, 0, move[0]], [0, 1, move[1]], [0, 0, 1.0]])
        return t @ r @ s

    def point(self, matrix, p):
        out = matrix @ np.array([p[0] + self.m, p[1] + self.m, 1])
        return out[:2] - self.m

    def warp(self, layer, field):
        """field(x, y) -> (dx, dy): 그림의 각 지점이 얼마나 움직일지"""
        y, x = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        dx, dy = field(x - self.m, y - self.m)
        return cv2.remap(layer, np.float32(x - dx), np.float32(y - dy), cv2.INTER_LINEAR)

    # ---- 프레임 ----
    def compose(self, parts, matrix=None):
        """parts: [(레이어, 행렬 또는 None)] 뒤에서 앞 순서"""
        out = self.empty()
        matrix = np.eye(3) if matrix is None else matrix
        for layer, m in parts:
            full = matrix if m is None else matrix @ m
            if not np.allclose(full, np.eye(3)):
                layer = cv2.warpAffine(layer, full[:2], (self.w, self.h), flags=cv2.INTER_LINEAR)
            out = layer + out * (1 - layer[..., 3:])
        return out

    def ground(self, frame, y, lift=0):
        """가장 아래 픽셀이 바닥에 닿게 맞춘다."""
        rows = np.where((frame[..., 3] > 0.5).sum(1) > 3)[0]
        shift = y + self.m - rows.max() - lift
        return cv2.warpAffine(frame, np.float32([[1, 0, 0], [0, 1, shift]]), (self.w, self.h))

    def add(self, name, frames, fps, loop, hit=-1):
        self.anims[name] = dict(frames=frames, fps=fps, loop=loop, hit=hit)

    def export(self, name, foot):
        """모든 동작을 한 장의 시트로 저장한다. 행은 동작, 열은 프레임."""
        s = self.scale
        small = {}
        for key, anim in self.anims.items():
            # 되풀이해 쓰는 프레임은 한 번만 줄이고 시트에도 한 번만 싣는다.
            once = {id(f): f if s == 1 else cv2.resize(f, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) for f in anim["frames"]}
            small[key] = [once[id(f)] for f in anim["frames"]]
        seen = np.max([f[..., 3] for fs in small.values() for f in fs], axis=0) > 0.02
        ys, xs = np.where(seen)
        x0, x1, y0, y1 = xs.min() - 2, xs.max() + 3, ys.min() - 2, ys.max() + 3
        x0, y0 = max(0, x0), max(0, y0)
        cw, ch = int(min(x1, seen.shape[1]) - x0), int(min(y1, seen.shape[0]) - y0)
        # 빈 곳을 잘라 낸 프레임을 4096 너비 안에 차곡차곡 채운다.
        info = dict(size=[cw, ch], height=self.art_height * s, foot=[float((foot[0] + self.m) * s - x0), float((foot[1] + self.m) * s - y0)], anims={})
        placed, x, y, row_h, page = [], 0, 0, 0, 0
        for key, frames in small.items():
            a = self.anims[key]
            regions, done = [], {}
            for f in frames:
                same = id(f)
                if same in done:
                    regions.append(done[same])
                    continue
                f = f[y0:y0 + ch, x0:x0 + cw]
                fy, fx = np.where(f[..., 3] > 0.02)
                l, t, w, h = int(fx.min()), int(fy.min()), int(np.ptp(fx)) + 1, int(np.ptp(fy)) + 1
                if x + w > 4096:
                    x, y, row_h = 0, y + row_h + 2, 0
                if y + h > 4096:
                    x, y, row_h, page = 0, 0, 0, page + 1
                placed.append((page, x, y, f[t:t + h, l:l + w]))
                regions.append([x, y, w, h, l, t, page])
                done[same] = regions[-1]
                x, row_h = x + w + 2, max(row_h, h)
            info["anims"][key] = dict(fps=a["fps"], loop=a["loop"], hit=a["hit"], frames=regions)
        out = ROOT / "assets/sprites"
        out.mkdir(parents=True, exist_ok=True)
        info["pages"] = page + 1
        info.update(getattr(self, "extra", {}))
        for n in range(page + 1):
            here = [q[1:] for q in placed if q[0] == n]
            # 폰에서 압축해 쓰려면 가로세로가 4의 배수여야 한다.
            up = lambda n: (n + 3) // 4 * 4
            sheet = np.zeros((up(max(q[1] + q[2].shape[0] for q in here)), up(max(q[0] + q[2].shape[1] for q in here)), 4), np.float32)
            for px, py, f in here:
                sheet[py:py + f.shape[0], px:px + f.shape[1]] = f
            alpha = np.maximum(sheet[..., 3:], 1e-4)
            sheet[..., :3] = np.clip(sheet[..., :3] / alpha, 0, 1)
            cv2.imwrite(str(out / f"{name}{'' if n == 0 else f'_{n + 1}'}.png"), cv2.cvtColor(np.uint8(np.round(sheet * 255)), cv2.COLOR_RGBA2BGRA))
        (out / f"{name}.json").write_text(json.dumps(info))
        print(f"{name}: 프레임 {cw}x{ch}, 시트 {page + 1}장", {k: len(v["frames"]) for k, v in info["anims"].items()})


def run_leg(turn, swing=36, bend=62, bias=6):
    """달리기 한 걸음에서 허벅지와 무릎 각도"""
    thigh = bias + swing * cos(turn)
    knee = -(10 + bend * max(0.0, -sin(turn)) ** 0.8 + 14 * max(0.0, sin(turn)))
    return thigh, knee
