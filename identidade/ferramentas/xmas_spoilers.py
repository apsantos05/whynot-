"""XMAS PARTY, stories de spoiler (1080x1920) com a cortina de veludo.
  1 fechada e 2 entreaberta: só a logo e a data (suspense)   3 contagem: "faltam N dias."  + feed de chamada. Topo: why not? | The House
Uso: python3 xmas_spoilers.py <pasta fontes> [dias...]"""
import os, sys, base64
from PIL import Image, ImageChops, ImageFilter
from playwright.sync_api import sync_playwright
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FD = sys.argv[1]; DIAS = [int(d) for d in sys.argv[2:]] or [23]
P = R + '/xmas-party/spoilers/'; F = P + 'fundos/'
b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
PF = FD + '/fontsource-playfair-display-5.3.0/package/files/'; CZ = FD + '/fontsource-cinzel-5.3.0/package/files/'
CSS = f"""@font-face{{font-family:P;font-style:italic;src:url(data:font/woff2;base64,{b64(PF+'playfair-display-latin-400-italic.woff2')})}}
@font-face{{font-family:C;src:url(data:font/woff2;base64,{b64(CZ+'cinzel-latin-400-normal.woff2')})}}
*{{margin:0}} body{{width:1080px;background:transparent;position:relative}}
.c{{position:absolute;left:0;right:0;text-align:center}}
.ouro{{font-family:P;font-style:italic;line-height:1.02;background:linear-gradient(180deg,#fff1c8 0%,#e8c46e 45%,#b8862b 72%,#f3d98f 100%);
 -webkit-background-clip:text;color:transparent;filter:drop-shadow(0 3px 10px rgba(0,0,0,.85))}}
.cap{{font-family:C;color:#f3e2b6;letter-spacing:.34em;padding-left:.34em;text-shadow:0 2px 3px rgba(0,0,0,.95),0 0 2px rgba(0,0,0,.8)}}
.wn{{font-family:P;font-style:italic;color:#e9cf8e;text-shadow:0 2px 6px rgba(0,0,0,.9)}}"""
PAR = R + '/assets/parceiros/xmas_par_logos.png'   # why not? | The House
topo = lambda top=230, w=560: f"<img src='data:image/png;base64,{b64(PAR)}' style='position:absolute;left:{(1080 - w) // 2}px;top:{top}px;width:{w}px;filter:drop-shadow(0 3px 10px rgba(0,0,0,.8))'>"
TOPO = topo()
def peca(nome, fundo, html, escurece, H=1920, y0=0):
    with sync_playwright() as p:
        br = p.chromium.launch(); pg = br.new_page(viewport={'width': 1080, 'height': H})
        pg.set_content(f"<style>{CSS}</style>{html}"); pg.evaluate('document.fonts.ready.then(()=>0)'); pg.wait_for_timeout(300)
        pg.screenshot(path=P + '_t.png', omit_background=True); br.close()
    src = Image.open(F + fundo).convert('RGB')
    if abs(src.width / src.height - 1080 / H) < .01: bg = src.resize((1080, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 40, 2))
    else: bg = src.resize((1080, 1920), Image.LANCZOS).crop((0, y0, 1080, y0 + H))
    # escurece o pé da imagem (onde fica o texto) com degradê suave
    g = Image.linear_gradient('L').resize((1080, H)).point(lambda v: int(min(255, max(0, (v - escurece[0]) * escurece[1]))))
    bg = Image.composite(Image.new('RGB', bg.size, (8, 2, 3)), bg, g).convert('RGBA')
    bg.alpha_composite(Image.open(P + '_t.png')); bg.convert('RGB').save(P + nome, quality=95); os.remove(P + '_t.png'); print(nome)

peca('story_spoiler_1_cortina-fechada.png', 'cortina_fechada.png', TOPO +
     "<div class='c ouro' style='top:1625px;font-size:150px'>18.12</div>"
     "<div class='c cap' style='top:1810px;font-size:32px'>sexta-feira</div>", (175, 2.2))
peca('story_spoiler_2_cortina-entreaberta.png', 'cortina_entreaberta.png', TOPO +
     "<div class='c ouro' style='top:1400px;font-size:170px'>18.12</div>"
     "<div class='c cap' style='top:1615px;font-size:36px'>sexta-feira</div>", (150, 1.6))
