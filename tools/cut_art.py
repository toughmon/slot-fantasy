"""design/stitch 원본 그림을 오려 assets/images에 저장한다.

실행: uv run --with pillow --with numpy --with scipy python tools/cut_art.py
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "design/stitch"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "assets/images"
# 캐릭터와 몬스터는 tools/sprites에서 관절 애니메이션을 만들 원본으로만 쓴다.
CUTOUTS = ROOT / "design/cutouts"


def load(name):
    return np.asarray(Image.open(SRC / f"{name}.jpg").convert("RGB")).astype(np.float32)


def save(rgba, name, folder=None):
    path = (folder or OUT) / f"{name}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), "RGBA").save(path, optimize=True)
    print(f"{name:24s} {rgba.shape[1]}x{rgba.shape[0]}")


def key_out(im, reach=95, hole_diff=11, hole_mean=5.5, hole_area=60):
    """단색 배경을 투명하게 만든다. 외곽선 안쪽은 불투명하게 남기고 빛 번짐은 반투명으로 살린다.

    reach: 배경색과 이만큼까지 다른 색도 바깥으로 본다. 빛 번짐이 없는 그림은 작게 준다.
    """
    border = np.concatenate([im[:12].reshape(-1, 3), im[:, :12].reshape(-1, 3), im[:, -12:].reshape(-1, 3)])
    bg = np.median(border, axis=0)
    diff = np.abs(im - bg).max(2)
    passable = diff < reach
    labels, _ = nd.label(passable)
    edge = np.unique(np.concatenate([labels[0], labels[:len(im) // 3, 0], labels[:len(im) // 3, -1]]))
    outside = np.isin(labels, edge[edge > 0])
    # 활시위 안쪽처럼 외곽선에 둘러싸인 배경 구멍
    flat, count = nd.label((diff < hole_diff) & ~outside)
    if count:
        index = np.arange(1, count + 1)
        area = nd.sum(np.ones_like(diff), flat, index)
        mean = nd.mean(diff, flat, index)
        holes = np.isin(flat, index[(area > hole_area) & (mean < hole_mean)])
        outside |= nd.binary_dilation(holes, iterations=3) & (diff < reach)
    soft = nd.binary_dilation(outside, iterations=2)
    delta = im - bg
    room = np.where(delta > 0, 255 - bg, bg)
    alpha = np.clip((np.abs(delta) / room).max(2) * 1.12 - 0.07, 0, 1)
    # JPEG 압축으로 외곽선 바깥에 생긴 밝은 테두리를 지운다.
    near_ink = nd.binary_dilation(im.max(2) < 110, iterations=5)
    pale = (delta.min(2) > -6) & (np.ptp(delta, axis=2) < 22)
    alpha = np.where(near_ink & pale, 0, alpha)
    alpha = np.where(soft, alpha, 1.0)
    safe = np.maximum(alpha, 1e-3)[..., None]
    rgb = np.where(soft[..., None], np.clip((im - bg * (1 - safe)) / safe, 0, 255), im)
    return np.dstack([rgb, alpha * 255])


def from_black(im):
    """검은 배경의 빛 효과를 밝기만큼 불투명하게 만든다."""
    alpha = np.clip(im.max(2) / 255 * 1.25 - 0.06, 0, 1)
    return np.dstack([np.clip(im / np.maximum(im.max(2, keepdims=True) / 255, 0.04), 0, 255), alpha * 255])


def trim(rgba, pad=6):
    solid = nd.binary_opening(rgba[..., 3] > 40, iterations=2)
    ys, xs = np.where(nd.binary_dilation(solid, iterations=14) & (rgba[..., 3] > 24))
    crop = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return np.pad(crop, ((pad, pad), (pad, pad), (0, 0)))


def square(rgba, size):
    h, w = rgba.shape[:2]
    out = np.zeros((size, size, 4), np.float32)
    y, x = (size - h) // 2, (size - w) // 2
    out[y:y + h, x:x + w] = rgba
    return out


def split(rgba, cuts):
    """가로로 늘어선 그림을 원본 너비 대비 비율 위치에서 나눈다."""
    xs = [round(c * rgba.shape[1]) for c in (0, *cuts, 1)]
    return [trim(rgba[:, a:b]) for a, b in zip(xs, xs[1:])]


def seam(cost):
    acc = cost.copy()
    for y in range(1, len(acc)):
        p = np.pad(acc[y - 1], 1, constant_values=1e18)
        acc[y] += np.minimum(np.minimum(p[:-2], p[1:-1]), p[2:])
    x = int(acc[-1].argmin())
    path = [x]
    for y in range(len(acc) - 2, -1, -1):
        lo = max(0, x - 1)
        x = lo + int(acc[y, lo:x + 2].argmin())
        path.append(x)
    return np.array(path[::-1]), acc[-1].min() / len(acc)


def loop(layer, overlap, crop):
    """좌우가 이어지도록 가장 티 나지 않는 자리를 찾아 붙인다."""
    small, o, best = layer[::4, ::4], overlap // 4, None
    for a in range(0, crop // 4, 3):
        for b in range(small.shape[1] - crop // 4, small.shape[1] + 1, 3):
            _, value = seam(((small[:, b - o:b] - small[:, a:a + o]) ** 2).sum(2))
            if best is None or value < best[0]:
                best = (value, a * 4, b * 4)
    _, a, b = best
    left, right = layer[:, b - overlap:b], layer[:, a:a + overlap]
    path, _ = seam(((left - right) ** 2).sum(2))
    mix = np.clip((np.arange(overlap)[None] - path[:, None]) / 6 + 0.5, 0, 1)[..., None]
    return np.concatenate([left * (1 - mix) + right * mix, layer[:, a + overlap:b - overlap]], 1)


def loop_smooth(layer, overlap):
    """하늘처럼 부드러운 그림은 넓게 겹쳐 섞는다."""
    mix = np.linspace(0, 1, overlap)[None, :, None]
    mix = mix * mix * (3 - 2 * mix)
    return np.concatenate([layer[:, -overlap:] * (1 - mix) + layer[:, :overlap] * mix, layer[:, overlap:-overlap]], 1)


for source, name in (("hero_swordsman_side", "hero"), ("archer_side", "archer"), ("mage_side", "mage")):
    save(trim(key_out(load(source))), f"characters/{name}", CUTOUTS)

for part, name in zip(split(key_out(load("monsters_lineup_side")), (0.17, 0.37, 0.655)), ("slime", "goblin", "wolf", "treant")):
    save(part, f"monsters/{name}", CUTOUTS)

grid = key_out(load("game_icons_grid"))
h, w = grid.shape[:2]
for i, name in enumerate(("sword", "staff", "bow", "potion", "coin", "chest")):
    cell = grid[h // 2 * (i // 3):h // 2 * (i // 3 + 1), w * (i % 3) // 3:w * (i % 3 + 1) // 3]
    save(square(trim(cell, 0), 400), f"symbols/{name}")

icons = split(key_out(load("ui_icons_row")), (0.18, 0.299, 0.424, 0.5695, 0.698, 0.827))
for part, name in zip(icons, ("coin", "stone", "icon_upgrade", "icon_equipment", "icon_slot", "icon_settings", "icon_boss")):
    save(square(part, max(part.shape[:2])), f"hud/{name}")

vfx = from_black(load("skill_vfx_row"))
vh, vw = vfx.shape[:2]
whirl = trim(vfx[:, :round(vw * 0.368)])
# 메테오 꼬리와 화살 꼬리의 가로 위치가 겹쳐 높이로 구분한다.
tail_x, tail_y = round(vw * 0.635), round(vh * 0.27)
meteor = vfx[:, round(vw * 0.368):round(vw * 0.69)].copy()
meteor[tail_y:, tail_x - round(vw * 0.368):] = 0
meteor = trim(meteor)
volley = vfx[:, tail_x:].copy()
volley[:tail_y, :round(vw * 0.06)] = 0
volley = trim(volley)
save(whirl, "effects/whirl")
save(whirl[:, whirl.shape[1] * 52 // 100:], "effects/slash")
save(meteor, "effects/meteor")
save(volley, "effects/volley")
arrow = Image.fromarray(np.clip(vfx[490:542, 1052:1216], 0, 255).astype(np.uint8), "RGBA").rotate(-6, Image.BICUBIC, expand=True)
save(trim(np.asarray(arrow).astype(np.float32)), "effects/arrow")
# 투사체는 오른쪽을 향하게 돌려 둔다.
bolt = Image.fromarray(np.clip(meteor, 0, 255).astype(np.uint8), "RGBA").rotate(135, Image.BICUBIC, expand=True)
bolt = trim(np.asarray(bolt).astype(np.float32))
save(bolt, "effects/bolt")
fire = bolt.copy()
lum = bolt[..., :3].mean(2, keepdims=True) / 255
fire[..., :3] = np.clip(np.array([255, 70, 20]) * (0.45 + lum) + np.array([0, 190, 150]) * lum ** 2, 0, 255)
save(fire, "effects/fireball")

far = loop_smooth(load("far_background_layer"), 380)
save(np.dstack([far, np.full(far.shape[:2], 255.0)]), "backgrounds/far")
save(loop(key_out(load("mid_background_layer"), 34, 30, 22), 240, 340), "backgrounds/mid")
ground = key_out(load("ground_layer"), 34)
top = int(np.where((ground[..., 3] > 100).any(1))[0].min())
save(loop(ground[top - 4:], 200, 340), "backgrounds/ground")
