import numpy as np
from scipy.optimize import least_squares
CY, H = 315.0, 3.0
def make(p):
    f, cx, yaw, Cx, Cy = p[:5]
    d = np.array([-np.sin(yaw), np.cos(yaw), 0.0]); r = np.array([np.cos(yaw), np.sin(yaw), 0.0]); u = np.array([0, 0, 1.0])
    C = np.array([Cx, Cy, H])
    def proj(P):
        v = np.asarray(P, float) - C; dep = v @ d
        return np.array([cx + f * (v @ r) / dep, CY - f * (v @ u) / dep])
    return proj
names = ['f','cx','yaw','Cx','Cy', 'Xc','Wd','Yd','Zd','Ws','Rs','b','s','Yc','Xs','Ysf','Ysb','L','Yr','Zr','Ye','Ze','Xg','Yg1','Yg2','Yq','xa','xb','xc','xd','xe','xf','Yr1','Yr2']
def unpack(p): return dict(zip(names, p))
def residuals(p):
    q = unpack(p); proj = make(p); R = []
    def pt(P, uv, w=1.0): R.extend(w * (proj(P) - uv))
    def ptx(P, ux, w=1.0): R.append(w * (proj(P)[0] - ux))
    Xc, Wd, Yd, Zd = q['Xc'], q['Wd'], q['Yd'], q['Zd']
    pt([0,0,0], [314.4, 477.2], 2)
    pt([Xc - Wd/2, Yd, 0], [49, 486]); pt([Xc + Wd/2, Yd, 0], [480, 509])
    pt([Xc + Wd/2, q['Yq'], 0], [522, 457])
    pt([q['xa'], Yd, Zd], [100, 455]); pt([q['xb'], Yd, Zd], [420, 466])
    pt([Xc - q['Ws']/2, Yd, Zd], [197.5, 452.5]); pt([Xc + q['Ws']/2, Yd, Zd], [305, 457.5])
    pt([Xc - q['Ws']/2, Yd - q['Rs'], 0], [172.5, 497.5]); pt([Xc + q['Ws']/2, Yd - q['Rs'], 0], [290, 512.5])
    b, s, Yc = q['b'], q['s'], q['Yc']
    for X, ux in [(Xc-b/2-s,135),(Xc-b/2,213),(Xc+b/2,330.5),(Xc+b/2+s,420.5)]: ptx([X, Yc, 2], ux, 2)
    pt([q['xc'], Yc, Zd], [170, 441]); pt([q['xd'], Yc, Zd], [380, 447])
    pt([q['Xs'], q['Ysf'], 0], [587, 531]); pt([q['Xs'], q['Ysb'], 0], [611, 456])
    pt([Xc - q['L']/2, q['Yr'], q['Zr']], [133, 103]); pt([Xc + q['L']/2, q['Yr'], q['Zr']], [510, 87])
    pt([q['xe'], q['Ye'], q['Ze']], [43.5, 260.5]); pt([q['xf'], q['Ye'], q['Ze']], [426, 254.1])
    pt([q['Xg'], q['Yg1'], 0], [527, 505]); pt([q['Xg'], q['Yg2'], 0], [551, 484])
    ptx([Xc + b/2 + s, q['Yr1'], 2], 444); ptx([Xc + b/2 + s, q['Yr2'], 2], 457)
    R.append((p[0] - 1055) / 400)  # weak prior on focal
    return np.array(R)
p0 = dict(f=1055, cx=338.5, yaw=np.radians(16.6), Cx=6.0, Cy=-18.6, Xc=-0.8, Wd=7.6, Yd=-2.3, Zd=0.6, Ws=1.9, Rs=0.7, b=2.34, s=1.67, Yc=0.0,
          Xs=5.1, Ysf=-3.3, Ysb=4.6, L=8.2, Yr=2.4, Zr=7.6, Ye=-2.0, Ze=3.96, Xg=4.1, Yg1=-1.8, Yg2=0.4, Yq=3.9, xa=-3.1, xb=2.5, xc=-3, xd=1.2, xe=-5, xf=2, Yr1=2.2, Yr2=3.7)
x0 = np.array([p0[n] for n in names])
s = least_squares(residuals, x0, x_scale='jac')
q = unpack(s.x)
print('rms px', np.sqrt(np.mean(s.fun[:-1]**2)), 'max', np.abs(s.fun[:-1]).max())
for n in names: print('%-4s %8.3f' % (n, q[n] if n != 'yaw' else np.degrees(q[n])))
np.save(__import__('os').path.join(__import__('os').path.dirname(__file__), 'sol.npy'), s.x)