# feed 4:5 de chamada com a cortina fechada
peca('feed_chamada_cortina-fechada.png', 'cortina_fechada.png', topo(80, 520) +
     "<div class='c ouro' style='top:1130px;font-size:118px'>18.12</div>"
     "<div class='c cap' style='top:1268px;font-size:28px'>sexta-feira</div>", (190, 2.4), H=1350, y0=500)
# feed 4:5 surpresa: só a cortina com a luz estourando pela fresta. Logos nos cantos de cima (longe da fresta), data sozinha no chão
PAR_IMG = Image.open(PAR)
def canto(lado, top, h):
    """recorta do par a logo da esquerda (why not?) ou da direita (The House) e posiciona no canto"""
    a = PAR_IMG.split()[3]; cols = [x for x in range(PAR_IMG.width) if a.crop((x, 0, x + 1, PAR_IMG.height)).getbbox()]
    gaps = [i for i in range(1, len(cols)) if cols[i] - cols[i - 1] > 40]; cut = cols[gaps[0]] - 10
    parte = PAR_IMG.crop((0, 0, cut, PAR_IMG.height) if lado == 'e' else (cut, 0, PAR_IMG.width, PAR_IMG.height)); parte = parte.crop(parte.getbbox())
    tmp = P + f'_canto_{lado}.png'; parte.save(tmp); w = round(parte.width * h / parte.height)
    pos = f"left:72px" if lado == 'e' else f"right:72px"
    return f"<img src='data:image/png;base64,{b64(tmp)}' style='position:absolute;{pos};top:{top}px;height:{h}px;filter:drop-shadow(0 3px 10px rgba(0,0,0,.85))'>"
def centro(lado, top, h):
    t = canto(lado, top, h); return t.replace("left:72px", "left:50%;transform:translateX(-50%)").replace("right:72px", "left:50%;transform:translateX(-50%)")
TOPO_APRESENTAM = ("<div style='position:absolute;left:180px;right:180px;top:0px;height:300px;background:radial-gradient(ellipse at 50% 42%,rgba(6,1,2,.92),rgba(6,1,2,.55) 45%,rgba(6,1,2,0) 75%)'></div>" +
     topo(92, 520))
peca('feed_surpresa_luz-na-cortina.png', 'cortina_luz_feed.png', TOPO_APRESENTAM +
     "<div style='position:absolute;left:220px;right:220px;top:1120px;height:220px;background:radial-gradient(ellipse at 50% 45%,rgba(6,1,2,.7),rgba(6,1,2,0) 70%)'></div>"
     "<div class='c ouro' style='top:1135px;font-size:108px'>18.12</div>"
     "<div class='c cap' style='top:1262px;font-size:24px'>sexta-feira</div>", (215, 2.0), H=1350)
for f in ('_canto_e.png', '_canto_d.png'):
    if os.path.exists(P + f): os.remove(P + f)

# ==== PADRÃO das peças com a cortina aberta (neon) ====
# fundo sem a data gravada; a data entra sempre igual: "18.12" em Playfair itálico dourado + SEXTA-FEIRA em Cinzel espaçado.
# Logo abaixo, um slot de mensagem com a mesma escala em todas as peças (MSG_STORY / MSG_FEED). Nada maior que isso.
AB = 'cortina_aberta_limpa.png'
def DATA(top, fs=96):
    return (f"<div class='c ouro' style='top:{top}px;font-size:{fs}px'>18.12</div>"
            f"<div class='c cap' style='top:{top + round(fs * 1.12)}px;font-size:{round(fs * .29)}px'>sexta-feira</div>")
def fio(y, w):
    return f"<div style='position:absolute;left:{540 - w // 2}px;width:{w}px;top:{y}px;height:1.5px;background:linear-gradient(90deg,rgba(232,196,110,0),#e8c46e,rgba(232,196,110,0))'></div>"
def SELO(top, txt, fs, w):   # rótulo entre fios (save the date, line-up, faltam...)
    w = max(w, round(len(txt) * fs * 1.05) + 60)
    return fio(top, w) + f"<div class='c cap' style='top:{top + round(fs * .55)}px;font-size:{fs}px;letter-spacing:.5em;padding-left:.5em;color:#f0d9a0'>{txt}</div>" + fio(top + round(fs * 2.25), w)
def MSG(top, txt, fs):       # mensagem principal em dourado, escala única
    return f"<div class='c ouro' style='top:{top}px;font-size:{fs}px'>{txt}</div>"
