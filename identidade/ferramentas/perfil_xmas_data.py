"""Foto de perfil why not? XMAS com "XMAS PARTY 18.12" embaixo da logo.
uso: python3 perfil_xmas_data.py <pasta fontes> <logo dourada> <luzes.png> <saida.png>"""
import sys, os, base64, subprocess
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
FD, LOGO, LUZ, OUT = sys.argv[1:5]; S = 1080
subprocess.run(['python3', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'perfil_xmas.py'), LOGO, LUZ, '/tmp/_perfil_base.png', '540', '640'], check=True)
b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
PF = FD + '/fontsource-playfair-display-5.3.0/package/files/'; CZ = FD + '/fontsource-cinzel-5.3.0/package/files/'
html = f"""<style>@font-face{{font-family:P;font-style:italic;src:url(data:font/woff2;base64,{b64(PF+'playfair-display-latin-400-italic.woff2')})}}
@font-face{{font-family:C;src:url(data:font/woff2;base64,{b64(CZ+'cinzel-latin-400-normal.woff2')})}}
*{{margin:0}} body{{width:{S}px;height:{S}px;background:transparent;position:relative}}
.c{{position:absolute;left:0;right:0;text-align:center}}
.ouro{{font-family:P;font-style:italic;line-height:1;background:linear-gradient(180deg,#fff1c8 0%,#e8c46e 45%,#b8862b 72%,#f3d98f 100%);
 -webkit-background-clip:text;color:transparent;filter:drop-shadow(0 3px 10px rgba(0,0,0,.9))}}
.cap{{font-family:C;color:#f3e2b6;letter-spacing:.3em;padding-left:.3em;text-shadow:0 2px 6px rgba(0,0,0,.95)}}</style>
<div class='c cap' style='top:752px;font-size:50px'>XMAS PARTY</div>
<div class='c ouro' style='top:812px;font-size:124px'>18.12</div>"""
with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(viewport={'width': S, 'height': S})
    pg.set_content(html); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
    pg.screenshot(path='/tmp/_perfil_txt.png', omit_background=True); br.close()
im = Image.open('/tmp/_perfil_base.png').convert('RGBA'); im.alpha_composite(Image.open('/tmp/_perfil_txt.png')); im.convert('RGB').save(OUT)
m = Image.new('L', (S, S), 0); ImageDraw.Draw(m).ellipse((0, 0, S - 1, S - 1), fill=255)
pv = Image.new('RGB', (S, S), (250, 250, 250)); pv.paste(im.convert('RGB'), (0, 0), m); pv.save(OUT.replace('.png', '_previa-circulo.png'))
print(OUT)
