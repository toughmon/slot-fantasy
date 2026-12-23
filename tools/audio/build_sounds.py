"""CC0 원본 소리를 겹쳐 게임용 효과음과 배경음악을 만든다.

사용법: uv run --with numpy --with scipy --with soundfile python -I tools/audio/build_sounds.py <원본 폴더> [이름...]
원본 폴더는 assets/audio/CREDITS.md에 적힌 묶음을 묶음 이름의 폴더에 푼 것이다.
"""
import sys, pathlib
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, resample

RATE = 44100
ROOT = pathlib.Path(__file__).resolve().parents[2] / "assets/audio"
SRC = pathlib.Path(sys.argv[1])
ONLY = set(sys.argv[2:])
PACKS = {
    "sw": "swishes-sound-pack", "kn": "50-rpg-sound-effects", "rp": "80-cc0-rpg-sfx", "cb": "150-combat-sound-effects", "c1": "80-cc0-creature-sfx", "c2": "80-cc0-creture-sfx-2",
    "ty": "fantasy-sound-effects-tinysized-sfx", "wp": "fantasy-weapons-and-apparel-sfx-library", "mg": "magic-spell-sfx", "sn": "monster-snarls", "tr": "big-scary-troll-sounds", "wf": "wolf-monster-sound", "co": "coin-sounds-1",
}
INDEX = {k: {p.stem: p for p in sorted((SRC / v).rglob("*")) if p.suffix.lower() in (".wav", ".ogg", ".mp3")} for k, v in PACKS.items()}


def load(name):
    """'묶음:파일 앞부분'으로 원본을 찾는다."""
    pack, stem = name.split(":")
    files = INDEX[pack]
    path = files.get(stem) or next(p for s, p in files.items() if s.startswith(stem))
    x, rate = sf.read(str(path), dtype="float64", always_2d=True)
    x = x.mean(1)
    return resample(x, round(len(x) * RATE / rate)) if rate != RATE else x


def band(x, low=None, high=None):
    if low:
        x = sosfilt(butter(2, low, "highpass", fs=RATE, output="sos"), x)
    if high:
        x = sosfilt(butter(2, high, "lowpass", fs=RATE, output="sos"), x)
    return x


