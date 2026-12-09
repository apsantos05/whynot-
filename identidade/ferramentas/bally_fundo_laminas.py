"""Fundo preto com lâminas brilhantes (padrão Bally). uso: python3 bally_fundo_laminas.py W H saida.png [seed]"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
W, H, OUT = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; seed = int(sys.argv[4]) if len(sys.argv) > 4 else 3
rng = np.random.default_rng(seed); S = max(W, H)
img = np.zeros((H, W, 3), np.float32) + 4
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
ang = np.deg2rad(-58); d = np.array([np.cos(ang), np.sin(ang)])          # direção das lâminas
n = np.array([-d[1], d[0]])
proj = xx * n[0] + yy * n[1]; along = xx * d[0] + yy * d[1]
lo, hi = proj.min(), proj.max(); pos = lo
glow = np.zeros((H, W), np.float32)
while pos < hi:
    w = rng.uniform(.05, .16) * S
    t = (proj - pos) / w
    m = (t >= 0) & (t < 1)
    base = rng.uniform(8, 26)
    # brilho que corre ao longo da lâmina (reflexo)
    c = rng.uniform(along.min(), along.max()); sp = rng.uniform(.15, .45) * S
    refl = np.exp(-((along - c) / sp) ** 2) * rng.uniform(10, 45)
    shade = base + (1 - t) * 14 + refl * (1 - t) ** 2
    img[m] = shade[m][:, None] * np.array([1, 1, 1.06])
    # aresta iluminada
    e = np.exp(-((proj - pos) / (S * .0016)) ** 2) * np.exp(-((along - c) / (sp * 1.3)) ** 2)
    glow += e * rng.uniform(.4, 1.0)
    pos += w + rng.uniform(0, .01) * S
img += glow[:, :, None] * 210
g = Image.fromarray(np.clip(glow * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(S * .006))
img += np.array(g, np.float32)[:, :, None] * .35
# vinheta: centro mais escuro pras pessoas lerem
r = np.sqrt(((xx - W / 2) / (W * .55)) ** 2 + ((yy - H * .45) / (H * .5)) ** 2)
img *= (0.55 + 0.45 * np.clip(r, 0, 1.2) / 1.2)[:, :, None]
Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)).save(OUT)
