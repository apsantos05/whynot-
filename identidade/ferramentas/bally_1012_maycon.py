"""Quinta 10.12 Bally Club, Maycon Beats + convidados. Padrão Bally (fundo preto com lâminas, moldura, Montserrat).
Fotos reais recortadas, sem alterar rosto. uso: python3 bally_1012_maycon.py <formato: story|feed|site> <saida.png>"""
import sys, os, base64, subprocess
import numpy as np
from PIL import Image, ImageFilter, ImageOps
from playwright.sync_api import sync_playwright

FMT, OUT = sys.argv[1], sys.argv[2]
ID = '/home/claude/whynot-/identidade/'
FOTO = {  # arquivo, topo da cabeça, queixo, centro x da cabeça (px da foto original)
    'mari':    (ID + 'quintas-bally/fotos-djs/mari.png', 98, 330, 247),
    'possani': (ID + 'edicao-01/fotos-djs/possani.png', 61, 435, 504),
    'maycon':  (ID + 'edicao-01/fotos-djs/maycon.png', 35, 448, 491),
    'thiago':  (ID + 'quintas-bally/fotos-djs/thiago-guimaraes.png', 119, 368, 452),
    'mex':     (ID + 'quintas-bally/fotos-djs/mexikanno.png', 100, 737, 696),
}
LOGO_MB = '/tmp/_mb_crop.png'
_m = Image.open(ID + 'quintas-bally/logos-djs/logo_maycon-beats_branca.png').convert('RGBA'); _m.crop(_m.getbbox()).save(LOGO_MB)
LOGO_BALLY = ID + 'edicao-01/anuncio/site-bally/bally_logo_gelo.png'
b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode()

# layout por formato: tamanho, cabeças (nome: centro x, topo da cabeça y, altura da cabeça), faixa do degradê, textos
L = {
 'story': dict(W=1080, H=1920, ouro=True,
   pess={'mari': (165, 545, 180), 'mex': (918, 545, 180), 'possani': (338, 505, 196), 'thiago': (748, 505, 196), 'maycon': (540, 468, 255)},
   fade=(1010, 1250), fade_ind={'mari': (840, 990)}),
 'lista': dict(W=1080, H=1920, ouro=True,
   pess={'mari': (172, 470, 165), 'mex': (910, 470, 165), 'possani': (334, 440, 178), 'thiago': (746, 440, 178), 'maycon': (540, 408, 228)},
   fade=(840, 1040), fade_ind={'mari': (740, 880)}),
 'hoje': dict(W=1080, H=1920, ouro=True,
   pess={'mari': (172, 515, 160), 'mex': (910, 515, 160), 'possani': (334, 486, 172), 'thiago': (746, 486, 172), 'maycon': (540, 455, 220)},
   fade=(870, 1060), fade_ind={'mari': (775, 905)}),
 'feed': dict(W=1080, H=1350, ouro=True,
   pess={'mari': (178, 350, 140), 'mex': (905, 350, 140), 'possani': (342, 322, 152), 'thiago': (738, 322, 152), 'maycon': (540, 295, 198)},
   fade=(700, 880), fade_ind={'mari': (590, 700)}),
 'site': dict(W=2048, H=1200, ouro=True,
   pess={'mari': (770, 235, 150), 'mex': (1735, 235, 150), 'possani': (975, 208, 165), 'thiago': (1525, 208, 165), 'maycon': (1252, 180, 215)},
   fade=(690, 880), fade_ind={'mari': (640, 760)}),
}[FMT]
W, H = L['W'], L['H']

# fundo
bgp = f'/tmp/_bg_{W}x{H}.png'
subprocess.run(['python3', ID + 'ferramentas/bally_fundo_laminas.py', str(W), str(H), bgp, '3'], check=True)
bg = ImageOps.mirror(Image.open(bgp).convert('RGB')).convert('RGBA')

