"""Foto de perfil why not? para a XMAS: logo dourada no centro, luzes de natal penduradas em cima, fundo veludo escuro.
Uso: python3 perfil_xmas.py <logo_dourada.png> <luzes.png (fundo preto)> <saida.png>"""
import sys
import numpy as np
from PIL import Image, ImageFilter, ImageChops

LOGO, LUZ, OUT = sys.argv[1:4]
W_LOGO = int(sys.argv[4]) if len(sys.argv) > 4 else 760; CY = int(sys.argv[5]) if len(sys.argv) > 5 else 640
S = 1080
# fundo: veludo vinho com vinheta (o perfil é recortado em círculo)
y, x = np.mgrid[0:S, 0:S] / S
r = np.sqrt((x - .5) ** 2 + (y - .56) ** 2)
k = np.clip(1 - r / .62, 0, 1) ** 1.6
c0, c1 = np.array([8, 2, 3]), np.array([70, 6, 12])
bg = (c0 + (c1 - c0) * k[..., None]).astype(np.uint8)
fundo = Image.fromarray(bg)
# luzes: tela (screen) sobre o fundo, preto do arquivo some
# luzes maiores e mais perto da logo: amplia 1.35x e desce o varal
L0 = Image.open(LUZ).convert('RGB'); z = round(S * 1.35)
L0 = L0.resize((z, z), Image.LANCZOS).point(lambda v: max(0, v - 10) * 1.06)
luz = Image.new('RGB', (S, S)); luz.paste(L0, (-(z - S) // 2, 40))
fundo = ImageChops.screen(fundo, luz)
# logo dourada centralizada um pouco abaixo do meio, com brilho quente atrás
lg = Image.open(LOGO).convert('RGBA')
# dourado mais rico (o arquivo base é creme): remapeia a luminância para ouro escuro -> ouro claro
lum = lg.convert('L'); lo, hi = lum.getextrema()
f = lambda a, b: (lambda v: round(a + (b - a) * max(0, min(1, (v - lo) / max(1, hi - lo))) ** 1.1))
gold = Image.merge('RGB', [lum.point(f(a, b)) for a, b in zip((110, 66, 14), (255, 222, 140))]); gold.putalpha(lg.split()[3]); lg = gold
w = W_LOGO; lg = lg.resize((w, round(lg.height * w / lg.width)), Image.LANCZOS)
px, py = (S - w) // 2, CY - lg.height // 2
glow = Image.new('RGBA', (S, S), (0, 0, 0, 0)); a = Image.new('L', (S, S), 0)
a.paste(lg.split()[3], (px, py)); a = a.filter(ImageFilter.GaussianBlur(28)).point(lambda v: int(v * .55))
glow = Image.merge('RGBA', [Image.new('L', (S, S), 255), Image.new('L', (S, S), 190), Image.new('L', (S, S), 90), a])
out = fundo.convert('RGBA'); out.alpha_composite(glow)
sh = Image.new('RGBA', (S, S), (0, 0, 0, 0)); sa = Image.new('L', (S, S), 0); sa.paste(lg.split()[3], (px, py + 8))
sh.putalpha(sa.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * .7))); out.alpha_composite(sh)
out.alpha_composite(lg, (px, py))
out.convert('RGB').save(OUT)
# prévia em círculo, como aparece no Instagram
m = Image.new('L', (S, S), 0); from PIL import ImageDraw; ImageDraw.Draw(m).ellipse((0, 0, S - 1, S - 1), fill=255)
pv = Image.new('RGB', (S, S), (250, 250, 250)); pv.paste(out.convert('RGB'), (0, 0), m); pv.save(OUT.replace('.png', '_previa-circulo.png'))
print(OUT)
