"""É HOJE (quinta 03.12): story do dia, com lista fechando às 21h e espaço pro link do grupo.
Base: na Bally: STORY 1080x1920 de esquenta (mesmo padrão do feed), cartaz tipográfico com a line em nomes grandes.
Fundo novo do ElevenLabs (flash na pista, confete) em duotone preto -> violeta -> lavanda. Fraunces.
Uso: python3 quinta_0312.py <pasta fontes fraunces> <fundo.png>"""
import os, sys, base64, random
from PIL import Image, ImageChops, ImageFilter, ImageOps
from playwright.sync_api import sync_playwright
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FD, FUNDO = sys.argv[1], sys.argv[2]
P = R + '/quintas-bally/semanas/2026-12-03/'; LL = R + '/assets/logo/lavanda/logo-why-not-lavanda.png'
b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
sm = lambda t: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, t)))
W, H = 1080, 1920
CREME, LAV, MED = '#f4eefb', '#c6b0ff', '#cfc3e6'
NOMES = [('Mari Ferro', True), ('Possani', False), ('Maycon Beats', False), ('Maka', False), ('Mexikanno', False)]
CSS = f"""@font-face{{font-family:Fr;font-style:italic;font-weight:100 900;src:url(data:font/woff2;base64,{b64(FD+'/fraunces-latin-full-italic.woff2')})}}
@font-face{{font-family:FrR;font-weight:100 900;src:url(data:font/woff2;base64,{b64(FD+'/fraunces-latin-full-normal.woff2')})}}
*{{margin:0;padding:0;box-sizing:border-box}} body{{width:{W}px;height:{H}px;background:transparent;position:relative;overflow:hidden}}
.m{{position:absolute;font-family:FrR;font-weight:420;color:{MED};white-space:nowrap;font-variation-settings:"opsz" 14,"WONK" 0;letter-spacing:.01em;font-feature-settings:"lnum";text-shadow:0 1px 14px rgba(8,4,18,.9)}}
.c{{color:{CREME}}}
#nomes{{position:absolute;left:60px;right:60px;top:560px}}
.n{{display:block;font-family:Fr;font-style:italic;white-space:nowrap;letter-spacing:-.025em;line-height:1.0;font-variation-settings:"WONK" 1,"SOFT" 50;text-shadow:0 4px 40px rgba(8,4,18,.55)}}
.n.h{{font-weight:620;color:{CREME}}} .n.o{{font-weight:430;color:{LAV}}} .n.o:nth-child(odd){{color:{CREME}}}
.dj{{font-family:FrR;font-size:26px;letter-spacing:.06em;color:{LAV};margin:0 0 6px 6px;display:block;font-variation-settings:"opsz" 14}}"""
HTML = (f"<img src='data:image/png;base64,{b64(LL)}' style='position:absolute;left:64px;top:240px;width:200px;filter:drop-shadow(0 4px 14px rgba(0,0,0,.85))'>"
  "<div class='m c' style='right:64px;top:254px;font-size:30px;text-align:right'>quinta, 03.12<br><span style=\'color:#cfc3e6\'>na Bally Club</span></div>"

  "<div style='position:absolute;left:58px;top:520px;font-family:Fr;font-style:italic;font-weight:680;font-size:196px;line-height:1;color:#f6f1ff;letter-spacing:-.035em;text-shadow:0 0 34px rgba(198,176,255,.55),0 6px 50px rgba(8,4,18,.7)'>é hoje.</div><div id='nomes'>" + ''.join(f"<span class='n {'h' if h else 'o'}'>{n}</span>" for n, h in NOMES) + "</div>"
  "<div style='position:absolute;left:64px;top:1225px;width:952px;height:1.5px;background:linear-gradient(90deg,#c6b0ff,rgba(198,176,255,0))'></div><div style='position:absolute;left:62px;top:1250px;font-family:Fr;font-style:italic;font-weight:620;font-size:66px;letter-spacing:-.02em;line-height:1;color:#f4eefb;text-shadow:0 4px 40px rgba(8,4,18,.55)'>lista vip no grupo</div><div class='m c' style='left:64px;top:1346px;font-size:34px;line-height:1.5'>homem R$ 20 até 00h<br>mulher vip até 00h</div><div class='m' style='left:64px;top:1452px;font-size:27px'>com nome na lista</div><div class='m c' style='left:64px;top:1496px;font-size:34px;color:#c6b0ff'>lista fecha às 21h</div><div class='m c' style='left:64px;top:1566px;font-size:30px'>link do grupo abaixo ↓</div><div style='position:absolute;left:64px;top:1612px;width:560px;height:90px;'></div>"
  "")
FIT = """() => { const box = document.getElementById('nomes'); const max = box.clientWidth;
  document.querySelectorAll('.n').forEach(el => { let s = el.classList.contains('h') ? 132 : 70; el.style.fontSize = s + 'px';
    el.style.display = 'inline-block'; while (el.scrollWidth > max && s > 40) { s -= 2; el.style.fontSize = s + 'px'; } el.style.display = 'block'; });
  const r = box.getBoundingClientRect(); box.style.top = (1190 - r.height) + 'px'; return box.getBoundingClientRect().bottom; }"""
def coluna(f):
    c = Image.new('L', (1, H)); c.putdata([round(255 * min(1, max(0, f(y)))) for y in range(H)]); return c.resize((W, H))
im = ImageOps.fit(Image.open(FUNDO).convert('RGB'), (W, H), Image.LANCZOS)
g = ImageOps.autocontrast(ImageOps.grayscale(im), cutoff=.6)
def tom(v, c0, c1, c2):  # duotone preto -> violeta -> lavanda clara
    t = v / 255; return round(c0 + (c1 - c0) * min(1, t * 1.7)) if t < .6 else round(c1 + (c2 - c1) * (t - .6) / .4)
duo = Image.merge('RGB', [g.point(lambda v, a=a, b=b, c=c: tom(v, a, b, c)) for a, b, c in zip((6, 3, 14), (74, 32, 140), (232, 220, 255))])
duo = duo.filter(ImageFilter.UnsharpMask(1.2, 40, 2))
bg = Image.composite(Image.new('RGB', (W, H), (6, 3, 14)), duo, coluna(lambda y: .45 * (1 - sm((y - 150) / 280)) + .74 * sm((y - 560) / 420))).convert('RGBA')
with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(viewport={'width': W, 'height': H})
    pg.set_content(f"<style>{CSS}</style>{HTML}"); pg.evaluate('document.fonts.ready.then(()=>0)'); pg.wait_for_timeout(300)
    fim = pg.evaluate(FIT); print('nomes terminam em', round(fim)); pg.screenshot(path=P + '_t.png', omit_background=True); br.close()
bg.alpha_composite(Image.open(P + '_t.png')); os.remove(P + '_t.png')
random.seed(9); n = Image.effect_noise((W, H), 22).convert('RGB'); out = Image.blend(bg.convert('RGB'), ImageChops.overlay(bg.convert('RGB'), n), .07)
out.save(P + 'story_quinta_03.12_e-hoje.png'); print('ok')
