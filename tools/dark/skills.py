"""스킬 연출 그림: 떨어지는 불덩이, 땅에서 터지는 불길, 검기, 빛의 화살.

먹 붓질에 불빛을 입힌 색으로 굽는다. 실행: python tools/dark/skills.py [fireball blast wave arrow]
"""
import sys

import cv2
import numpy as np

from impacts import OUT, SS, Frame, out, smooth

FIRE = [(0, (.05, .03, .04)), (.22, (.30, .05, .04)), (.42, (.78, .20, .05)), (.62, (1.0, .50, .12)), (.80, (1.0, .80, .38)), (1.0, (1.0, .97, .86))]
BLADE = [(0, (.05, .03, .04)), (.25, (.34, .03, .05)), (.48, (.86, .11, .09)), (.68, (1.0, .42, .20)), (.84, (1.0, .82, .50)), (1.0, (1.0, .98, .92))]


def ramp(v, stops):
    v = np.clip(v, 0, 1)
    return np.dstack([np.interp(v, [s[0] for s in stops], [s[1][i] for s in stops]) for i in range(3)])


def noise(shape, cells, seed, wrap=False):
    """cells=(세로, 가로) 칸의 부드러운 얼룩. wrap이면 가로로 이어진다."""
    r = np.random.default_rng(seed).random(cells).astype(np.float32)
    if not wrap:
        return cv2.resize(r, shape[::-1], interpolation=cv2.INTER_CUBIC)
    r = np.hstack([r, r, r])
    return cv2.resize(r, (shape[1] * 3, shape[0]), interpolation=cv2.INTER_CUBIC)[:, shape[1]:shape[1] * 2]


def save(name, fs, cols):
    fs = [cv2.resize(np.float32(np.dstack([rgb * a[..., None], a])), None, fx=1 / SS, fy=1 / SS, interpolation=cv2.INTER_AREA) for rgb, a in fs]
    sheet = np.vstack([np.hstack(fs[i:i + cols]) for i in range(0, len(fs), cols)])
    rgb = sheet[..., :3] / np.maximum(sheet[..., 3:], 1e-3)
    cv2.imwrite(str(OUT / f"{name}.png"), np.uint8(np.clip(np.dstack([rgb[..., ::-1], sheet[..., 3]]), 0, 1) * 255))
    print(name, fs[0].shape[1::-1], len(fs), "프레임")


