"""Quinta 03.12 na Bally: feed 1080x1350 com a line (Mari Ferro, Possani, Maycon Beats, Maka, Mexikanno).
Fundo novo gerado no ElevenLabs (pista com lasers lilás). Tipografia da casa (Fraunces), paleta lavanda.
Uso: python3 quinta_0312.py <pasta fontes fraunces>"""
import os, sys, base64, random
from PIL import Image, ImageChops, ImageFilter
from playwright.sync_api import sync_playwright
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FD = sys.argv[1]
P = R + '/quintas-bally/semanas/2026-12-03/'; LL = R + '/assets/logo/lavanda/logo-why-not-lavanda.png'
b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
sm = lambda t: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, t)))
DEST, MED, AC = '#f1ecf8', '#bfb4d2', '#c9b4ff'
W, H = 1080, 1350
CSS = f"""@font-face{{font-family:Fr;font-style:italic;font-weight:100 900;src:url(data:font/woff2;base64,{b64(FD+'/fraunces-latin-full-italic.woff2')})}}
@font-face{{font-family:FrR;font-weight:100 900;src:url(data:font/woff2;base64,{b64(FD+'/fraunces-latin-full-normal.woff2')})}}
*{{margin:0;padding:0;box-sizing:border-box}} body{{width:{W}px;height:{H}px;background:transparent;position:relative;overflow:hidden}}
.t{{position:absolute;left:68px;font-family:Fr;font-style:italic;font-weight:440;color:{DEST};line-height:.98;letter-spacing:-.014em;white-space:nowrap;font-variation-settings:"WONK" 0;text-shadow:0 2px 30px rgba(10,4,20,.7)}}
.a{{color:{AC}}}
.m{{position:absolute;left:72px;font-family:FrR;font-weight:400;color:{MED};white-space:nowrap;font-variation-settings:"opsz" 14,"WONK" 0;letter-spacing:.012em;font-feature-settings:"lnum";text-shadow:0 1px 16px rgba(10,4,20,.9)}}
.c{{color:{DEST}}} .r{{position:absolute;left:72px;height:2px;width:130px;background:{AC}}}"""
HTML = (f"<img src='data:image/png;base64,{b64(LL)}' style='position:absolute;left:72px;top:66px;width:190px;filter:drop-shadow(0 4px 14px rgba(0,0,0,.85))'>"
  "<div class='m' style='left:auto;right:72px;top:88px;font-size:25px'>quinta, por que não?</div>"
  "<div class='m c' style='top:800px;font-size:29px'>quinta, 03.12, na Bally Club</div>"
  "<div class='t' style='top:846px;font-size:112px'>DJ <span class='a'>Mari Ferro.</span></div>"
  "<div class='r' style='top:990px'></div>"
  "<div class='t' style='top:1020px;font-size:62px'>Possani</div>"
  "<div class='t' style='left:560px;top:1020px;font-size:62px'>Maycon Beats</div>"
  "<div class='t' style='top:1094px;font-size:62px'>Maka</div>"
  "<div class='t' style='left:560px;top:1094px;font-size:62px'>Mexikanno</div>"
  "<div class='m c' style='top:1206px;font-size:28px'>ingressos no link da bio.</div>")
def coluna(f):
    c = Image.new('L', (1, H)); c.putdata([round(255 * min(1, max(0, f(y)))) for y in range(H)]); return c.resize((W, H))
bg = Image.open(P + 'fundo_elevenlabs.png').convert('RGB').resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 40, 2))
esc = lambda y: .35 * (1 - sm((y - 40) / 200)) + .82 * sm((y - 560) / 330)
bg = Image.composite(Image.new('RGB', (W, H), (8, 5, 14)), bg, coluna(esc)).convert('RGBA')
with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(viewport={'width': W, 'height': H})
    pg.set_content(f"<style>{CSS}</style>{HTML}"); pg.evaluate('document.fonts.ready.then(()=>0)'); pg.wait_for_timeout(300)
    pg.screenshot(path=P + '_t.png', omit_background=True); br.close()
bg.alpha_composite(Image.open(P + '_t.png')); os.remove(P + '_t.png')
random.seed(9); n = Image.effect_noise((W, H), 20).convert('RGB'); out = Image.blend(bg.convert('RGB'), ImageChops.overlay(bg.convert('RGB'), n), .05)
out.save(P + 'feed_quinta_03.12.png'); print('ok')
