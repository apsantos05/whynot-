"""Segunda 07.12 na Bally (véspera de feriado): story com lista vip no grupo e espaço pro link.
Infos tiradas do flyer da Bally: Léo Benício e Gabriel + Aloira, Thiago Guimarães, Camuri, Mexikanno; 22h; Av. Dr. Alberto Andaló, 3837.
Valores: homem R$ 20 e mulher free até 00h (nome na lista). Paleta preto e ouro (combina com a Bally), Fraunces da why not?.
Uso: python3 bally_0712_story.py <pasta fontes fraunces> <fundo.png> <logo dourada.png> <saida.png>"""
import sys, base64, random
import numpy as np
from PIL import Image, ImageChops, ImageFilter, ImageOps, ImageEnhance
from playwright.sync_api import sync_playwright

FD, FUNDO, LOGO, OUT = sys.argv[1:5]
W, H = 1080, 1920
b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
CREME, OURO, OURO2, MED = '#fff4dc', '#f0c96a', '#d9a441', '#ead9b4'
CSS = f"""@font-face{{font-family:Fr;font-style:italic;font-weight:100 900;src:url(data:font/woff2;base64,{b64(FD+'/fraunces-latin-full-italic.woff2')})}}
@font-face{{font-family:FrR;font-weight:100 900;src:url(data:font/woff2;base64,{b64(FD+'/fraunces-latin-full-normal.woff2')})}}
*{{margin:0;padding:0;box-sizing:border-box}} body{{width:{W}px;height:{H}px;background:transparent;position:relative;overflow:hidden}}
.a{{position:absolute}}
.m{{position:absolute;font-family:FrR;font-weight:430;color:{MED};white-space:nowrap;letter-spacing:.01em;font-feature-settings:"lnum";text-shadow:0 1px 14px rgba(10,6,2,.95)}}
.it{{font-family:Fr;font-style:italic;letter-spacing:-.03em;line-height:.95;text-shadow:0 4px 40px rgba(10,6,2,.7)}}
.big{{font-family:Fr;font-style:italic;font-weight:760;letter-spacing:-.04em;line-height:.88;
  background:linear-gradient(180deg,#fffaf0 0%,#ffe6a8 38%,{OURO} 70%,#c98f2c 100%);-webkit-background-clip:text;color:transparent;
  filter:drop-shadow(0 0 26px rgba(240,190,90,.45)) drop-shadow(0 6px 30px rgba(10,6,2,.8))}}
.pill{{position:absolute;font-family:FrR;font-weight:600;color:#1a1004;background:linear-gradient(90deg,#ffe3a0,{OURO2});border-radius:999px;white-space:nowrap;letter-spacing:.06em}}
.fio{{position:absolute;height:1.5px;background:linear-gradient(90deg,{OURO},rgba(240,201,106,0))}}"""
HTML = (f"<img src='data:image/png;base64,{b64(LOGO)}' class='a' style='left:64px;top:236px;width:230px;filter:drop-shadow(0 4px 14px rgba(0,0,0,.85))'>"
        f"<div class='m' style='right:64px;top:240px;font-size:30px;text-align:right;color:{CREME}'>segunda, 07.12<br><span style='color:{MED}'>na Bally Club, 22h</span></div>"
        f"<div class='pill' style='left:66px;top:420px;font-size:34px;padding:10px 28px'>amanhã é feriado</div>"
        f"<div class='a big' style='left:54px;top:500px;font-size:186px'>véspera<br>de feriado.</div>"
        f"<div class='m' style='left:66px;top:868px;font-size:40px;color:{CREME}'>segunda com cara de sexta.</div>"
        f"<div class='m' style='left:66px;top:972px;font-size:26px;letter-spacing:.12em;color:{OURO}'>AO VIVO</div>"
        f"<div class='a it' style='left:60px;top:1010px;font-size:112px;font-weight:660;color:{CREME}'>Léo Benício<br><span style='color:{OURO}'>e Gabriel</span></div>"
        f"<div class='m' style='left:66px;top:1240px;font-size:38px;color:{CREME}'>+ Aloira, Thiago Guimarães,</div>"
        f"<div class='m' style='left:66px;top:1288px;font-size:38px;color:{CREME}'>Camuri e Mexikanno</div>"
        f"<div class='fio' style='left:64px;top:1372px;width:952px'></div>"
        f"<div class='a it' style='left:62px;top:1392px;font-size:72px;font-weight:660;color:{CREME}'>lista vip no grupo</div>"
        f"<div class='m' style='left:64px;top:1484px;font-size:36px;color:{CREME};line-height:1.45'>homem R$ 20 até 00h<br><span style='color:{OURO}'>mulher free até 00h</span></div>"
        f"<div class='m' style='left:64px;top:1594px;font-size:30px'>com nome na lista. link do grupo abaixo ↓</div>")

src = Image.open(FUNDO).convert('RGB')
im = ImageOps.fit(src, (W, H), Image.LANCZOS)
im = ImageEnhance.Contrast(im).enhance(1.08)
# tom quente (preto -> âmbar -> champanhe), mantendo um pouco da cor original
g = ImageOps.autocontrast(ImageOps.grayscale(im), cutoff=.5)
tom = lambda v, a, b, c: (round(a + (b - a) * min(1, v / 255 * 1.7)) if v / 255 < .6 else round(b + (c - b) * (v / 255 - .6) / .4))
duo = Image.merge('RGB', [g.point(lambda v, a=a, b=b, c=c: tom(v, a, b, c)) for a, b, c in zip((10, 6, 2), (150, 92, 24), (255, 240, 205))])
mix = Image.blend(duo, im, .4).filter(ImageFilter.UnsharpMask(1.2, 40, 2))
x = np.linspace(0, 1, W)[None, :]; y = np.linspace(0, 1, H)[:, None]
k = np.clip(.62 * (1 - np.clip((x - .2) / .75, 0, 1)) ** 1.2 + .5 * np.clip(1 - y / .2, 0, 1) + .55 * np.clip((y - .62) / .28, 0, 1), 0, .9)
arr = np.asarray(mix).astype(float) * (1 - k[..., None]) + np.array([10, 6, 2]) * k[..., None]
bg = Image.fromarray(arr.clip(0, 255).astype(np.uint8)).convert('RGBA')
with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(viewport={'width': W, 'height': H})
    pg.set_content(f"<style>{CSS}</style>{HTML}"); pg.evaluate('document.fonts.ready.then(()=>0)'); pg.wait_for_timeout(300)
    pg.screenshot(path=OUT + '.t.png', omit_background=True); br.close()
import os
bg.alpha_composite(Image.open(OUT + '.t.png')); os.remove(OUT + '.t.png')
random.seed(7); n = Image.effect_noise((W, H), 22).convert('RGB')
Image.blend(bg.convert('RGB'), ImageChops.overlay(bg.convert('RGB'), n), .06).save(OUT); print(OUT)