def fade(x, start=.002, end=.03):
    a, b = min(len(x) // 2, int(start * RATE)), min(len(x) // 2, int(end * RATE))
    x = x.copy()
    x[:a] *= np.linspace(0, 1, a)
    if b:
        x[-b:] *= np.linspace(1, 0, b) ** 1.5
    return x


def loudest(x):
    n = int(.006 * RATE)
    return int(np.argmax(np.convolve(x * x, np.ones(n) / n, "same")))


def layer(name, gain=0.0, pitch=1.0, cut=None, peak=None, at=0.0, low=None, high=None, start=.002, end=.05, reverse=False):
    """소리 한 겹. peak는 가장 크게 터지는 순간을 놓을 시각, at은 시작할 시각(초)."""
    x = load(name) if isinstance(name, str) else name
    if cut:
        x = x[int(cut[0] * RATE):int(cut[1] * RATE)]
    if reverse:
        x = x[::-1]
    if pitch != 1.0:
        x = resample(x, round(len(x) / pitch))
    x = band(x, low, high)
    x = x / (np.abs(x).max() + 1e-9) * 10 ** (gain / 20)
    offset = int(at * RATE)
    if peak is not None:
        offset = int(peak * RATE) - loudest(x)
        if offset < 0:
            x, offset = x[-offset:], 0
    return offset, fade(x, start, end)


def mix(*layers, length=None, room=0.0, tail=.5):
    """겹을 더하고, 서로 다른 녹음이 한 공간처럼 들리게 옅은 울림을 섞는다."""
    out = np.zeros(max(o + len(x) for o, x in layers) + int(tail * RATE if room else 0))
    for o, x in layers:
        out[o:o + len(x)] += x
    if room:
        r = np.random.default_rng(3)
        t = np.arange(int(tail * RATE)) / RATE
        impulse = band(r.standard_normal(len(t)) * np.exp(-t * 6.0 / tail) * np.minimum(1, t / .012), 180, 3800)
        impulse /= np.sqrt((impulse ** 2).sum())
        out += room * fftconvolve(out, impulse)[:len(out)]
    if length:
        out = fade(out[:int(length * RATE)], 0, min(.25, length * .4))
    return out


def string(hz, seconds, damp):
    """활시위 튕기는 소리(카플러스-스트롱)."""
    n = int(RATE / hz)
    buf = np.random.default_rng(1).uniform(-1, 1, n)
    out = np.zeros(int(seconds * RATE))
    for i in range(len(out)):
        out[i] = buf[i % n]
        buf[i % n] = damp * .5 * (buf[i % n] + buf[(i + 1) % n])
    return out


def finish(x, level=-15.0):
    """가장 큰 50ms의 크기를 똑같이 맞추고 튀는 부분은 부드럽게 누른다. 음량 차이는 게임에서 정한다."""
    x = band(x, 32)
    n = int(.05 * RATE)
    rms = np.sqrt(np.convolve(x * x, np.ones(n) / n, "same").max())
    # 동전처럼 짧고 뾰족한 소리는 억지로 키우면 찌그러지므로 꼭대기 높이로 제한한다.
    x = x * min(10 ** (level / 20) / rms, .9 / np.abs(x).max())
    knee = .6
    over = np.abs(x) > knee
    x[over] = np.sign(x[over]) * (knee + (.95 - knee) * np.tanh((np.abs(x[over]) - knee) / (.95 - knee)))
    keep = np.nonzero(np.abs(x) > .0015)[0]
    return fade(x[:keep[-1] + 1], .001, .02)


L = layer
#: 릴 그림이 하나 지나갈 때마다 나는 나무 톱니 소리. 릴이 멈추는 시각과 맞다(slot_view.gd).
STOPS = (.88, 1.18, 1.48)
SYMBOL_TIME = 205.0 / 1900.0


def rising(x, seconds, power=1.6):
    """다가오는 소리. 끝으로 갈수록 커진다."""
    x = x[:int(seconds * RATE)]
    return fade(x * np.linspace(.05, 1, len(x)) ** power, .05, .03)


def reel_spin():
    r = np.random.default_rng(7)
    ticks = []
    for i, stop in enumerate(STOPS):
        t = .02 + i * SYMBOL_TIME / 3
        while t < stop - .03:
            ticks.append(L("rp:item_wood_02" if r.random() < .6 else "rp:wood_02", r.uniform(-5, 0), r.uniform(.72, .84) + i * .05, at=t, high=3200, cut=(0, .09)))
            t += SYMBOL_TIME
    return mix(*ticks, L("ty:drawer-open-01", -13, .8, cut=(.2, 1.4), high=900, start=.1, end=.4), length=1.5)


def arrow_rain():
    """수많은 화살이 휙휙 떨어져 박히는 1.4초"""
    r = np.random.default_rng(12)
    parts = []
    for i in range(54):
        t = r.uniform(.05, 1.42)
        parts.append(L(f"sw:swish-{r.integers(10, 14)}", r.uniform(-9, -2), r.uniform(.6, 1.15), at=t))
        if i % 2:
            parts.append(L("rp:wood_02", r.uniform(-14, -8), r.uniform(.8, 1.3), at=t + .1, high=5000))
    return mix(*parts, L("mg:magical_3", -9, .9, at=0, high=6000, end=.8), length=1.8, room=.18)


SFX = {
    # 용사
    "sword_swing": [lambda i=i: mix(L(f"sw:swish-{(3, 7, 9)[i]}", 0, .62, peak=.09), L(f"rp:blade_0{i + 1}", -9, .8, peak=.10, high=6500), length=.4) for i in range(3)],
    "sword_hit": [lambda i=i: mix(L(f"cb:impact_punch_medium_00{i}", 0, .92, peak=.012), L(f"ty:apple-cut-0{i + 1}", -3, .85, peak=.02), L("kn:knifeSlice2", -10, .74 + i * .05, peak=.02, high=7000), length=.5, room=.10) for i in range(3)],
    "heavy_hit": [lambda i=i: mix(L(f"cb:impact_punch_heavy_00{i}", 0, .8, peak=.015), L("cb:explosion_crunch_000", -5, .9, peak=.02), L("wp:sword-knife-clash-02", -15, .7, peak=.02, end=.5), length=1.0, room=.16) for i in range(2)],
    # 궁수
    "bow_draw": [lambda i=i: mix(L(f"wp:quiver-leather-squeeze-{('05', '08')[i]}", -2, .8, at=0, end=.12), L("kn:creak3", -4, .62 + .05 * i, at=.06, high=2600), L("kn:creak1", -10, .75, cut=(.2, .55), at=.14, high=3000), length=.5) for i in range(2)],
    "bow_shot": [lambda i=i: mix(L(string(92 + 7 * i, .28, .955), -1, high=1800), L("rp:wood_03", -4, .85, peak=.01), L(f"sw:swish-{10 + i}", 0, .7, peak=.035), L("ty:arrow-feathers-01", -12, 1.1, peak=.04), length=.35) for i in range(3)],
    "arrow_hit": [lambda i=i: mix(L(f"cb:impact_punch_medium_00{i + 2}", 0, 1.15, peak=.01), L("rp:wood_02", -5, .8 + .06 * i, peak=.01), L(f"ty:apple-cut-0{i + 1}", -9, 1.1, peak=.02), length=.32) for i in range(3)],
    # 마법사
    "magic_charge": [lambda i=i: mix(L(f"mg:magical_{(3, 1)[i]}", 0, .8, cut=(.25, .95), reverse=True, high=4200, start=.25, end=.04), L("sw:swish-9", -8, .22, peak=.55), length=.85, room=.15) for i in range(2)],
    "magic_shot": [lambda i=i: mix(L(f"mg:magical_{(2, 5)[i]}", 0, .8, peak=.03, high=6000, end=.4), L("sw:swish-7", 0, .42, peak=.05), L("rp:spell_01", -6, .75, peak=.03), length=.8, room=.18) for i in range(2)],
    "magic_hit": [lambda i=i: mix(L("cb:Ice Spell Impact 5", 0, .9, peak=.015, end=.4), L(f"cb:BreakGlass_0{i + 1}", -11, .7, peak=.02, high=7000), L(f"cb:impact_punch_medium_00{i}", -3, .75, peak=.012), length=.8, room=.18) for i in range(3)],
    "meteor_fall": [lambda: rising(mix(L("rp:spell_fire_03", -4, .55, cut=(.05, .9), at=0, start=.8, end=.05), L("cb:Wind Spell Impact 5", 0, .5, cut=(.05, .62), at=0, start=.9, end=.05), L("cb:low_frequency_explosion_000", -5, .7, reverse=True, cut=(.2, .9), at=0, start=.9, end=.04)), .97)],
    # 걸음
    "step": [lambda i=i: mix(L(f"kn:footstep0{(0, 3, 5, 6, 9)[i]}", 0, .8, peak=.012, high=2200), L("rp:stones_04", -14, .8 + .06 * i, peak=.02, high=4500, cut=(0, .2)), L("kn:cloth4", -12, .9 + .05 * i, peak=.03), length=.28) for i in range(5)],
    # 슬롯 스킬
    "fire_fall": [lambda i=i: rising(mix(L(f"rp:spell_fire_0{(1, 2, 4)[i]}", 0, .72, at=0), L("sw:swish-9", -4, .3, peak=.34)), .46, 1.1) for i in range(3)],
    "fire_hit": [lambda i=i: mix(L(f"cb:explosion_crunch_00{(0, 1, 3)[i]}", 0, .9, peak=.012), L("rp:spell_fire_06", -7, .8, peak=.05), L("cb:impact_punch_heavy_002", -2, .6, peak=.015), L("rp:stones_01", -14, .8, at=.1), length=1.1, room=.14) for i in range(3)],
    "light_shot": [lambda i=i: mix(L(string(104 + 8 * i, .28, .955), -3, high=1800), L("sw:swish-10", 0, .62, peak=.035), L("mg:magical_7", -7, 1.25, cut=(.55, 1.3), peak=.06, high=7000, end=.4)) for i in range(2)],
    "arrow_rain": [arrow_rain],
    "wave_shot": [lambda i=i: mix(L("sw:swish-9", 0, .34 + .05 * i, peak=.06), L("wp:sword-knife-clash-02", -9, .55 + .08 * i, peak=.03, end=.7, high=8000), L("cb:GravityBomb_01", -5, .8, peak=.02), L("rp:blade_03", -8, .55, peak=.05), length=.95, room=.2) for i in range(2)],
    "wave_big": [lambda: mix(L("cb:explosion_crunch_004", -1, .9, peak=.03), L("sw:swish-9", 0, .22, peak=.10), L("wp:sword-knife-clash-02", -5, .42, peak=.03, end=1.2, high=7000), L("cb:GravityBomb_03", -2, .6, peak=.03), L("cb:low_frequency_explosion_001", -2, .8, peak=.06), length=2.2, room=.28, tail=1.3)],
    # 맞고 쓰러짐
    "armor_hit": [lambda i=i: mix(L(f"cb:impact_punch_medium_00{i + 1}", 0, .8, peak=.012), L(f"rp:metal_0{i + 1}", -9, .7, peak=.015, high=5000), L("kn:cloth4", -8, .9, peak=.03), length=.42) for i in range(3)],
    "hero_down": [lambda: mix(L("cb:impact_punch_heavy_004", 0, .7, peak=.02), L("kn:dropLeather", -2, .75, peak=.10), L("rp:chain_03", -11, .65, at=.08, high=5000), L("rp:metal_01", -10, .55, at=.2, high=4500), length=1.3, room=.2)],
    "burst": [lambda i=i: mix(L(f"cb:impact_punch_heavy_00{i + 2}", 0, .75, peak=.015), L(f"ty:apple-cut-0{i + 1}", -2, .6, peak=.03), L("cb:explosion_crunch_000", -7, 1.1, peak=.02), length=.8, room=.16) for i in range(2)],
    # 몬스터
    "wolf_attack": [lambda i=i: mix(L("sn:monster-snarl-attack", 0, .84, cut=((3.40, 4.16), (6.82, 7.62), (8.78, 9.6))[i], at=0, end=.2), length=.9, room=.08) for i in range(3)],
    "wolf_die": [lambda i=i: mix(L(("sn:monster-snarls-2", "wf:wolf_monster")[i], 0, (.82, .95)[i], cut=((4.9, 6.2), (.04, 1.2))[i], at=0, end=.5), length=1.3, room=.2) for i in range(2)],
    "wraith_attack": [lambda i=i: mix(L("c1:breath", 0, .55 + .07 * i, at=0, high=3500, end=.3), L("c1:monster_04", -5, 1.3, peak=.35), L("sw:swish-9", -6, .4, peak=.3), length=1.1, room=.35, tail=.9) for i in range(2)],
    "wraith_die": [lambda: mix(L("c1:scream_02", -3, .5, at=0, high=2400, end=.8), L("c1:breath", 0, .42, at=.05, high=3000, end=.5), length=2.0, room=.45, tail=1.2)],
    "ogre_attack": [lambda i=i: mix(L("tr:troll-roars", 0, .82, cut=((.04, .74), (1.84, 2.76))[i], at=0, end=.2), length=1.1, room=.12) for i in range(2)],
    "ogre_die": [lambda: mix(L("tr:troll-roars", 0, .75, cut=(7.05, 8.75), at=0, end=.6), L("cb:impact_punch_heavy_001", -1, .5, at=1.25), length=2.4, room=.2)],
    "ogre_step": [lambda i=i: mix(L("c2:stomp_01", 0, .8 + .08 * i, peak=.012), L("cb:impact_punch_heavy_003", -4, .6, peak=.015, high=1500), L("rp:stones_04", -15, .7, peak=.03), length=.5) for i in range(2)],
    "boss_roar": [lambda: mix(L("tr:troll-roars", 0, .58, cut=(1.84, 2.76), at=0, end=.4), L("tr:troll-roars", -3, .5, cut=(3.6, 4.42), at=.04, end=.5), L("rp:creature_roar_03", -3, .6, at=.05), length=3.2, room=.4, tail=1.6)],
    "boss_slam": [lambda: mix(L("cb:explosion_crunch_004", 0, .65, peak=.02), L("c2:stomp_01", 0, .6, peak=.02), L("cb:low_frequency_explosion_001", 0, .8, peak=.05), L("rp:stones_02", -8, .65, at=.08), L("rp:stones_01", -9, .7, at=.03), length=2.0, room=.22, tail=1.0)],
    # 슬롯과 보상
    "reel_spin": [reel_spin],
    "reel_stop": [lambda: mix(L("rp:wood_05", 0, .72, peak=.012), L("rp:lock_03", -6, .7, peak=.015, high=5000), L("cb:SmallImpact_02", -4, .8, peak=.01), length=.4, room=.1)],
    "match_two": [lambda: mix(L("rp:item_gem_04", -2, .62, peak=.03, high=6000), L("ty:metal-hammer-hit-02", -5, 1.1, peak=.02, end=.7), length=1.0, room=.2)],
    "match_three": [lambda: mix(L("ty:metal-hammer-hit-02", 0, .56, peak=.02, end=1.4), L("cb:low_frequency_explosion_001", -3, .9, peak=.05), L("mg:magical_6", -8, .8, peak=.10, high=6000, end=.6), L("rp:item_gem_04", -9, .75, peak=.12), length=2.2, room=.28, tail=1.3)],
    "luck": [lambda: mix(L("rp:item_gem_02", 0, .7, peak=.01), L("rp:item_gem_01", -4, .8, at=.05), length=.4, room=.15)],
    "coin": [lambda i=i: mix(L(("rp:item_coins_01", "rp:item_coins_03", "co:Coin5", "co:Coin9")[i], 0, .88, peak=.02, high=8000), length=.4) for i in range(4)],
    "coins_big": [lambda: mix(L("rp:item_coins_04", 0, .85, at=0), L("kn:handleCoins", -4, .85, at=.12, high=8000), L("rp:item_coins_02", -2, .8, at=.02), L("rp:item_coins_03", -4, .8, at=.4), length=1.8, room=.12)],
    "chest": [lambda: mix(L("kn:metalLatch", 0, .7, at=0, high=6000), L("kn:doorOpen_1", 0, .75, at=.08), L("rp:item_gem_04", -7, .7, at=.42), L("rp:item_gem_03", -9, .7, at=.6), L("rp:item_stone_02", -10, .8, at=.72, high=6000), length=1.7, room=.2)],
    "heal": [lambda: mix(L("ty:bottle-glass-uncork-01", -2, .9, at=0), L("cb:Healing Spell Impact 15", 0, .75, peak=.32, end=.9, high=6000), L("ty:water-drop-02", -10, .8, at=.12), length=2.2, room=.2, tail=1.0)],
    # 진행
    "stage_clear": [lambda: mix(L("cb:impact_punch_heavy_000", 0, .5, peak=.02), L("cb:impact_punch_heavy_000", 0, .5, peak=.24), L("ty:metal-hammer-hit-02", 0, .47, peak=.46, end=1.6), L("cb:low_frequency_explosion_001", -2, .8, peak=.48), length=2.8, room=.3, tail=1.5)],
    "wipe": [lambda: mix(L("cb:low_frequency_explosion_000", 0, .7, peak=.08), L("ty:metal-hammer-hit-02", -3, .34, peak=.05, end=2), L("c1:monster_04", -4, .55, at=.3), length=3.4, room=.4, tail=1.8)],
    # 화면
    "click": [lambda: mix(L("rp:wood_02", 0, 1.0, peak=.008, high=4500), L("rp:item_stone_02", -10, .9, peak=.01, high=5000), length=.14)],
    "panel": [lambda: mix(L("kn:bookFlip2", 0, .8, at=0, high=5000), L("kn:cloth2", -5, .8, at=.02), length=.5)],
}


def forest_loop():
    """끝과 처음을 4초 동안 겹쳐 이음매 없이 되풀이되게 한다."""
    x, rate = sf.read(str(next((SRC / "dark-forest-theme").glob("*.mp3"))), dtype="float64", always_2d=True)
    n = 4 * rate
    t = np.linspace(0, np.pi / 2, n)[:, None]
    x[:n] = x[:n] * np.sin(t) + x[-n:] * np.cos(t)
    write_ogg(ROOT / "music/forest.ogg", x[:-n], rate)


def write_ogg(path, x, rate):
    with sf.SoundFile(str(path), "w", rate, x.shape[1], format="OGG", subtype="VORBIS", compression_level=.5) as f:
        for i in range(0, len(x), 8192):
            f.write(x[i:i + 8192])


if __name__ == "__main__":
    for name, variants in SFX.items():
        if ONLY and name not in ONLY:
            continue
        info = []
        for i, make in enumerate(variants):
            x = finish(make())
            sf.write(str(ROOT / f"sfx/{name}_{i + 1}.wav"), x, RATE, subtype="PCM_16")
            info.append(f"{len(x) / RATE:.2f}s 터짐 {loudest(x) / RATE:.3f} 최대 {np.abs(x).max():.2f}")
        print(f"{name:14}", " | ".join(info))
    if not ONLY or "music" in ONLY:
        forest_loop()
        (ROOT / "music/boss.ogg").write_bytes(next((SRC / "heavy-boss-battle-1").glob("*.ogg")).read_bytes())
