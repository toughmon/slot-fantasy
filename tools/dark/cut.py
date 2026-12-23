"""기준 그림(design/dark)에서 배경 층, 화면 요소, 슬롯 그림, 이펙트를 만들어 assets/images에 넣는다.

실행: uv run --with numpy --with opencv-python-headless python tools/dark/cut.py
"""
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SRC, OUT = ROOT / "design/dark", ROOT / "assets/images"
rng = np.random.default_rng(3)


def load(name):
    return cv2.imread(str(SRC / name), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255


def save(name, rgb, a):
    a = np.clip(a, 0, 1)
    if name.startswith("backgrounds/"):
        a[-2:] = 0  # 반복 텍스처의 아래쪽 줄이 위쪽에 비치지 않게 한다.
    cv2.imwrite(str(OUT / f"{name}.png"), np.uint8(np.round(np.dstack([np.clip(rgb, 0, 1), a]) * 255)))


def step(lo, hi, x):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def noise(h, w, cell, octaves=4):
    out, amp, total = np.zeros((h, w), np.float32), 1.0, 0
    for _ in range(octaves):
        cy, cx = (cell if isinstance(cell, tuple) else (cell, cell))
        g = rng.random((int(h / cy) + 3, int(w / cx) + 3)).astype(np.float32)
        out += amp * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)
        total += amp
        amp *= .5
        cell = (max(2, cy / 2), max(2, cx / 2))
    return out / total


def unmix(front, back, lo, hi):
    """배경과 다른 만큼만 불투명하게 떼어 낸다."""
    a = step(lo, hi, np.abs(front - back).max(2))
    rgb = (front - (1 - a[..., None]) * back) / np.maximum(a, .08)[..., None]
    return np.clip(rgb, 0, 1), a


def loop(rgb, a, over):
    """오른쪽 끝을 왼쪽 끝에 겹쳐 좌우가 이어지게 한다."""
    w = rgb.shape[1] - over
    k = step(0, 1, np.linspace(0, 1, over))[None, :, None]
    p = np.dstack([rgb * a[..., None], a])
    p[:, :over] = p[:, :over] * k + p[:, w:] * (1 - k)
    p = p[:, :w]
    return p[..., :3] / np.maximum(p[..., 3:], 1e-3), p[..., 3]


ref, clean, far = load("reference.png")[..., :3], load("layers/clean.png")[..., :3], load("layers/far.png")[..., :3]
H, W = ref.shape[:2]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

# ---- 먼 층: 성과 안개 ----
fog = np.array([.50, .465, .445], np.float32)
sky = cv2.GaussianBlur(far, (0, 0), 60)
f = far + (np.array([.56, .52, .50]) - sky) * step(260, 0, np.abs(xx - 330))[..., None] * step(760, 200, yy)[..., None] * .25
k = step(560, 860, yy + 60 * (noise(H, W, 180) - .5))[..., None]
f = f * (1 - k) + fog * (.86 + .28 * noise(H, W, (60, 260))[..., None]) * k
# 회색으로 메워진 곳에 원본의 푸른 안개와 양피지 빛을 되살린다.
cloud = noise(H, W, (150, 230), 5)[..., None]
flat = 1 - step(.02, .10, f.max(2) - f.min(2))[..., None] * .6
blue, sand = np.array([.62, .50, .46], np.float32), np.array([.52, .60, .66], np.float32)
warm = step(.46, .62, noise(H, W, (260, 330), 3))[..., None]
lum = (f @ np.array([.11, .59, .30], np.float32))[..., None]
f = f * (1 - .62 * flat) + lum * 1.9 * (blue * (1 - warm) + sand * warm) * .62 * flat
f = np.clip((f - .44) * 1.22 + .44, 0, 1) * (.74 + .50 * cloud)
save("backgrounds/far", *loop(f, np.ones((H, W), np.float32), 300))

