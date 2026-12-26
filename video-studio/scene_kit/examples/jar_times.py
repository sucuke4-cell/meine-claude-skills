"""The time plan of DO NOT FEED: every mark stands in M once, picture, camera, light and sound all read it.   python jar_times.py jar.json && node ../check.mjs jar.json 9:16"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); from clock import *
M = dict(crumb=1.8, gulp=2.3, grow=3.2, crack=(6.2, 6.8, 7.15, 7.35), dark=8.9, burst=9.15, slow=(9.2, 10.6), empty=12.2, second=15.0, end=17.5)
def move(p0, a0, f0, p1, a1, f1, r=(0, 0)): return lambda u, t: dict(pos=mix(p0, p1, soft(u)), at=mix(a0, a1, soft(u)), fov=mix(f0, f1, soft(u)), roll=mix(*r, soft(u)))
hole = lambda t: (0, -.06, .874)
def fall(t): return thrown((0, -.06, .874), (.35, -.25, 1.6), max(0, t - M["burst"])) if t < M["empty"] else (.16, -.05, .42)
scene = Scene(name="DO NOT FEED", length=M["end"], shots=[
    dict(name="feed", from_=0, to=M["grow"], subject=hole, view=move((.26, -1.42, 1.17), (-.01, .1, 1.09), 39, (.20, -1.20, 1.10), (0, .06, 1.03), 36)),
    dict(name="grow", from_=M["grow"], to=5.7, subject=hole, view=move((-.40, -1.10, 1.06), (0, .05, 1.04), 40, (-.33, -.98, 1.03), (0, .03, 1.02), 38, (3, 5))),
    dict(name="crack", from_=5.7, to=7.6, subject=hole, view=move((.17, -.66, .97), (0, -.02, .925), 35, (.12, -.50, .95), (0, -.03, .905), 34, (-3, -6))),
    dict(name="inside", from_=7.6, to=M["dark"], view=move((0, -.12, .826), (0, .27, .895), 74, (0, -.116, .826), (0, .27, .895), 66)),
    dict(name="burst", from_=M["dark"], to=M["empty"], subject=lambda t: hole(t), view=move((.52, -1.95, .92), (0, .15, 1.13), 45, (.60, -2.15, .90), (0, .15, 1.13), 49, (-6, -3))),
    dict(name="last", from_=M["empty"], to=M["end"], subject=lambda t: (.16, -.05, .42), view=move((.68, -1.85, .76), (.03, .2, .49), 40, (.56, -1.55, .70), (.05, .15, .47), 36))],
  looks=[dict(at=0, fade=.1, look=dict(expo=.75, room=1.3, hole=1.1)), dict(at=M["grow"], fade=1.5, look=dict(expo=.5, room=1., hole=2.6)), dict(at=7.6, fade=1.2, look=dict(expo=.3, room=.5, hole=3.5)), dict(at=M["burst"], fade=.1, look=dict(expo=.45, room=1., hole=20)), dict(at=M["slow"][1], fade=1.2, look=dict(expo=.8, room=1.8, hole=.9))],
  kicks=[dict(at=a, power=.25 + .1 * i, half=.08) for i, a in enumerate(M["crack"])] + [dict(at=M["burst"], power=1.1, half=.22)], rumbles=[dict(from_=5.0, to=M["dark"], power=.3, fadeIn=2, fadeOut=.02)],
  flashes=[dict(at=M["burst"], len=.35, power=.8)], blacks=[dict(from_=M["dark"], to=M["burst"])], tempo=[dict(from_=M["slow"][0], to=M["slow"][1], speed=.15, ease=.12)],
  cues=[dict(at=M["crumb"], sound="crumb"), dict(at=M["gulp"], sound="small gulp"), dict(at=M["grow"], sound="wind grows")] + [dict(at=a, sound="glass crack") for a in M["crack"]] + [dict(at=M["dark"], sound="silence"), dict(at=M["burst"], sound="burst"), dict(at=M["empty"], sound="clock ticks"), dict(at=M["second"], sound="small gulp")])
if __name__ == "__main__": scene.to_json(sys.argv[1])
