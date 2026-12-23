"""검사의 방패를 그린다. 펼친 앞면을 칠하고 둥글게 휜 채 비스듬히 선 모습으로 옮긴다.

혼자 실행하면 크게 그려 확인한다: python tools/dark/shield.py <저장할 그림>
"""
import sys

import cv2
import numpy as np

#: 펼친 앞면의 크기(px, 기준 그림의 배율)
TALL, WIDE = 150.0, 120.0
#: 가운데에서 가장자리까지 휜 각도, 보는 사람에게서 오른쪽으로 돌아선 각도
BEND, TURN = np.radians(37), np.radians(43)
#: 위에서 조금 내려다본다. 가까운 쪽이 이만큼 아래로 처진다.
PITCH = .13
RIM = 7.0
Q = 8  # 크게 칠해 줄인다.

# 청소년도 하는 게임이다. 바탕을 붉게 칠하면 벗겨진 자리가 핏자국처럼 보여 청회색으로 한다.
STEEL, FIELD, GOLD, INK = (np.array(c, np.float32) for c in ((.47, .48, .50), (.125, .185, .235), (.74, .53, .23), (.035, .03, .035)))


def smooth(lo, hi, x):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def grain(rng, h, w, cy, cx):
    """cy x cx(px) 크기의 얼룩. 한쪽을 길게 주면 붓결이 된다."""
    small = rng.random((int(h / (cy * Q)) + 3, int(w / (cx * Q)) + 3)).astype(np.float32)
    return np.clip(cv2.resize(small, (w, h), interpolation=cv2.INTER_CUBIC), 0, 1)