# ---- 가운데 층: 앞쪽 나무, 등불, 담장 ----
area = cv2.GaussianBlur(cv2.dilate(load("layers/tree_mask.png"), np.ones((9, 9))), (0, 0), 6)
rgb, a = unmix(clean, far, .05, .20)
a = np.maximum(a, step(.20, .10, clean.max(2)) * step(700, 600, yy)) * area
lum = clean.max(2)
a *= 1 - step(.32, .50, lum) * (1 - step(.05, .16, clean[..., 2] - clean[..., 0]))
a *= step(860, 640, yy + 120 * (noise(H, W, 90) - .5))
rgb = np.where(a[..., None] > .9, clean, rgb)
strip = 250
m = np.dstack([rgb * a[..., None], a])
# 뒤집은 쪽은 세로로 늘려 좌우 대칭이 드러나지 않게 한다.
other = cv2.resize(m[:, :strip + 70], (strip + 70, int(H * 1.27)), interpolation=cv2.INTER_LANCZOS4).clip(0, 1)[int(H * .19):int(H * .19) + H][:, ::-1]
other[..., :] *= step(860, 640, yy[:, :strip + 70])[..., None]
mirror = other[:, 70:] * step(0, 80, np.arange(strip))[None, :, None]
k = step(110, 0, xx[:, :110])[..., None]
m[:, :110] = m[:, :110] * (1 - k) + other[:, ::-1][:, :110] * k
for part, dist in ((m[:, :190], xx[:, :190]), (mirror[:, -190:], xx[:, :190][:, ::-1])):
    # 줄기 안쪽에 비친 밝은 하늘 조각을 어둡게 눌러 나무껍질로 만든다.
    inside = step(190, 110, dist) * step(560, 420, yy[:, :190])
    bark = np.minimum(part[..., :3], .085 + .05 * noise(H, 190, (26, 5))[..., None])
    part[..., :3] = part[..., :3] * (1 - inside[..., None]) + bark * inside[..., None]
    part[..., 3] = np.maximum(part[..., 3], inside)
lap = 150
tile = np.zeros((H, W + strip - lap, 4), np.float32)
tile[:, :W] = m * step(0, 60, W - xx)[..., None]
tile[:, -strip:] = mirror + tile[:, -strip:] * (1 - mirror[..., 3:])
save("backgrounds/mid", tile[..., :3] / np.maximum(tile[..., 3:], 1e-3), tile[..., 3])

# ---- 땅 ----
top = 770
g = clean[top:].copy()
yg = yy[top:]
# 지운 자리가 밋밋하므로 결이 살아 있는 길 부분을 겹친다.
tex = clean[880:1000, 860:1440]
rep = np.concatenate([tex, tex[:, ::-1], tex, tex[:, ::-1]], 1)[:, :W]
rep = cv2.resize(rep, (W, 150), interpolation=cv2.INTER_LANCZOS4)
band = np.zeros_like(g)
band[75:225] = rep
mk = np.zeros(g.shape[:2], np.float32)
mk[75:225] = 1
mk = cv2.GaussianBlur(mk, (0, 0), 14) * step(75, 110, yg - top) * .72 * (.55 + .7 * noise(*mk.shape, 130)) * (1 - step(850, 950, xx[top:]) * step(1480, 1380, xx[top:]))
g = g * (1 - mk[..., None]) + band * mk[..., None]
shade = step(1080, 960, yg)[..., None]
g *= .62 + .42 * shade
a = step(808, 892, yg + 74 * (noise(*g.shape[:2], (26, 60)) - .5))
save("backgrounds/ground", *loop(g, a, 320))

# ---- 재화와 버튼 ----
parts = {k: load(f"parts/{k}.png") for k in ("sword", "coin", "stone", "gem_full", "gem_empty", "bar_sword", "potion_raw", "chest_raw")}


def trim(p, pad=2):
    y, x = np.where(p[..., 3] > .05)
    return p[max(0, y.min() - pad):y.max() + pad + 1, max(0, x.min() - pad):x.max() + pad + 1]


def put(name, p):
    save(name, p[..., :3], p[..., 3])


for k in ("coin", "stone", "bar_sword"):
    put(f"hud/{k}", trim(parts[k]))
full = trim(parts["gem_full"])
put("hud/gem_full", full)
e = parts["gem_empty"]
h, w = e.shape[:2]
gy, gx = np.mgrid[0:h, 0:w]
e[..., 3] = step(1.04, .94, np.abs(gx - (1006.5 - 984) * 2) / 35 + np.abs(gy - (366 - 338) * 2) / 48)
put("hud/gem_empty", trim(e))


