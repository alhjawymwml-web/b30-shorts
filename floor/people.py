"""The people of the building. Each one is made once and can play in every story."""
from kit import *


def alawi(): return Person(R=0.25, leg=0.30, torso=0.34, wide=0.15, top="#e8442f", low="#2d4a78", shoe="#f2c230", style="curly", kind="boy", nose=0.13)
def engineer(): p = Person(skin="#dda176", top="#f08a24", low="#39424f", style="helmet", nose=0.19, shave="#8a7568"); p.glasses(); p.sign.o.location.z += 0.10; return p
def samer(): p = Person(skin="#dfab82", top="#26324a", low="#26324a", shoe="#17120f", style="part", nose=0.17, shave="#7b6659", hair="#15110f"); p.suit(); return p
def yousif(): p = Person(skin="#cf956b", top="#6b4a35", dress="#efe7d6", style="sidara", hair="#bdb8ae", nose=0.23, brow=0.10, wide=0.21, leg=0.54); p.moustache("#ebe7de", 1.15); p.sign.o.location.z += 0.15; chairbound(p); return p
def mum(): p = Person(skin="#dfa97f", top="#2f7f79", dress="#2f7f79", style="scarf", hair="#e9a13b", brows="#2a1a14", brow=0.05, nose=0.13, wide=0.20, leg=0.52, ears=False); p.apron(); return p
def suad(): return Person(skin="#e0ad85", top="#7d4a94", dress="#7d4a94", style="scarf", hair="#e7c6d8", brows="#2a1a14", brow=0.05, nose=0.14, wide=0.21, leg=0.54, ears=False)
def karrar(): p = Person(skin="#c98d62", top="#eef0ec", low="#41607c", style="short", nose=0.20, wide=0.27, torso=0.58, leg=0.52, shave="#7b6659", shoe="#6a4a30"); p.moustache("#1b1412", 1.25); return p
def hassan(): return Person(skin="#d39a6c", top="#2a9d5a", low="#20242c", style="short", nose=0.15, wide=0.18, leg=0.64, shoe="#f4f4f4")
def bibi():  # the grandmother of the ninth floor, with the three old dots on her chin
    p = Person(skin="#c98f66", top="#2b2433", dress="#2b2433", style="scarf", hair="#17141c", brows="#bdb8ae", brow=0.055, nose=0.19, wide=0.27, torso=0.50, leg=0.42, ears=False)
    for x, z in ((0, -0.74), (-0.07, -0.70), (0.07, -0.70)): ball((0.016 * p.R * 1.6,) * 3, mat("#23474a", 0.7), p.h, p.front(x * p.R, z * p.R, 0.001), n=10)
    return p


def chairbound(p):  # knees for a person in a long dress who sits
    w, m = p.wide, mat(p.dress, 0.85, 0.2, bump=0.2, scale=170); p.knees = [tube([(q * w * 0.42, 0.05, -0.02), (q * w * 0.46, -0.20, 0.02), (q * w * 0.50, -0.36, -0.03), (q * w * 0.50, -0.37, -0.20), (q * w * 0.50, -0.36, -0.36)], [w * 0.58, w * 0.52, w * 0.47, w * 0.42, w * 0.46], m, p.body) for q in (-1, 1)] + [box((w * 1.0, 0.36, w * 0.62), m, p.body, (0, -0.16, -0.01), bev=0.05), box((w * 1.0, 0.10, 0.34), m, p.body, (0, -0.34, -0.19), bev=0.045)]
def sit(p, x, y, face=0.0, on=True, seat=0.44, **k):
    p.at(x, y, face, z=(seat - p.leg) if on else 0.0); w = p.wide; p.pose(feet=[(q * w * 0.5, -0.38, p.leg - seat) for q in (-1, 1)] if on else None, **k)
    for o in p.knees: o.hide_render = not on
    p.gown.hide_render = on
    for o in p.legs: o.hide_render = on
def chair(par=None, loc=(0, 0, 0), rot=(0, 0, 0), h=0.42):
    e = empty(par, loc, rot); m = mat("#8a5230", 0.5, tint="#74421f", scale=6); box((0.44, 0.42, 0.045), m, e, (0, 0, h - 0.02), bev=0.015); [box((0.045, 0.045, h - 0.03 if y < 0 else h + 0.46), m, e, (x * 0.19, y * 0.18, (h - 0.03) / 2 if y < 0 else (h + 0.46) / 2), bev=0.01) for x in (-1, 1) for y in (-1, 1)]; [box((0.36, 0.025, 0.07), m, e, (0, 0.18, h + z), bev=0.01) for z in (0.20, 0.38)]; return e


class Phone:
    def __init__(s, png, par=None, loc=(0, 0, 0), rot=(0, 0, 0)):
        s.o = empty(par, loc, rot); box((0.092, 0.013, 0.185), mat("#15171c", 0.25, coat=0.6), s.o, bev=0.008); s.on = sheet(lambda u, v: ((u - 0.5) * 0.083, -0.0072, (v - 0.5) * 0.170), 2, 2, picture(png, 1.5), s.o); s.off = sheet(lambda u, v: ((u - 0.5) * 0.083, -0.0071, (v - 0.5) * 0.170), 2, 2, mat("#0b0d12", 0.15, coat=1), s.o)
    def ring(s, on): s.on.hide_render = not on


def teapot(par=None, loc=(0, 0, 0)):
    e = empty(par, loc); m, g = mat("#f5f1e8", 0.2, coat=1), mat("#d9a63a", 0.25, metal=1); lathe([(0.05, 0), (0.085, 0.03), (0.095, 0.075), (0.07, 0.125), (0.045, 0.14)], m, e, n=32); lathe([(0.05, 0.138), (0.045, 0.155), (0.015, 0.168), (0.014, 0.18), (0.0, 0.19)], g, e, n=24); tube([(0.08, 0, 0.055), (0.135, 0, 0.085), (0.16, 0, 0.14)], [0.022, 0.015, 0.010], m, e, 4); tube([(-0.075, 0, 0.115), (-0.135, 0, 0.11), (-0.13, 0, 0.05), (-0.085, 0, 0.035)], [0.009] * 4, m, e, 3); return e
def istikan(par=None, loc=(0, 0, 0), s=1.0):  # the small tea glass
    e = empty(par, loc); e.scale = (s,) * 3; lathe([(0.052, 0.004), (0.056, 0.010), (0.03, 0.006)], mat("#fbf7ee", 0.2, coat=1), e, n=28, k=8); t = lathe([(0.020, 0.012), (0.024, 0.022), (0.017, 0.045), (0.024, 0.068)], mat("#8c2208", 0.08, coat=1), e, n=24, k=14); lathe([(0.0245, 0.068), (0.026, 0.082), (0.0255, 0.084)], mat("#e9c15a", 0.2, metal=1), e, n=24, k=5, cap=False); return e