# pessoas: de trás pra frente
gente = Image.new('RGBA', (W, H))
for nome in ['mari', 'mex', 'possani', 'thiago', 'maycon']:
    f, top, chin, cx = FOTO[nome]; x, y, hh = L['pess'][nome]
    im = Image.open(f).convert('RGBA'); s = hh / (chin - top)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    ox, oy = round(x - cx * s), round(y - top * s)
    # sombra suave atrás de cada um, separando das pessoas de trás
    a = im.split()[3].filter(ImageFilter.GaussianBlur(hh * .12))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(a.point(lambda v: int(v * .7)))
    gente.alpha_composite(sh, (ox + round(hh * .05), oy + round(hh * .03)))
    if nome in L.get('fade_ind', {}):   # foto com recorte ruim embaixo: some antes
        f0, f1 = L['fade_ind'][nome]; yy = np.arange(im.height) + oy
        k = 1 - np.clip((yy - f0) / (f1 - f0), 0, 1)
        im.putalpha(Image.fromarray((np.array(im.split()[3], np.float32) * k[:, None]).astype(np.uint8)))
    gente.alpha_composite(im, (ox, oy))
# degradê: corpos somem no preto embaixo
y0, y1 = L['fade']; g = np.clip((np.arange(H) - y0) / (y1 - y0), 0, 1) ** 1.3
al = np.array(gente.split()[3], np.float32) * (1 - g)[:, None]
gente.putalpha(Image.fromarray(al.astype(np.uint8)))
# escurece a base atrás dos textos
d = np.clip((np.arange(H) - y0 * .95) / (H - y0 * .95), 0, 1)[:, None] * np.ones((1, W))
sombra = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sombra.putalpha(Image.fromarray((d ** .8 * 150).astype(np.uint8)))

# textos e moldura
OURO = '#d4b26a'; COR = OURO if L['ouro'] else '#e8e8ea'
logo_b = Image.open(LOGO_BALLY).convert('RGBA')
if L['ouro']:
    ar = np.array(logo_b); grad = np.linspace(0, 1, ar.shape[0])[:, None]
    for i, (c0, c1) in enumerate(zip((246, 222, 160), (184, 140, 64))):
        ar[:, :, i] = (c0 + (c1 - c0) * grad).astype(np.uint8)
    logo_b = Image.fromarray(ar)
logo_b.save('/tmp/_bally_logo.png')
FONT = "font-family:Montserrat"
CSS = f"""*{{margin:0}} body{{width:{W}px;height:{H}px;position:relative;background:transparent;{FONT};color:#fff}}
.a{{position:absolute}} .c{{left:0;right:0;text-align:center}}
.frame{{border:2px solid {COR};border-radius:26px;box-shadow:0 0 14px {COR}55}}
.data{{font-weight:800;letter-spacing:.01em;text-shadow:0 3px 10px #000}} .data span{{font-weight:400}} .data i{{font-style:normal;color:{COR};font-weight:500}}
.nomes{{font-weight:800;letter-spacing:.01em;text-shadow:0 2px 8px #000}} .nomes b{{color:{COR};font-weight:900;margin:0 .32em}}
.end{{font-weight:500;letter-spacing:.17em;text-shadow:0 2px 6px #000}}
.mb{{filter:drop-shadow(0 6px 18px #000c)}}"""
if FMT == 'story':
    html = (f"<div class='a frame' style='left:96px;right:96px;top:128px;bottom:132px'></div>"
            f"<img class=a src='data:image/png;base64,{b64('/tmp/_bally_logo.png')}' style='left:{540-140}px;top:190px;width:280px'>"
            f"<div class='a c data' style='top:362px;font-size:50px'>10.DEZ <i>/</i> <span>QUI.22H</span></div>"
            f"<img class='a mb' src='data:image/png;base64,{b64(LOGO_MB)}' style='left:{540-280}px;top:1055px;width:560px'>"
            f"<div class='a c nomes' style='top:1478px;font-size:37px'>MARI FERRO <b>•</b> POSSANI</div>"
            f"<div class='a c nomes' style='top:1536px;font-size:37px'>MEXIKANNO <b>•</b> THIAGO GUIMARÃES</div>"
            f"<div class='a c end' style='top:1676px;font-size:19px'>BALLY CLUB – AV. DR. ALBERTO ANDALÓ, 3837</div>")