def round_button(name, cx, cy, r, label=None):
    s = 2
    x0, y0, x1, y1 = cx - r - 8, max(0, cy - r - 8), cx + r + 8, cy + r + (22 if label else 8)
    c = cv2.resize(ref[y0:y1, x0:x1], None, fx=s, fy=s, interpolation=cv2.INTER_LANCZOS4)
    h, w = c.shape[:2]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.hypot(x - (cx - x0) * s, y - (cy - y0) * s) / s + 5 * (noise(h, w, 22) - .5)
    a = step(r + 4, r - 1, d)
    if label:
        lx0, ly0, lx1, ly1 = [(v - o) * s for v, o in zip(label, (x0, y0, x0, y0))]
        text = c.max(2) * (x > lx0) * (x < lx1) * (y > ly0) * (y < ly1)
        ink = cv2.dilate(np.float32(text > .5), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
        a = np.maximum(a, cv2.GaussianBlur(ink, (0, 0), 3))
    save(name, c, a)


round_button("hud/button_settings", 1850, 60, 53)
round_button("hud/button_upgrade", 1518, 984, 58, (1485, 1022, 1552, 1060))
round_button("hud/button_equipment", 1669, 984, 58, (1636, 1022, 1702, 1060))
round_button("hud/button_slot", 1823, 984, 58, (1788, 1022, 1858, 1060))


def stroke(name, w, h, gold=True):
    """먹 붓자국 바탕"""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    streak = noise(h, w, (3, 90)) - .5
    edge = np.abs(y - h / 2) / (h / 2) + .75 * streak + .25 * (noise(h, w, 14) - .5)
    a = step(1.0, .72, edge) * step(-6, 26, x + 70 * streak) * step(w, w * .62, x + 260 * streak) * .90
    rgb = np.ones((h, w, 3), np.float32) * np.array([.055, .045, .042])
    if gold:
        for at in (h * .10, h * .90):
            line = step(1.6, .4, np.abs(y - at - 2.5 * np.sin(x / 37 + at))) * step(w * .9, w * .3, x) * (noise(h, w, (3, 40)) > .42) * .75
            rgb = rgb * (1 - line[..., None]) + np.array([.33, .52, .66]) * line[..., None]
            a = np.maximum(a, line)
    save(name, rgb, a)


stroke("hud/stroke", 620, 116)

# ---- 진행 막대 ----
bar = ref[80:100, 960:1122]
bar = np.concatenate([bar[:, ::-1], bar], 1)
h, w = bar.shape[:2]
y, x = np.mgrid[0:h, 0:w].astype(np.float32)
save("hud/bar_back", bar, step(h / 2, h / 2 - 3, np.abs(y - h / 2 + .5) + 2.5 * (noise(h, w, 12) - .5)) * step(0, 8, np.minimum(x, w - 1 - x)))
red = ref[84:96, 800:950]
red = np.concatenate([red, red[:, ::-1]], 1)
save("hud/bar_fill", red, np.ones(red.shape[:2]))

# ---- 슬롯 그림 (200x400, 화면에서는 절반 크기) ----
paper = noise(400, 200, 3, 2)


def symbol(name, p, size, shift=(0, 0), tone=1.0):
    p = trim(p)
    k = min(size[0] / p.shape[1], size[1] / p.shape[0])
    q = np.dstack([p[..., :3] * p[..., 3:], p[..., 3]])
    q = cv2.resize(q, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LANCZOS4)
    c = np.zeros((400, 200, 4), np.float32)
    y0, x0 = (400 - q.shape[0]) // 2 + shift[1], (200 - q.shape[1]) // 2 + shift[0]
    c[y0:y0 + q.shape[0], x0:x0 + q.shape[1]] = q
    rgb = c[..., :3] / np.maximum(c[..., 3:], 1e-3) * tone * (.90 + .20 * paper[..., None])
    save(f"symbols/{name}", rgb, c[..., 3])


def cutout(name, box, polygon):
    p = load(f"cutouts/{name}.png")
    x0, y0 = box
    big = cv2.resize(p, None, fx=3, fy=3, interpolation=cv2.INTER_LANCZOS4).clip(0, 1)
    m = np.zeros(big.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.int32([((x - x0) * 3, (y - y0) * 3) for x, y in polygon])], 255, cv2.LINE_AA)
    big[..., 3] *= m / 255
    return big


