"""원본 그림에 없는 슬롯 그림(물약, 보물상자) 모델. items.py <출력 폴더>"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "concept"))
from shapes import *


def potion():
    def glass(p):
        body = loft(p, [-.42, -.36, -.12, .14, .26, .52], [.16, .30, .40, .24, .12, .115], [.16, .30, .40, .24, .12, .115])
        lip = np.hypot(np.hypot(p[..., 0], p[..., 2]) - .125, p[..., 1] - .52) - .035
        return union(body, lip, k=.02)
    def iron(p):
        r = np.hypot(p[..., 0], p[..., 2])
        ring = np.hypot(r - .150, p[..., 1] - .25) - .030
        a = np.arctan2(p[..., 2], p[..., 0])
        rib = np.maximum(np.abs(glass(p)) - .022, (np.abs(((a / (np.pi / 2)) + .25) % 1 - .5) - .035) * r)
        rib = np.maximum(rib, np.abs(p[..., 1] + .10) - .36)
        foot = np.maximum(np.abs(r - .20) - .05, np.abs(p[..., 1] + .43) - .035)
        return union(ring, rib, foot, k=.02) + .012 * (noise(p, 16, 2) - .5)
    def cork(p):
        return loft(p, [.48, .60, .68], [.095, .11, .10], [.095, .11, .10]) + .02 * (noise(p, 18, 2) - .5)
    def skull(p):
        q = p - V(0, -.10, .40)
        d = smin(egg(q - V(0, .03, 0), (.115, .11, .06)), box(q - V(0, -.10, 0), (.06, .05, .04), .02), .04)
        for s in (-1, 1):
            d = np.maximum(d, -ball(q, V(s * .045, .02, .055), .032))
        return d
    b = (V(-.5, -.55, -.5), V(.5, .8, .55))
    return {"red__glass": (glass, *b, .008), "steel__iron": (iron, *b, .008), "leather__cork": (cork, *b, .008), "bone__skull": (skull, *b, .007)}


def chest():
    def lid_y(p):
        return np.where(p[..., 1] > .08, np.hypot(np.maximum(p[..., 1] - .08, 0) * 1.05, p[..., 2]) - .33, np.maximum(np.abs(p[..., 2]) - .33, -.33 - p[..., 1]))
    def shape(p, g=0.0):
        return np.maximum(lid_y(p) - g, np.abs(p[..., 0]) - .52 - g)
    def wood(p):
        plank = np.abs(((p[..., 1] + .33) / .115) % 1 - .5) * .115
        return shape(p) + .014 * np.exp(-((.0575 - plank) / .008) ** 2) + .012 * (noise(p * V(.4, 2, 1), 12, 2) - .5)
    def iron(p):
        x = np.abs(p[..., 0])
        band = np.minimum(np.abs(x - .47) - .055, np.abs(x - .16) - .035)
        d = np.maximum(shape(p, .022), band)
        d = np.minimum(d, np.maximum(shape(p, .026), np.abs(p[..., 1] - .06) - .032))
        d = np.minimum(d, np.maximum(shape(p, .026), np.abs(p[..., 1] + .30) - .03))
        for bx in (-.47, -.16, .16, .47):
            for by in (-.18, -.05):
                d = np.minimum(d, ball(p, V(bx, by, .355), .020))
        return d + .010 * (noise(p, 15, 2) - .5)
    def lock(p):
        q = p - V(0, .02, .37)
        d = smin(box(q, (.085, .10, .03), .02), np.hypot(np.hypot(q[..., 0], q[..., 1] - .10) - .05, q[..., 2]) - .018, .01)
        return np.maximum(d, -np.minimum(np.hypot(q[..., 0], q[..., 1] - .015) - .022, box(q - V(0, -.035, 0), (.010, .04, .1))))
    b = (V(-.65, -.42, -.45), V(.65, .5, .5))
    return {"wood__planks": (wood, *b, .008), "steel__bands": (iron, *b, .008), "gold__lock": (lock, *b, .006)}


for name in ("potion", "chest"):
    export(Path(sys.argv[1]) / f"{name}.glb", globals()[name]())
