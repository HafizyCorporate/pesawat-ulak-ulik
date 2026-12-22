"""Pemandangan luar jendela (tidak fokus) dari HDRI CC0 'park'. python outside.py park.npy out.png"""
import sys, numpy as np, cv2
a = np.load(sys.argv[1]).astype(np.float32)[28:152, 52:222]; r = np.random.default_rng(3)
a = np.clip(a / .42, 0, 1.6); im = cv2.resize(a, (1536, 1024), interpolation=cv2.INTER_CUBIC); im = np.clip(im, 0, None) ** (1 / 2.2)
def disc(im, x, y, q, c, al):
    m = np.zeros(im.shape[:2], np.float32); cv2.circle(m, (int(x), int(y)), int(q), 1., -1, cv2.LINE_AA); m = cv2.GaussianBlur(m, (0, 0), 1.6)[..., None] * al; return im * (1 - m) + np.array(c, np.float32) * m
im = cv2.GaussianBlur(im, (0, 0), 5)
for _ in range(1500):   # dedaunan bokeh di kiri & atas kanan
    x = abs(r.normal(0, 230)); y = r.uniform(-20, 900) - x * .25; s = True
    g = r.uniform(.12, .62); c = (g * r.uniform(.55, .95), g * 1.12, g * r.uniform(.25, .45))
    if r.random() < .13: c = (.98, .95, .72)
    im = disc(im, x, y, r.uniform(13, 34), c, r.uniform(.35, .85))
cv2.imwrite(sys.argv[2], (np.clip(im, 0, 1)[..., ::-1] * 255).astype(np.uint8))