symbol("sword", parts["sword"], (190, 384))
staff = cutout("mage", (100, 430), [(396, 486), (462, 486), (462, 548), (432, 570), (428, 596), (408, 632), (396, 640), (384, 632), (398, 596), (396, 540)])
# 손에 가린 아래쪽 자루는 보이는 부분을 이어 붙인다.
sh = np.zeros((680, big_w := staff.shape[1], 4), np.float32)
sh[:staff.shape[0] if staff.shape[0] < 680 else 680] = staff[:680]
shaft = cutout("mage", (100, 430), [(384, 652), (396, 657), (362, 742), (348, 742), (366, 690)])
y, x = np.where(shaft[..., 3] > .1)
piece = shaft[y.min():y.max(), x.min():x.max()]
ty, tx = (618 - 430) * 3, (393 - 100) * 3
hh, ww = min(piece.shape[0], 1200 - ty), piece.shape[1]
canvas = np.zeros((ty + hh + 4, staff.shape[1], 4), np.float32)
canvas[ty:ty + hh, tx - ww + 14:tx + 14] = piece[:hh]
n = min(canvas.shape[0], staff.shape[0])
top_a = staff[:n, :, 3:]
canvas[:n] = np.dstack([staff[:n, :, :3] * top_a + canvas[:n, :, :3] * (1 - top_a), top_a + canvas[:n, :, 3:] * (1 - top_a)])
drip = noise(canvas.shape[0], canvas.shape[1], (60, 6))
canvas[..., 3] *= step(canvas.shape[0], canvas.shape[0] - 130, np.arange(canvas.shape[0])[:, None] + 160 * (drip - .5))
symbol("staff", canvas, (170, 390), tone=1.12)
bow = cutout("archer", (355, 565), [(612, 574), (624, 574), (622, 630), (616, 690), (603, 700), (590, 727), (584, 752), (560, 782), (536, 806), (526, 803), (546, 766), (566, 742), (576, 722), (586, 700), (604, 650), (604, 596)])
# 활을 쥔 손을 가죽 손잡이로 덮는다.
for i in range(60):
    t = i / 59
    px, py = (599 + (581 - 599) * t - 355) * 3, (694 + (724 - 694) * t - 565) * 3
    tone = .13 + .10 * (i % 10 > 4)
    cv2.circle(bow, (int(px), int(py)), 12, (tone * .75, tone * .95, tone * 1.25, 1), -1, cv2.LINE_AA)
cv2.line(bow, (int((615 - 355) * 3), int((582 - 565) * 3)), (int((533 - 355) * 3), int((802 - 565) * 3)), (.12, .13, .15, 1), 2, cv2.LINE_AA)
symbol("bow", bow, (176, 384), tone=1.15)
symbol("coin", parts["coin"], (176, 200))
symbol("potion", parts["potion_raw"], (186, 250), tone=.92)
symbol("chest", parts["chest_raw"], (198, 220), tone=.95)

# ---- 이펙트 ----
x0, y0, x1, y1 = 735, 484, 1072, 776
rgb, a = unmix(ref[y0:y1, x0:x1], clean[y0:y1, x0:x1], .10, .32)
blade = np.zeros(a.shape, np.uint8)
cv2.fillPoly(blade, [np.int32([(735 - x0, 560 - y0), (880 - x0, 640 - y0), (925 - x0, 684 - y0), (930 - x0, 702 - y0), (885 - x0, 776 - y0), (735 - x0, 776 - y0)])], 255)
a *= 1 - cv2.GaussianBlur(blade.astype(np.float32) / 255, (0, 0), 5)
sl = cv2.resize(np.dstack([rgb * a[..., None], a]), None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4).clip(0, 1)
save("effects/slash", sl[..., :3] / np.maximum(sl[..., 3:], 1e-3), sl[..., 3])
save("effects/whirl", sl[..., :3] / np.maximum(sl[..., 3:], 1e-3), sl[..., 3])

