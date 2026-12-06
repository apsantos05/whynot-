"""Story 07.12 Bally Club, véspera de feriado: folha de calendário arrancando.
uso: python3 bally_0712_calendario.py <dir fraunces> <logo.png> <saida.png>"""
import sys, base64, pathlib, asyncio
from playwright.async_api import async_playwright

FD, LOGO, OUT = sys.argv[1:4]
b64 = lambda p: base64.b64encode(pathlib.Path(p).read_bytes()).decode()

# folha 800x720; canto inferior direito dobrado
W, H = 800, 720
P1, P2, C = (W, 400), (450, H), (W, H)
dx, dy = P2[0]-P1[0], P2[1]-P1[1]
t = ((C[0]-P1[0])*dx + (C[1]-P1[1])*dy) / (dx*dx+dy*dy)
F = (P1[0]+t*dx, P1[1]+t*dy)
R = (2*F[0]-C[0], 2*F[1]-C[1])  # reflexo do canto
curl = f"polygon({P1[0]}px {P1[1]}px, {P2[0]}px {P2[1]}px, {R[0]:.0f}px {R[1]:.0f}px)"
cut = f"polygon(0 0, {W}px 0, {P1[0]}px {P1[1]}px, {P2[0]}px {P2[1]}px, 0 {H}px)"

html = f"""<html><head><style>
@font-face{{font-family:F;src:url(data:font/woff2;base64,{b64(FD+'/fraunces-latin-full-normal.woff2')})}}
@font-face{{font-family:F;font-style:italic;src:url(data:font/woff2;base64,{b64(FD+'/fraunces-latin-full-italic.woff2')})}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;overflow:hidden;font-family:F;color:#f6efe2;
 background:radial-gradient(120% 70% at 50% 30%,#3a1420 0%,#1c0a10 55%,#0d0508 100%);position:relative}}
.grain{{position:absolute;inset:0;opacity:.18;background-image:repeating-radial-gradient(circle at 13% 17%,#fff0 0 2px,#ffffff08 3px 4px)}}
.logo{{position:absolute;left:90px;top:96px;width:210px}}
.onde{{position:absolute;right:90px;top:104px;text-align:right;font-size:30px;line-height:1.3;font-variation-settings:'opsz' 30;color:#e9dccb}}
.onde b{{font-weight:600;color:#fff}}
.cal{{position:absolute;left:140px;top:250px;width:{W}px;height:{H}px;transform:rotate(-3deg)}}
.sheet{{position:absolute;inset:0;border-radius:14px;background:#f4ede0;color:#1d0d12}}
.back{{background:#efe6d6;box-shadow:0 40px 80px #0009}}
.front{{clip-path:{cut};background:linear-gradient(180deg,#fbf6ec,#f1e9da)}}
.top{{height:120px;border-radius:14px 14px 0 0;background:#c8102e;color:#fff;display:flex;align-items:center;justify-content:center;
 font-size:46px;letter-spacing:.32em;text-transform:uppercase;font-weight:600;font-variation-settings:'opsz' 40}}
.num{{padding-left:60px;font-size:400px;line-height:1;font-weight:700;font-variation-settings:'opsz' 144,'SOFT' 50;letter-spacing:-.04em;margin-top:6px}}
.dia{{padding-left:70px;font-size:56px;font-style:italic;margin-top:-18px;font-variation-settings:'opsz' 72}}
.back .rev{{position:absolute;right:30px;bottom:26px;text-align:right;color:#c8102e}}
.rev .n{{font-size:118px;font-weight:700;line-height:.9;font-variation-settings:'opsz' 144}}
.rev .t{{font-size:33px;font-style:italic;font-weight:600}}
.curl{{position:absolute;inset:0;clip-path:{curl};
 background:linear-gradient(to top left,#e8dfcf 0%,#fffaf2 30%,#f3ead9 70%,#d6c9b2 100%);filter:drop-shadow(-10px -10px 14px #0006)}}
.shade{{position:absolute;inset:0;clip-path:polygon({P1[0]}px {P1[1]}px,{P2[0]}px {P2[1]}px,{W}px {H}px);background:linear-gradient(to bottom right,#0000 40%,#0002 70%,#0000)}}
.rings{{position:absolute;left:0;right:0;top:-26px;display:flex;justify-content:space-evenly;z-index:5}}
.rings i{{width:22px;height:60px;border-radius:12px;background:linear-gradient(90deg,#6d6d6d,#e9e9e9 45%,#7a7a7a)}}
.h1{{position:absolute;left:0;right:0;top:1035px;text-align:center;font-size:136px;line-height:.92;font-style:italic;font-weight:500;
 font-variation-settings:'opsz' 144,'SOFT' 100;letter-spacing:-.02em}}
.h1 em{{color:#ff4b5c;font-style:italic}}
.sub{{position:absolute;left:0;right:0;top:1300px;text-align:center;font-size:40px;color:#e9dccb;font-variation-settings:'opsz' 30}}
.line{{position:absolute;left:90px;right:90px;top:1375px;text-align:center}}
.line .a{{font-size:60px;font-weight:600;font-variation-settings:'opsz' 72}}
.line .b{{font-size:31px;color:#d9c9b6;margin-top:8px;line-height:1.35}}
.preco{{position:absolute;left:140px;right:140px;top:1530px;display:flex;border:2px solid #f6efe266;border-radius:22px;overflow:hidden}}
.preco div{{flex:1;padding:20px 0;text-align:center}}
.preco div+div{{border-left:2px solid #f6efe266}}
.preco small{{display:block;font-size:26px;color:#d9c9b6}}
.preco b{{font-size:48px;font-weight:600}}
.preco .f b{{color:#ff4b5c}}
.link{{position:absolute;left:0;right:0;top:1668px;text-align:center;font-size:30px;color:#e9dccb}}
.link b{{color:#fff}}
</style></head><body><div class=grain></div>
<img class=logo src="data:image/png;base64,{b64(LOGO)}">
<div class=onde><b>Bally Club</b><br>segunda, 22h</div>
<div class=cal>
 <div class=rings><i></i><i></i><i></i><i></i><i></i><i></i></div>
 <div class="sheet back"><div class=top>dezembro</div>
  <div class=rev><div class=n>08</div><div class=t>terça, feriado</div></div></div>
 <div class="sheet front"><div class=top>dezembro</div><div class=num>07</div><div class=dia>segunda</div></div>
 <div class=shade></div><div class=curl></div>
</div>
<div class=h1>amanhã<br>é <em>feriado.</em></div>
<div class=sub>então hoje é segunda com cara de sexta.</div>
<div class=line><div class=a>Léo Benício e Gabriel</div>
 <div class=b>+ Aloira, Thiago Guimarães, Camuri e Mexikanno</div></div>
<div class=preco><div><small>homem até 00h</small><b>R$ 20</b></div><div class=f><small>mulher até 00h</small><b>free</b></div></div>
<div class=link>com nome na lista. <b>link do grupo abaixo ↓</b></div>
</body></html>"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width':1080,'height':1920})
        await pg.set_content(html); await pg.wait_for_timeout(400)
        await pg.screenshot(path=OUT); await b.close()
asyncio.run(main())
