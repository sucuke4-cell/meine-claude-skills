"""Flame sheets get a soft foot (else a hard orange edge shows at the legs): python3 feet.py t3 tex"""
import sys, numpy as np
from PIL import Image
for n in ('lash1', 'lash2', 'lick1'):
    a = np.array(Image.open(f'{sys.argv[1]}/{n}.png')); y = np.arange(256) / 255; b = np.clip((.93 - y) / .30, 0, 1) ** .8; a[..., 3] = (a[..., 3] * np.tile(b, 4)[:, None]).astype(np.uint8); Image.fromarray(a).save(f'{sys.argv[2]}/new_flip_{n}_4x4.png')