def face(seed=7):
    """펼친 앞면. 색을 칠하고 빛까지 입힌다."""
    rng = np.random.default_rng(seed)
    h, w = int(TALL * Q), int(WIDE * Q)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = (x + .5) / w * 2 - 1, (y + .5) / h
    X, Y = u * WIDE / 2, v * TALL
    # 윗변은 가운데와 양 끝이 살짝 솟고, 아래로 갈수록 뾰족해진다.
    half = 1 - np.clip((v - .34) / .66, 0, 1) ** 2.05
    inside = (np.abs(u) < half) & (v > .030 * np.sin(np.pi * np.abs(u)) ** 2)
    edge = cv2.distanceTransform(np.uint8(np.pad(inside, 1)), cv2.DIST_L2, 5)[1:-1, 1:-1] / Q
    streak, cloud, fine = grain(rng, h, w, 34, 3), grain(rng, h, w, 17, 15), grain(rng, h, w, 2.2, 1.6)
    wobble = 1.5 * (grain(rng, h, w, 9, 9) - .5)

    # 문장: 위아래로 긴 네 갈래 별과 둥근 테. 값은 가장자리에서 0이고 안쪽으로 커진다.
    ex, ey = X, Y - TALL * .41
    star = 1 - (np.abs(ex / 33) ** .66 + np.abs(ey / 50) ** .66)
    small = 1 - (np.abs((ex + ey) / 19) ** .66 + np.abs((ex - ey) / 19) ** .66)
    ring = 2.3 - np.abs(np.hypot(ex, ey) - 24)
    badge = np.maximum(np.maximum(star, small * .8) * 14, ring)
    rim = edge + wobble * .5 < RIM
    gold = (badge > 0) & ~rim

    # 칼자국과 칠이 벗겨진 자리
    cuts, lips = np.zeros((h, w), np.uint8), np.zeros((h, w), np.uint8)
    for _ in range(17):
        p = np.array([rng.uniform(.1, .9) * w, rng.uniform(.04, .8) * h])
        a, size = rng.choice([-1, 1]) * rng.uniform(.5, 1.25), rng.uniform(9, 40) * Q
        q = p + np.array([np.cos(a), np.sin(a)]) * size
        thick = int(rng.integers(3, 8))
        cv2.line(cuts, np.int32(p).tolist(), np.int32(q).tolist(), 255, thick, cv2.LINE_AA)
        cv2.line(lips, np.int32(p + [1, thick * .9]).tolist(), np.int32(q + [1, thick * .9]).tolist(), 255, max(2, thick - 2), cv2.LINE_AA)
    cuts, lips = cuts / 255., lips / 255.
    bare = smooth(.74, .84, .55 * cloud + .30 * fine + .40 * smooth(RIM + 8, RIM, edge)) * ~rim * ~gold

    # 높낮이: 둥근 테두리, 가운데 능선, 도드라진 문장, 못, 우그러진 자국
    lift = 2.6 * np.sqrt(np.clip(1 - ((edge - RIM / 2) / (RIM / 2)) ** 2, 0, 1)) * rim
    lift += 1.7 * np.clip(1 - np.abs(X) / 26, 0, 1) * ~rim + (1.2 * smooth(-.4, 1.0, badge) + 3.4 * np.clip(np.maximum(star, small * .8), 0, 1) ** .8) * ~rim
    lift -= .9 * cuts + .5 * bare
    lift += 1.0 * cloud + .40 * streak + .12 * fine
    studs = np.zeros((h, w), np.float32)
    for su, sv in ((-.93, .10), (.93, .10), (-.93, .33), (.93, .33), (-.80, .57), (.80, .57), (-.47, .79), (.47, .79), (-.45, .045), (.45, .045)):
        d = np.hypot(X - su * WIDE / 2, Y - sv * TALL)
        studs = np.maximum(studs, np.sqrt(np.clip(1 - (d / 2.7) ** 2, 0, 1)))
    lift += 2.4 * studs
    lift = cv2.GaussianBlur(lift, (0, 0), .35 * Q)
    dx, dy = cv2.Sobel(lift, cv2.CV_32F, 1, 0, scale=Q / 8), cv2.Sobel(lift, cv2.CV_32F, 0, 1, scale=Q / 8)

    # 빛: 왼쪽 위 앞에서 비추고, 오른쪽 끝은 안개가 어렴풋이 비친다.
    turn = u * BEND + TURN
    n = np.stack([np.sin(turn) - dx * np.cos(turn), -dy, np.cos(turn) + dx * np.sin(turn)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    key = np.array([-.42, -.66, .62]) / np.linalg.norm([-.42, -.66, .62])
    mid = key + [0, 0, 1]
    lit = np.clip(n @ key, 0, 1)
    shine = np.clip(n @ (mid / np.linalg.norm(mid)), 0, 1)
    lit = lit * (1.10 - .50 * smooth(.25, 1, v)) + .34 * (streak - .5) + .18 * (cloud - .5)
    # 붓으로 덧칠한 듯 몇 단계로 끊는다.
    lit = .55 * lit + .45 * (np.floor(lit * 6 + .55 * fine + .35 * streak) / 6)
    metal = rim | (studs > 0) | (bare > .5) | (cuts > .5)
    tint = FIELD * (.78 + .46 * streak[..., None])
    tint = tint * (1 - bare[..., None]) + STEEL * .62 * bare[..., None]
    tint = np.where(gold[..., None], GOLD * (.72 + .5 * cloud[..., None]), tint)
    tint = np.where((rim | (studs > 0))[..., None], STEEL, tint)
    tint = tint * (1 - .75 * cuts[..., None])
    out = tint * (.17 + 1.10 * np.clip(lit, 0, 1.2))[..., None]
    gloss = shine ** 26 * np.where(metal, .75, np.where(gold, .55, .10)) * (.35 + .9 * streak)
    out += gloss[..., None] * np.where(gold[..., None], np.array([1.0, .84, .52]), np.array([.86, .92, 1.0]))
    out += (lips * .20 * np.clip(lit + .3, 0, 1) * (1 - cuts))[..., None] * np.array([.95, .9, .82])
    out += (.13 * smooth(.62, 1, np.sin(turn)) * (.4 + streak))[..., None] * np.array([.62, .72, .95])
    # 먹선: 테두리 안쪽과 문장 둘레
    line = np.maximum(smooth(1.15, .35, np.abs(edge + wobble * .5 - RIM)), smooth(1.0, .25, np.abs(badge + .5)) * ~rim * (badge < .4))
    out = out * (1 - .92 * line[..., None]) + INK * .92 * line[..., None]
    grime = smooth(.50, 1.0, v + .30 * (cloud - .5)) * .45
    out = out * (1 - grime[..., None]) + INK * 1.5 * grime[..., None] * .5
    return np.dstack([np.clip(out, 0, 1), inside]).astype(np.float32)


def shield(scale=1, seed=7):
    """비스듬히 선 방패 (색에 알파를 곱한 RGBA)와 그림 안에서 한가운데의 위치"""
    flat = face(seed)
    h, w = flat.shape[:2]
    flat[..., :3] *= flat[..., 3:]
    r = WIDE / (2 * BEND)
    left, right = r * np.sin(TURN - BEND), r * np.sin(min(TURN + BEND, np.pi / 2))
    pad, k = 6.0, 4 * scale
    W, H = int(round(right - left + 2 * pad)) * k, int(round(TALL + 2 * pad + r * PITCH)) * k
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Y = (x + .5) / k - pad + left, (y + .5) / k - pad
    turn = np.arcsin(np.clip(X / r, -1, 1))
    near = r * np.cos(turn) - r * np.cos(TURN + BEND)
    # 가까운 쪽은 아래로 처지고 조금 크게 보인다.
    grow = 1 + .055 * (near / r - .4)
    v = ((Y - PITCH * near) / TALL - .5) / grow + .5
    u = (turn - TURN) / BEND
    out = cv2.remap(flat, np.float32((u + 1) / 2 * w - .5), np.float32(v * h - .5), cv2.INTER_AREA, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    out[(X / r > 1) | (X / r < -1)] = 0
    # 바깥 먹선
    rng = np.random.default_rng(seed + 1)
    thick = 1.5 + 1.1 * cv2.resize(rng.random((9, 7)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    away = cv2.distanceTransform(np.uint8(out[..., 3] < .5), cv2.DIST_L2, 5) / k
    back = smooth(.35, -.35, away - thick)[..., None]
    out = out + np.dstack([INK * back, back]) * (1 - out[..., 3:])
    out = cv2.resize(out, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    mid = np.array([r * np.sin(TURN) - left + pad, TALL * .42 + PITCH * (r * np.cos(TURN) - r * np.cos(TURN + BEND)) + pad]) * scale
    return np.clip(out, 0, 1).astype(np.float32), mid


if __name__ == "__main__":
    tiles = []
    for zoom in (4, 1):
        img, _ = shield(zoom)
        back = np.array([.45, .48, .54], np.float32)
        show = img[..., :3] + back * (1 - img[..., 3:])
        tiles.append(np.pad(show, ((0, max(0, 4 * 190 - show.shape[0])), (10, 10), (0, 0)), constant_values=.47)[:760])
    cv2.imwrite(sys.argv[1], np.uint8(np.hstack(tiles) * 255)[..., ::-1])