elif FMT == 'lista':
    html = (f"<div class='a frame' style='left:96px;right:96px;top:96px;bottom:96px'></div>"
            f"<img class=a src='data:image/png;base64,{b64('/tmp/_bally_logo.png')}' style='left:{540-120}px;top:146px;width:240px'>"
            f"<div class='a c data' style='top:300px;font-size:44px'>10.DEZ <i>/</i> <span>QUI.22H</span></div>"
            f"<img class='a mb' src='data:image/png;base64,{b64(LOGO_MB)}' style='left:{540-230}px;top:870px;width:460px'>"
            f"<div class='a c nomes' style='top:1206px;font-size:32px'>MARI FERRO <b>•</b> POSSANI</div>"
            f"<div class='a c nomes' style='top:1254px;font-size:32px'>MEXIKANNO <b>•</b> THIAGO GUIMARÃES</div>"
            f"<div class='a' style='left:330px;width:420px;top:1330px;height:2px;background:linear-gradient(90deg,#d4b26a00,{COR},#d4b26a00)'></div>"
            f"<div class='a c end' style='top:1352px;font-size:22px;color:{COR};font-weight:700;letter-spacing:.3em'>LISTA VIP</div>"
            f"<div class='a' style='left:150px;width:390px;top:1400px;text-align:center'><div class=end style='font-size:20px'>HOMEM</div><div class=data style='font-size:66px;line-height:1.1'>R$ 20</div></div>"
            f"<div class='a' style='left:540px;width:390px;top:1400px;text-align:center'><div class=end style='font-size:20px'>MULHER</div><div class=data style='font-size:66px;line-height:1.1;color:{COR}'>FREE</div></div>"
            f"<div class='a' style='left:539px;top:1408px;width:2px;height:96px;background:linear-gradient(180deg,#d4b26a00,{COR},#d4b26a00)'></div>"
            f"<div class='a c nomes' style='top:1522px;font-size:24px;font-weight:600'>com nome na lista até 00h</div>"
            f"<div class='a c end' style='top:1572px;font-size:16px'>BALLY CLUB – AV. DR. ALBERTO ANDALÓ, 3837</div>"
            f"<div class='a c end' style='top:1628px;font-size:18px;color:{COR}'>LINK DA LISTA ABAIXO ↓</div>")
elif FMT == 'hoje':
    html = (f"<div class='a frame' style='left:96px;right:96px;top:96px;bottom:96px'></div>"
            f"<img class=a src='data:image/png;base64,{b64('/tmp/_bally_logo.png')}' style='left:{540-120}px;top:128px;width:220px'>"
            f"<div class='a c data' style='top:278px;font-size:104px;line-height:1;letter-spacing:.02em'>É HOJE</div>"
            f"<div class='a c data' style='top:392px;font-size:34px'>10.DEZ <i>/</i> <span>QUI.22H</span></div>"
            f"<img class='a mb' src='data:image/png;base64,{b64(LOGO_MB)}' style='left:{540-230}px;top:900px;width:460px'>"
            f"<div class='a c nomes' style='top:1236px;font-size:32px'>MARI FERRO <b>•</b> POSSANI</div>"
            f"<div class='a c nomes' style='top:1284px;font-size:32px'>MEXIKANNO <b>•</b> THIAGO GUIMARÃES</div>"
            f"<div class='a' style='left:330px;width:420px;top:1360px;height:2px;background:linear-gradient(90deg,#d4b26a00,{COR},#d4b26a00)'></div>"
            f"<div class='a c end' style='top:1382px;font-size:22px;color:{COR};font-weight:700;letter-spacing:.22em'>LISTA VIP ROLANDO NO GRUPO</div>"
            f"<div class='a' style='left:150px;width:390px;top:1430px;text-align:center'><div class=end style='font-size:20px'>HOMEM</div><div class=data style='font-size:66px;line-height:1.1'>R$ 20</div></div>"
            f"<div class='a' style='left:540px;width:390px;top:1430px;text-align:center'><div class=end style='font-size:20px'>MULHER</div><div class=data style='font-size:66px;line-height:1.1;color:{COR}'>FREE</div></div>"
            f"<div class='a' style='left:539px;top:1438px;width:2px;height:96px;background:linear-gradient(180deg,#d4b26a00,{COR},#d4b26a00)'></div>"
            f"<div class='a c nomes' style='top:1552px;font-size:24px;font-weight:600'>com nome na lista até 00h</div>"
            f"<div class='a c end' style='top:1602px;font-size:16px'>BALLY CLUB – AV. DR. ALBERTO ANDALÓ, 3837</div>"
            f"<div class='a c end' style='top:1658px;font-size:18px;color:{COR}'>LINK DO GRUPO ABAIXO ↓</div>")