# story: data em 1170, selo em 1340, mensagem em 1450 (fs 104)  |  feed (y0=250): data em 905, selo em 1060, mensagem em 1150 (fs 80)
def story(nome, selo=None, msg=None, extra=''):
    peca(nome, AB, TOPO + DATA(1170) + (SELO(1340, selo, 34, 300) if selo else '') + (MSG(1440, msg, 104) if msg else '') + extra, (170, 1.9))
def feed(nome, selo=None, msg=None, extra=''):
    peca(nome, AB, topo(70, 480) + DATA(905, 84) + (SELO(1050, selo, 28, 240) if selo else '') + (MSG(1140, msg, 80) if msg else '') + extra, (150, 2.0), H=1350, y0=250)
# ==== cada postagem com uma cena própria (gerada no ElevenLabs) + o neon da festa por cima (modo tela) ====
NEON = None
def neon_png():
    global NEON
    if NEON is None:
        c = Image.open(F + AB).convert('RGB').crop((150, 560, 930, 1160))
        NEON = c.point(lambda v: max(0, v - 62) * 1.35)   # parede vira preto, sobra só o tubo e o brilho
    return NEON
def fundo_cena(cena, w_neon=560, y_neon=880, H=1920, y0=0):
    """cena 9:16 + neon "Xmas Party" fundido em modo tela; salva um fundo pronto e devolve o nome"""
    bg = Image.open(F + cena).convert('RGB').resize((1080, 1920), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 40, 2))
    # escurece o terço de baixo antes do neon, para o neon e o texto lerem
    g = Image.linear_gradient('L').resize((1080, 1920)).point(lambda v: int(min(235, max(0, (v - 105) * 1.9))))
    bg = Image.composite(Image.new('RGB', bg.size, (8, 2, 3)), bg, g)
    n = neon_png(); n = n.resize((w_neon, round(n.height * w_neon / n.width)), Image.LANCZOS)
    x = (1080 - w_neon) // 2; reg = bg.crop((x, y_neon, x + n.width, y_neon + n.height))
    bg.paste(ImageChops.screen(reg, n), (x, y_neon))
    nome = '_pronto_' + cena; bg.crop((0, y0, 1080, y0 + H)).resize((1080, 1920) if H == 1920 else (1080, H)).save(F + nome); return nome
# sombra radial atrás das logos, para lerem em cima de qualquer cena (globo, luzes)
FUNDO_LOGO = "<div style='position:absolute;left:170px;right:170px;top:150px;height:270px;background:radial-gradient(ellipse at 50% 50%,rgba(6,1,2,.85),rgba(6,1,2,.5) 45%,rgba(6,1,2,0) 72%)'></div>"
def story_cena(nome, cena, selo=None, msg=None, extra=''):
    fb = fundo_cena(cena)
    peca(nome, fb, FUNDO_LOGO + TOPO + DATA(1300, 84) + (SELO(1440, selo, 32, 300) if selo else '') + (MSG(1540, msg, 96) if msg else '') + extra, (240, 1.0))
    os.remove(F + fb)
for d, cena in zip(DIAS, ['cena_faltam10.png', 'cena_faltam7.png', 'cena_faltam3.png', 'cena_falta1.png']):
    story_cena(f'story_contagem_faltam-{d}.png', cena, 'falta' if d == 1 else 'faltam', f"{d} {'dia' if d == 1 else 'dias'}.")
story_cena('story_e-hoje.png', 'cena_ehoje.png', 'é hoje', 'a cortina abre.')
story('story_save-the-date.png', 'save the date')
feed('feed_save-the-date.png', 'save the date')
# ingressos: o texto principal já vem gravado no bilhete dourado (cena gerada); por cima só logos + selo + mensagem curta, sem neon
# valores do lote (definidos em 03.12): pista e backstage lado a lado, legenda em Cinzel, valor em Playfair dourado
LOTE = '1º lote · unissex'
def PRECOS(top, cap=24, val=84, gap=200):
    col = lambda x, c, v: (f"<div class='cap' style='position:absolute;left:{x - 200}px;width:400px;text-align:center;top:{top}px;font-size:{cap}px'>{c}</div>"
                           f"<div class='ouro' style='position:absolute;left:{x - 200}px;width:400px;text-align:center;top:{top + round(cap * 1.5)}px;font-size:{val}px'>{v}</div>")
    return col(540 - gap, 'pista', 'R$ 20') + col(540 + gap, 'backstage', 'R$ 40') + \
        f"<div style='position:absolute;left:539px;top:{top + 6}px;width:1.5px;height:{round(cap * 1.5 + val)}px;background:linear-gradient(180deg,rgba(232,196,110,0),#e8c46e,rgba(232,196,110,0))'></div>"
