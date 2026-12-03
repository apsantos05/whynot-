"""Quinta 03.12 na Bally: arte especial do dia (OPEN GIN 22h–23h + line + lista vip até 00h).
Saídas: story 1080x1920 (com espaço pro link do grupo) e whats 1080x1350 (pra mandar no WhatsApp).
Fundo novo do ElevenLabs (gin tônica no balcão, pista violeta ao fundo), graduado em violeta mantendo o brilho do gelo.
Fraunces, mesmo sistema das artes da quinta.
Uso: python3 quinta_0312_opengin.py <pasta fontes fraunces> <fundo.png>"""
import os, sys, base64, random
import numpy as np
from PIL import Image, ImageChops, ImageFilter, ImageOps
from playwright.sync_api import sync_playwright

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FD, FUNDO = sys.argv[1], sys.argv[2]
P = R + '/quintas-bally/semanas/2026-12-03/'; LL = R + '/assets/logo/lavanda/logo-why-not-lavanda.png'
b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
sm = lambda t: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, t)))
CREME, LAV, MED = '#f4eefb', '#c6b0ff', '#cfc3e6'
NOMES = ['Mari Ferro', 'Possani', 'Maycon Beats', 'Maka', 'Mexikanno']

def css(W, H):
    return f"""@font-face{{font-family:Fr;font-style:italic;font-weight:100 900;src:url(data:font/woff2;base64,{b64(FD+'/fraunces-latin-full-italic.woff2')})}}
@font-face{{font-family:FrR;font-weight:100 900;src:url(data:font/woff2;base64,{b64(FD+'/fraunces-latin-full-normal.woff2')})}}
*{{margin:0;padding:0;box-sizing:border-box}} body{{width:{W}px;height:{H}px;background:transparent;position:relative;overflow:hidden}}
.a{{position:absolute}}
.m{{position:absolute;font-family:FrR;font-weight:420;color:{MED};white-space:nowrap;letter-spacing:.01em;font-feature-settings:"lnum";text-shadow:0 1px 14px rgba(8,4,18,.9)}}
.c{{color:{CREME}}} .l{{color:{LAV}}}
.it{{font-family:Fr;font-style:italic;letter-spacing:-.03em;line-height:.95;text-shadow:0 4px 40px rgba(8,4,18,.6)}}
.gin{{font-family:Fr;font-style:italic;font-weight:760;color:#fbf8ff;letter-spacing:-.04em;line-height:.86;
  text-shadow:0 0 30px rgba(198,176,255,.75),0 0 80px rgba(150,110,255,.45),0 6px 40px rgba(8,4,18,.7)}}
.pill{{position:absolute;font-family:FrR;font-weight:560;color:#140a26;background:{LAV};border-radius:999px;white-space:nowrap;letter-spacing:.02em}}
.fio{{position:absolute;height:1.5px;background:linear-gradient(90deg,{LAV},rgba(198,176,255,0))}}"""

def nomes(top, big, small, gap):
    h = f"<div class='m l' style='left:64px;top:{top}px;font-size:{round(small*.42)}px;letter-spacing:.08em'>line de hoje</div>"
    y = top + round(small * .62)
    h += f"<div class='a it' style='left:60px;top:{y}px;font-size:{big}px;font-weight:640;color:{CREME}'>Mari Ferro</div>"
    y += round(big * 1.0)
    linha = lambda t: f"<span style='color:{CREME}'>{t}</span>"
    rest = NOMES[1:]
    h += (f"<div class='a it' style='left:62px;top:{y}px;font-size:{small}px;font-weight:440;color:{LAV};white-space:nowrap'>"
          f"{rest[0]} <span style='color:{CREME}'>{rest[1]}</span></div>")
    h += (f"<div class='a it' style='left:62px;top:{y + gap}px;font-size:{small}px;font-weight:440;color:{LAV};white-space:nowrap'>"
          f"<span style='color:{CREME}'>{rest[2]}</span> {rest[3]}</div>")
    return h