# 수정과 소용돌이
x0, y0, x1, y1 = 366, 446, 506, 594
c, b = ref[y0:y1, x0:x1], clean[y0:y1, x0:x1]
sy, sx = np.mgrid[0:c.shape[0], 0:c.shape[1]].astype(np.float32)
r = np.hypot(sx - 69, sy - 73)
light = step(.05, .30, (c - b).max(2)) * step(70, 58, r) * step(20, 30, r)
stf = np.zeros(light.shape, np.uint8)
cv2.fillPoly(stf, [np.int32([(396 - x0, 524 - y0), (418 - x0, 548 - y0), (460 - x0, 524 - y0), (460 - x0, 556 - y0), (434 - x0, 594 - y0), (396 - x0, 594 - y0)])], 255)
light *= 1 - cv2.GaussianBlur(np.float32(stf) / 255, (0, 0), 3)
save("effects/swirl", np.ones((*light.shape, 3)) * np.array([.98, .84, .88]), light * .9)
cr = cutout("mage", (100, 430), [(416, 488), (456, 488), (456, 540), (432, 548), (416, 536)])
cr = trim(cr)
cr = cv2.resize(np.dstack([cr[..., :3] * cr[..., 3:], cr[..., 3]]), None, fx=.62, fy=.62, interpolation=cv2.INTER_AREA)
big = cv2.resize(np.dstack([np.ones((*light.shape, 3)) * np.array([.98, .80, .86]) * light[..., None], light]), (240, 240), interpolation=cv2.INTER_LANCZOS4)
o = np.zeros((240, 240, 4), np.float32)
oy, ox = np.mgrid[0:240, 0:240].astype(np.float32)
halo = step(112, 10, np.hypot(ox - 120, oy - 120)) ** 1.6 * .75
o = np.dstack([np.ones((240, 240, 3)) * np.array([.95, .35, .52]) * halo[..., None], halo])
o = big + o * (1 - big[..., 3:])
h, w = cr.shape[:2]
t, l = 120 - h // 2, 120 - w // 2
o[t:t + h, l:l + w] = cr + o[t:t + h, l:l + w] * (1 - cr[..., 3:])
for name in ("bolt", "fireball"):
    save(f"effects/{name}", o[..., :3] / np.maximum(o[..., 3:], 1e-3), o[..., 3])


def arrow_art(w, h, shafts):
    c = np.zeros((h, w, 4), np.float32)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    trail = np.zeros((h, w), np.float32)
    for cy, x0, x1 in shafts:
        n = noise(h, w, (2, 70))
        trail = np.maximum(trail, step(9, 1, np.abs(y - cy) + 10 * (n - .45)) * step(x0 - 190, x0 + 90, x) * step(x1 - 10, x1 - 60, x) * .8)
    c[..., :3] = np.array([.90, .90, .88]) * trail[..., None]
    c[..., 3] = trail
    for cy, x0, x1 in shafts:
        ink = (.05, .05, .06, 1)
        cv2.line(c, (x0, cy), (x1 - 20, cy), ink, 5, cv2.LINE_AA)
        cv2.line(c, (x0 + 6, cy - 1), (x1 - 24, cy - 1), (.22, .32, .42, 1), 1, cv2.LINE_AA)
        cv2.fillPoly(c, [np.int32([(x1, cy), (x1 - 30, cy - 8), (x1 - 23, cy), (x1 - 30, cy + 8)])], ink, cv2.LINE_AA)
        cv2.line(c, (x1 - 26, cy - 3), (x1 - 5, cy), (.80, .78, .74, 1), 2, cv2.LINE_AA)
        for s in (-1, 1):
            cv2.fillPoly(c, [np.int32([(x0 + 34, cy), (x0 + 20, cy + s * 9), (x0 - 8, cy + s * 11), (x0 + 2, cy)])], (.36, .28, .26, 1), cv2.LINE_AA)
            cv2.polylines(c, [np.int32([(x0 + 34, cy), (x0 + 20, cy + s * 9), (x0 - 8, cy + s * 11), (x0 + 2, cy)])], True, ink, 1, cv2.LINE_AA)
    return c


a1 = arrow_art(330, 60, [(30, 170, 318)])
put("effects/arrow", a1)
v = arrow_art(470, 190, [(40, 250, 398), (95, 300, 448), (150, 230, 378)])
put("effects/volley", v)

# 메테오: 기존 그림을 어둡고 거친 톤으로
import subprocess
raw = subprocess.run(["git", "show", "HEAD:assets/images/effects/meteor.png"], cwd=ROOT, capture_output=True).stdout
raw = subprocess.run(["git", "lfs", "smudge"], cwd=ROOT, input=raw, capture_output=True).stdout
mt = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
h, w = mt.shape[:2]
l = mt[..., :3] @ np.array([.11, .59, .30], np.float32)
g = noise(h, w, 9) * .5 + noise(h, w, (4, 30)) * .5
rgb = l[..., None] * .55 + mt[..., :3] * .45
rgb = np.where(l[..., None] < .62, rgb * .42, (rgb * .55 + np.array([.62, .34, .44]) * .30)) * (.55 + .8 * g[..., None])
save("effects/meteor", rgb, mt[..., 3] * step(.16, .42, g + mt[..., 3] * .25))

# 흩날리는 낙엽
leaf = ref[848:882, 874:900]
save("effects/leaf", leaf * .9, step(.33, .20, leaf.max(2)) * step(16, 11, np.abs(np.mgrid[0:34, 0:26][0] - 17.0)))
print("완료")
