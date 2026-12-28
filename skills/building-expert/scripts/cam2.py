import numpy as np
from scipy.optimize import brentq
sol = np.load(__import__('os').path.join(__import__('os').path.dirname(__file__), 'sol.npy'))
F, CX, YAW, CXw, CYw = sol[:5]; CY, H = 315.0, 3.0
C = np.array([CXw, CYw, H])
d = np.array([-np.sin(YAW), np.cos(YAW), 0.0]); r = np.array([np.cos(YAW), np.sin(YAW), 0.0]); u = np.array([0, 0, 1.0])
def proj(P):
    v = np.asarray(P, float) - C; dep = v @ d; return np.array([CX + F * (v @ r) / dep, CY - F * (v @ u) / dep])
def ray(px): x, y = px; return d + (x - CX) / F * r - (y - CY) / F * u
def on_z(px, z): v = ray(px); return C + (z - C[2]) / v[2] * v
def on_y(px, y0): v = ray(px); return C + (y0 - C[1]) / v[1] * v
def on_x(px, x0): v = ray(px); return C + (x0 - C[0]) / v[0] * v
def on_plane(px, P0, n):
    v = ray(px); t = ((np.asarray(P0) - C) @ n) / (v @ n); return C + t * v