def story():
    W, H = 1080, 1920
    h = (f"<img src='data:image/png;base64,{b64(LL)}' class='a' style='left:64px;top:240px;width:200px;filter:drop-shadow(0 4px 14px rgba(0,0,0,.85))'>"
         f"<div class='m c' style='right:64px;top:254px;font-size:30px;text-align:right'>quinta, 03.12<br><span style='color:{MED}'>na Bally Club</span></div>"
         f"<div class='a it' style='left:60px;top:400px;font-size:96px;font-weight:620;color:{LAV}'>é hoje.</div>"
         f"<div class='a gin' style='left:52px;top:505px;font-size:232px'>open<br>gin</div>"
         f"<div class='pill' style='left:66px;top:990px;font-size:38px;padding:10px 26px'>das 22h às 23h</div>"
         f"<div class='m c' style='left:66px;top:1068px;font-size:40px'>pra todo mundo.</div>"
         f"<div class='m l' style='left:66px;top:1120px;font-size:34px'>chega cedo pra aproveitar.</div>"
         + nomes(1196, 104, 56, 64) +
         f"<div class='fio' style='left:64px;top:1462px;width:952px'></div>"
         f"<div class='a it' style='left:62px;top:1480px;font-size:70px;font-weight:640;color:{CREME}'>lista vip até 00h</div>"
         f"<div class='m c' style='left:64px;top:1568px;font-size:32px'>homem R$ 20 e mulher vip, com nome na lista</div>"
         f"<div class='m l' style='left:64px;top:1612px;font-size:30px'>lista fecha às 21h. link do grupo abaixo ↓</div>")
    return W, H, h, 'story_quinta_03.12_open-gin.png'

def whats():
    W, H = 1080, 1350
    h = (f"<img src='data:image/png;base64,{b64(LL)}' class='a' style='left:60px;top:56px;width:180px;filter:drop-shadow(0 4px 14px rgba(0,0,0,.85))'>"
         f"<div class='m c' style='right:60px;top:66px;font-size:27px;text-align:right'>quinta, 03.12<br><span style='color:{MED}'>na Bally Club</span></div>"
         f"<div class='a it' style='left:56px;top:190px;font-size:76px;font-weight:620;color:{LAV}'>é hoje.</div>"
         f"<div class='a gin' style='left:48px;top:272px;font-size:200px'>open<br>gin</div>"
         f"<div class='pill' style='left:62px;top:672px;font-size:32px;padding:8px 22px'>das 22h às 23h</div>"
         f"<div class='m c' style='left:62px;top:736px;font-size:34px'>pra todo mundo. chega cedo.</div>"
         + nomes(806, 86, 46, 54) +
         f"<div class='fio' style='left:60px;top:1030px;width:960px'></div>"
         f"<div class='a it' style='left:58px;top:1048px;font-size:62px;font-weight:640;color:{CREME}'>lista vip até 00h</div>"
         f"<div class='m c' style='left:60px;top:1128px;font-size:29px'>homem R$ 20 e mulher vip, com nome na lista</div>"
         f"<div class='m l' style='left:60px;top:1170px;font-size:28px'>lista fecha às 21h. entra no grupo pelo link da mensagem.</div>")
    return W, H, h, 'whats_quinta_03.12_open-gin.png'

def fundo(W, H):
    src = Image.open(FUNDO).convert('RGB')
    im = ImageOps.fit(src, (W, H), Image.LANCZOS, centering=(.5, .62))
    g = ImageOps.autocontrast(ImageOps.grayscale(im), cutoff=.6)
    tom = lambda v, c0, c1, c2: (round(c0 + (c1 - c0) * min(1, v / 255 * 1.7)) if v / 255 < .6 else round(c1 + (c2 - c1) * (v / 255 - .6) / .4))
    duo = Image.merge('RGB', [g.point(lambda v, a=a, b=b, c=c: tom(v, a, b, c)) for a, b, c in zip((6, 3, 14), (74, 32, 140), (232, 220, 255))])
    mix = Image.blend(duo, ImageOps.autocontrast(im, cutoff=.4), .28).filter(ImageFilter.UnsharpMask(1.2, 40, 2))
    # escurece à esquerda (coluna do texto) e no topo; a direita fica mais viva pros copos
    x = np.linspace(0, 1, W)[None, :]; y = np.linspace(0, 1, H)[:, None]
    k = np.clip(.78 * (1 - np.clip((x - .15) / .75, 0, 1)) ** 1.3 + .45 * np.clip(1 - y / .22, 0, 1) + .55 * np.clip((y - .80) / .2, 0, 1), 0, .9)
    arr = np.asarray(mix).astype(float) * (1 - k[..., None]) + np.array([6, 3, 14]) * k[..., None]
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8)).convert('RGBA')

for W, H, html, nome in (story(), whats()):
    bg = fundo(W, H)
    with sync_playwright() as p:
        br = p.chromium.launch(); pg = br.new_page(viewport={'width': W, 'height': H})
        pg.set_content(f"<style>{css(W, H)}</style>{html}"); pg.evaluate('document.fonts.ready.then(()=>0)'); pg.wait_for_timeout(300)
        pg.screenshot(path=P + '_t.png', omit_background=True); br.close()
    bg.alpha_composite(Image.open(P + '_t.png')); os.remove(P + '_t.png')
    random.seed(9); n = Image.effect_noise((W, H), 22).convert('RGB'); out = Image.blend(bg.convert('RGB'), ImageChops.overlay(bg.convert('RGB'), n), .06)
    out.save(P + nome); print(nome)
