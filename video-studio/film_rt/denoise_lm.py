"""light maps: denoise (OIDN through Blender's compositor is not needed: small bilateral + dilate) and save as RGBM-free half float EXR-like .bin (uint16 half)"""
import numpy as np, sys, glob, os, json
from scipy.ndimage import distance_transform_edt, median_filter
W = os.environ.get('FILM3D_WORK', '/home/user/p1work') + '/rt'; M = {}
for f in glob.glob(W + '/lm_*.npy'):
    a = np.load(f); v = a.sum(2) > 0; med = median_filter(a, size=(3, 3, 1)); L, M_ = a.mean(2), med.mean(2); hot = L > M_ * 1.6 + .01; a[hot & v] = med[hot & v]   # fireflies
    k = [1, 4, 6, 4, 1]; room = 'lm_room' in f   # rooms are lit by little bounced light: more and wider passes
    for st, sg in ((1, .5), (2, .40), (4, .30), (2, .25), (1, .22)) if room else ((1, .22),):
        la = np.log(a.mean(2) + .02); num = np.zeros_like(a); den = np.zeros(a.shape[:2])
        for i in range(-2, 3):
            for j in range(-2, 3): q = (i * st, j * st); b = np.roll(a, q, (0, 1)); lb = np.roll(la, q, (0, 1)); w = k[i + 2] * k[j + 2] * np.exp(-((la - lb) / sg) ** 2) * np.roll(v, q, (0, 1)); num += b * w[..., None]; den += w
        a = np.where(den[..., None] > 0, num / np.maximum(den, 1e-9)[..., None], a)
    idx = distance_transform_edt(~v, return_distances=False, return_indices=True); a = a[idx[0], idx[1]]
    n = os.path.basename(f)[3:-4]; h = np.concatenate([a, np.ones_like(a[..., :1])], 2).astype(np.float16); h.tofile(f'{W}/lm_{n}.bin'); M[n] = a.shape[0]; print(n, a.shape, a.mean().round(3), a.max().round(2))
json.dump(M, open(W + '/lm.json', 'w'))