peca('story_ingressos.png', 'grav_ingressos.png', topo(1110, 480) + SELO(1250, 'ingressos', 30, 300) + PRECOS(1362) + f"<div class='c cap' style='top:1508px;font-size:22px;color:#e9cf96'>{LOTE}</div>" + MSG(1566, 'no link.', 72), (200, 1.1))
peca('story_ultimos-ingressos.png', 'grav_ultimo.png', topo(1130, 500) + DATA(1290, 76) + MSG(1435, 'corre.', 96), (200, 1.1))
LINE = ['Oliver', 'Polão', 'Coiote', 'Carol', 'Baile do X', 'Maka b2b Possani']
lista = lambda top, fs, passo: ''.join(f"<div class='c ouro' style='top:{top + i * passo}px;font-size:{fs}px'>{n}</div>" for i, n in enumerate(LINE))
def lista2(top, fs, passo):
    return ''.join(f"<div class='ouro' style='position:absolute;left:{0 if i % 2 == 0 else 540}px;width:540px;text-align:center;top:{top + (i // 2) * passo}px;font-size:{fs}px'>{n}</div>" for i, n in enumerate(LINE))
# line: cena da cabine; nomes em duas colunas embaixo
fb = fundo_cena('cena_line.png', 460, 700)
peca('story_line-completa.png', fb, FUNDO_LOGO + TOPO + DATA(1110, 76) + SELO(1240, 'line-up', 30, 280) + lista2(1340, 54, 74), (230, 1.0)); os.remove(F + fb)
fb = fundo_cena('cena_line.png', 440, 640)
peca('feed_line-completa.png', fb, topo(60, 460) + DATA(880, 64) + SELO(985, 'line-up', 24, 220) + lista2(1070, 44, 60), (150, 2.0), H=1350, y0=250); os.remove(F + fb)
# ==== FEED 4:5 de cada postagem (mesma cena do story, mesmo padrão do feed do line-up) ====
FUNDO_LOGO_F = "<div style='position:absolute;left:220px;right:220px;top:0px;height:230px;background:radial-gradient(ellipse at 50% 45%,rgba(6,1,2,.8),rgba(6,1,2,.45) 45%,rgba(6,1,2,0) 72%)'></div>"
def feed_cena(nome, cena, selo, msg, y0=250, y_neon=640):
    fb = fundo_cena(cena, 440, y_neon)
    peca(nome, fb, FUNDO_LOGO_F + topo(60, 460) + DATA(880, 64) + SELO(985, selo, 24, 220) + MSG(1070, msg, 72), (150, 2.0), H=1350, y0=y0); os.remove(F + fb)
# enquadramento por cena (y0 = corte da cena 9:16, y_neon = altura do neon na cena inteira)
QUADRO = {'cena_faltam7.png': (420, 900)}   # champanhe: desce o corte para o neon ficar abaixo da torre
for d, cena in zip(DIAS, ['cena_faltam10.png', 'cena_faltam7.png', 'cena_faltam3.png', 'cena_falta1.png']):
    y0, yn = QUADRO.get(cena, (250, 640))
    feed_cena(f'feed_contagem_faltam-{d}.png', cena, 'falta' if d == 1 else 'faltam', f"{d} {'dia' if d == 1 else 'dias'}.", y0, yn)
feed_cena('feed_e-hoje.png', 'cena_ehoje.png', 'é hoje', 'a cortina abre.')
# bilhetes: sem neon, logos embaixo do objeto como no story
peca('feed_ingressos.png', 'grav_ingressos.png', topo(770, 400) + SELO(880, 'ingressos', 24, 240) + PRECOS(975, 20, 68, 180) + f"<div class='c cap' style='top:1093px;font-size:19px;color:#e9cf96'>{LOTE}</div>" + MSG(1140, 'no link.', 60), (150, 1.6), H=1350, y0=170)
peca('feed_ultimos-ingressos.png', 'grav_ultimo.png', topo(870, 440) + DATA(975, 64) + MSG(1105, 'corre.', 80), (150, 1.6), H=1350, y0=190)