elif FMT == 'feed':
    html = (f"<div class='a frame' style='left:64px;right:64px;top:64px;bottom:64px'></div>"
            f"<img class=a src='data:image/png;base64,{b64('/tmp/_bally_logo.png')}' style='left:{540-115}px;top:104px;width:230px'>"
            f"<div class='a c data' style='top:240px;font-size:40px'>10.DEZ <i>/</i> <span>QUI.22H</span></div>"
            f"<img class='a mb' src='data:image/png;base64,{b64(LOGO_MB)}' style='left:{540-220}px;top:742px;width:440px'>"
            f"<div class='a c nomes' style='top:1078px;font-size:30px'>MARI FERRO <b>•</b> POSSANI <b>•</b> MEXIKANNO</div>"
            f"<div class='a c nomes' style='top:1124px;font-size:30px'>THIAGO GUIMARÃES</div>"
            f"<div class='a c end' style='top:1204px;font-size:16px'>BALLY CLUB – AV. DR. ALBERTO ANDALÓ, 3837</div>")
else:
    html = (f"<div class='a frame' style='left:64px;right:64px;top:56px;bottom:56px;border-radius:36px'></div>"
            f"<img class=a src='data:image/png;base64,{b64('/tmp/_bally_logo.png')}' style='left:150px;top:230px;width:330px'>"
            f"<div class='a data' style='left:150px;top:440px;font-size:76px;line-height:1.12'>10.DEZ <i>/</i><br><span>QUI.22H</span></div>"
            f"<div class='a' style='left:150px;top:648px;width:300px;height:3px;background:linear-gradient(90deg,#d4b26a00,{COR},#d4b26a00);box-shadow:0 0 10px {COR}'></div>"
            f"<img class='a mb' src='data:image/png;base64,{b64(LOGO_MB)}' style='left:{1252-250}px;top:575px;width:500px'>"
            f"<div class='a nomes' style='left:520px;width:1464px;text-align:center;top:968px;font-size:40px'>MARI FERRO <b>•</b> POSSANI <b>•</b> MEXIKANNO <b>•</b> THIAGO GUIMARÃES</div>"
            f"<div class='a end' style='left:520px;width:1464px;text-align:center;top:1052px;font-size:24px'>BALLY CLUB – AV. DR. ALBERTO ANDALÓ, 3837</div>")
# moldura fica ATRÁS das pessoas (como na arte original da Bally): fundo > moldura > pessoas > textos
i = html.index('</div>') + 6; html_moldura, html_txt = html[:i], html[i:]
def render(h, path):
    with sync_playwright() as p:
        br = p.chromium.launch(); pg = br.new_page(viewport={'width': W, 'height': H})
        pg.set_content(f"<style>{CSS}</style>{h}"); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
        pg.screenshot(path=path, omit_background=True); br.close()
render(html_moldura, '/tmp/_moldura.png'); render(html_txt, '/tmp/_txt.png')
bg.alpha_composite(Image.open('/tmp/_moldura.png'))
bg.alpha_composite(gente)
bg.alpha_composite(sombra)
bg.alpha_composite(Image.open('/tmp/_txt.png'))
bg.convert('RGB').save(OUT)
print(OUT)