def fireball():
    """오른쪽으로 날아가는 불덩이. 8프레임이 이어져 되풀이된다."""
    w, h, n = 512 * SS, 200 * SS, 8
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    head, R = 424 * SS, 46 * SS
    flow = noise((h, w), (9, 7), 1, True) * .50 + noise((h, w), (22, 15), 2, True) * .32 + noise((h, w), (50, 34), 3, True) * .18
    hair = noise((h, w), (80, 7), 4, True)
    bend = noise((h, w), (2, 5), 9, True) - .5
    fs = []
    for i in range(n):
        f, g = np.roll(flow, -w * i // n, 1), np.roll(hair, -2 * w * i // n, 1)
        s = np.clip((head - x) / (head - 10 * SS), 0, 1)
        yy = (y - h / 2) + np.roll(bend, -w * i // n, 1) * 74 * SS * s
        half = R * (1.10 - 1.0 * s ** .7) * (.66 + .85 * f)
        q = np.hypot(np.maximum(x - head, 0) / (R * (.80 + .3 * f)), yy / np.maximum(half, 1))
        v = 1.30 - q * 1.05 - .62 * s ** 1.2 + .70 * (f - .5) + .45 * (g - .5) * (.25 + s)
        # 머리 앞쪽은 검게 탄 껍질이 갈라져 있다.
        shell = np.hypot((x - head - 8 * SS) / 1.0, yy) / (R * .80)
        v = v - .55 * smooth(1.0, .5, shell) * smooth(.52, .70, noise((h, w), (26, 60), 6) * .6 + noise((h, w), (52, 120), 7) * .4)
        edge = 1.05 + .60 * (g - .5) - .40 * s
        a = smooth(edge + .05, edge - .12, q) * smooth(1.0, .82, s + .30 * (1 - g))
        fs.append((ramp(v, FIRE), a))
    save("skill_fireball", fs, 4)


def blast():
    """땅에 부딪혀 위로 솟는 불길. 칸의 (260, 370)이 떨어진 자리."""
    n, fs = 12, []
    w, h = 520 * SS, 460 * SS
    big, mid, fine = noise((h * 2, w), (18, 9), 51), noise((h * 2, w), (44, 22), 52), noise((h * 2, w), (110, 56), 53)
    for i in range(n):
        t = i / (n - 1) * .97
        f = Frame(520, 460, (260, 370), 31)
        r = lambda k: np.random.default_rng(310 + k)
        f.splash(t, 335, r(1), 8, aim=np.pi / 2, cone=1.2, body=.10, hole=.10, narrow=.50, wild=.35)
        f.drops(t, r(3), 60, 350, 8, aim=np.pi / 2, cone=1.2, fall=230)
        f.drops(t, r(4), 34, 260, 5, aim=np.pi / 2, cone=1.6, fall=130)
        a0 = np.clip(f.a, 0, 1)
        v0 = f.v / np.maximum(f.a, 1e-3) * 1.05 + .25 * (1 - t)
        # 위로 말려 올라가는 불길
        up = int(150 * SS * out(t, 2))
        crop = lambda q: q[up:up + h]
        m = crop(big) * .50 + crop(mid) * .32 + crop(fine) * .18
        px, py = f.x, -f.y
        rise = 66 * SS * out(t, 2)
        wide, tall = 178 * SS * (.30 + .70 * out(t * 1.5, 3)), 232 * SS * (.28 + .72 * out(t * 1.3, 3))
        q = np.hypot(px / wide, np.where(py > 0, py / tall, py / (34 * SS + rise * .2)))
        q = q + 1.15 * (.5 - m) * (.5 + .8 * t)
        heat = 1.42 - 1.05 * q - 1.55 * smooth(.05, .85, t) + .85 * (crop(mid) - .5)
        gone = smooth(.30, 1.0, t)
        a1 = smooth(1.0, .84, q) * smooth(gone * 1.05 - .16, gone * 1.05 + .06, m * 1.5 - .28 + .10 * (1 - q))
        # 땅을 따라 번지는 불의 고리
        rr = np.hypot(f.x, f.y / .22) / SS
        ring = np.abs(rr - 250 * out(t, 3)) / (26 + 16 * t)
        a2 = smooth(1.0, .3, ring + .8 * (.5 - m)) * (1 - smooth(.25, .75, t)) * .9
        rgb, al = ramp(.80 - .5 * t - .3 * ring + .5 * (m - .5), FIRE), a2
        for col, k in ((ramp(v0, FIRE), a0), (ramp(heat, FIRE), a1)):
            k = k[..., None]
            rgb, al = col * k + rgb * (1 - k), k[..., 0] + al * (1 - k[..., 0])
        fs.append((rgb, np.clip(al, 0, 1)))
    save("skill_blast", fs, 4)


def wave():
    """오른쪽으로 날아가는 검기. 결이 호를 따라 흐르는 큰 붓질이고, 앞날만 하얗게 달아올라 있다."""
    w, h, n = 640 * SS, 720 * SS, 6
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    cy, R = h * .5, 344 * SS
    ny = np.clip((y - cy) / R, -1, 1)
    lim = np.sqrt(1 - ny * ny)
    th = np.arcsin(ny) / np.pi + .5  # 호를 따라 0(위)~1(아래)
    # 붓을 눌렀다 떼듯 아래쪽 3분의 1에서 가장 두껍다.
    press = np.clip(np.sin(np.pi * np.clip(th, 0, 1)), 0, 1) ** 1.5 * (.62 + .55 * smooth(.15, .68, th))
    lead = 250 * SS + 352 * SS * lim ** .92 - 36 * SS * (th - .5)
    u = (lead - x) / (128 * SS * press + 5 * SS)  # 0 앞날, 1 붓자국의 뒤끝, 그 너머는 갈라진 결
    def strands(cu, ct, seed, slide):
        tex = np.random.default_rng(seed).random((ct, cu)).astype(np.float32)
        tex = cv2.resize(np.vstack([tex, tex, tex]), (cu * 10, ct * 3 * 40), interpolation=cv2.INTER_CUBIC)
        row = ((th + slide) % 1 + 1) * ct * 40
        return cv2.remap(tex, np.float32(np.clip(u / 4.2 + .02, 0, 1) * (cu * 10 - 1)), np.float32(row), cv2.INTER_LINEAR)
    fs = []
    grain = noise((h, w), (180, 160), 77)
    for i in range(n):
        k = i / n
        g = strands(150, 5, 61, k) * .55 + strands(70, 3, 62, k) * .45
        thin = strands(300, 4, 63, 2 * k)
        nick = strands(24, 14, 64, k)
        rough = u + .05 * (nick - .5)
        # 앞날의 하얀 심지, 금빛, 붉은 기운, 먹
        v = 1.22 - 1.02 * smooth(.0, .62, u) + .75 * (g - .5) * smooth(.04, .25, u) + .35 * (thin - .5) * smooth(.1, .3, u) - .22 * smooth(1.0, 2.6, u)
        hot = smooth(.62, .80, thin * .5 + g * .6) * smooth(.9, 1.4, u) * smooth(3.6, 2.2, u)
        v = np.maximum(v, .74 * hot)
        need = .06 + .42 * smooth(.45, 1.15, u) + .22 * smooth(1.1, 3.6, u)  # 뒤로 갈수록 결이 갈라진다.
        a = smooth(-.03, .02, rough) * smooth(need, need + .10, g * .62 + thin * .38) * smooth(4.0, 2.4, u) * smooth(.0, .05, lim)
        a = a * (1 - .5 * smooth(.62, .82, grain) * smooth(.3, 1.2, u))
        fs.append((ramp(v, BLADE), np.clip(a, 0, 1)))
    save("skill_wave", fs, 3)


def arrow():
    """오른쪽으로 날아가는 빛의 화살. 화살촉은 오른쪽 끝에 있다."""
    w, h = 720 * SS, 88 * SS
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    yy, tip = np.abs(y - h / 2), 706 * SS
    s = np.clip((tip - x) / tip, 0, 1)
    g = noise((h, w), (40, 6), 41)
    glow = np.exp(-(yy / (SS * (17 * (1 - s) ** .7 + 1))) ** 2) * (1 - s) ** 1.4 * .85 * smooth(w, tip - 30 * SS, x)
    streak = smooth(SS * 5.5 * (1 - s) ** .5 + 1, 0, yy) * (1 - s) ** .8 * smooth(.15, .5, g + .7 * (1 - s))
    back = tip - x
    barb = smooth(1.2 * SS, -1.2 * SS, yy - np.clip(back * .24, 0, 14 * SS)) * (back > 0) * smooth(1.5 * SS, -1.5 * SS, back - (64 * SS - np.maximum(0, 14 * SS - yy) * 1.1))
    shaft = smooth(3.2 * SS, 1.8 * SS, yy) * (back > 20 * SS) * (back < 250 * SS)
    vane = smooth(1.5 * SS, -1.5 * SS, yy - 13 * SS * smooth(170 * SS, 235 * SS, back)) * (back > 175 * SS) * (back < 262 * SS) * smooth(.25, .5, np.abs(((back * .5 + yy) / (9 * SS)) % 1 - .5) + .2)
    solid = np.clip(np.maximum(np.maximum(barb, shaft), vane * .55), 0, 1)
    a = np.clip(np.maximum(solid, np.maximum(streak, glow * .8)), 0, 1) * smooth(w, w - 6 * SS, x)
    heat = np.clip(np.maximum(solid * 1.0, streak * .9 + .1) + .35 * glow, 0, 1)[..., None]
    rgb = np.array([1.0, .66, .20]) * (1 - heat) + np.array([1.0, .98, .86]) * heat
    save("skill_arrow", [(rgb, a)], 1)


if __name__ == "__main__":
    for name in sys.argv[1:] or ["fireball", "blast", "wave", "arrow"]:
        globals()[name]()
