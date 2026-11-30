"""XMAS PARTY, Reels animados (1080x1920, 30fps, ~10s) feitos das cenas de cada postagem.
Camadas: cena com zoom lento -> neon "Xmas Party" acendendo (pisca e firma) -> partículas douradas -> textos entrando em sequência.
O último quadro é a capa. Uso: python3 xmas_reels.py <pasta fontes> <pasta trilhas> <pasta saída>"""
import os, sys, base64, subprocess
import numpy as np, cv2
from PIL import Image, ImageFilter
from playwright.sync_api import sync_playwright

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FD, TR, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
F = R + '/xmas-party/spoilers/fundos/'
W, H, FPS = 1080, 1920, 30
b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
PF = FD + '/fontsource-playfair-display-5.3.0/package/files/'; CZ = FD + '/fontsource-cinzel-5.3.0/package/files/'
CSS = f"""@font-face{{font-family:P;font-style:italic;src:url(data:font/woff2;base64,{b64(PF+'playfair-display-latin-400-italic.woff2')})}}
@font-face{{font-family:C;src:url(data:font/woff2;base64,{b64(CZ+'cinzel-latin-400-normal.woff2')})}}
*{{margin:0}} body{{width:1080px;height:1920px;background:transparent;position:relative}}
.c{{position:absolute;left:0;right:0;text-align:center}}
.ouro{{font-family:P;font-style:italic;line-height:1.02;background:linear-gradient(180deg,#fff1c8 0%,#e8c46e 45%,#b8862b 72%,#f3d98f 100%);
 -webkit-background-clip:text;color:transparent;filter:drop-shadow(0 3px 10px rgba(0,0,0,.85))}}
.cap{{font-family:C;color:#f3e2b6;letter-spacing:.34em;padding-left:.34em;text-shadow:0 2px 3px rgba(0,0,0,.95),0 0 2px rgba(0,0,0,.8)}}"""
PAR = R + '/assets/parceiros/xmas_par_logos.png'
TOPO = (f"<div style='position:absolute;left:170px;right:170px;top:150px;height:270px;background:radial-gradient(ellipse at 50% 50%,rgba(6,1,2,.85),rgba(6,1,2,.5) 45%,rgba(6,1,2,0) 72%)'></div>"
        f"<img src='data:image/png;base64,{b64(PAR)}' style='position:absolute;left:260px;top:230px;width:560px;filter:drop-shadow(0 3px 10px rgba(0,0,0,.8))'>")
def DATA(top, fs=96):
    return (f"<div class='c ouro' style='top:{top}px;font-size:{fs}px'>18.12</div>"
            f"<div class='c cap' style='top:{top + round(fs * 1.12)}px;font-size:{round(fs * .29)}px'>sexta-feira</div>")
def fio(y, w):
    return f"<div style='position:absolute;left:{540 - w // 2}px;width:{w}px;top:{y}px;height:1.5px;background:linear-gradient(90deg,rgba(232,196,110,0),#e8c46e,rgba(232,196,110,0))'></div>"
def SELO(top, txt, fs, w):
    w = max(w, round(len(txt) * fs * 1.05) + 60)
    return fio(top, w) + f"<div class='c cap' style='top:{top + round(fs * .55)}px;font-size:{fs}px;letter-spacing:.5em;padding-left:.5em;color:#f0d9a0'>{txt}</div>" + fio(top + round(fs * 2.25), w)
MSG = lambda top, txt, fs: f"<div class='c ouro' style='top:{top}px;font-size:{fs}px'>{txt}</div>"
CAP = lambda top, txt, fs: f"<div class='c cap' style='top:{top}px;font-size:{fs}px'>{txt}</div>"
LINE = ['Oliver', 'Polão', 'Coiote', 'Carol', 'Baile do X', 'Maka b2b Possani']
NOME = lambda i, top, fs, passo: f"<div class='ouro' style='position:absolute;left:{0 if i % 2 == 0 else 540}px;width:540px;text-align:center;top:{top + (i // 2) * passo}px;font-size:{fs}px'>{LINE[i]}</div>"

def camadas(htmls):
    """cada html vira uma camada RGBA 1080x1920 (numpy float, alfa pré-multiplicado)"""
    out = []
    with sync_playwright() as p:
        br = p.chromium.launch(); pg = br.new_page(viewport={'width': W, 'height': H})
        for h in htmls:
            pg.set_content(f"<style>{CSS}</style>{h}"); pg.evaluate('document.fonts.ready.then(()=>0)'); pg.wait_for_timeout(250)
            a = np.asarray(Image.open(__import__('io').BytesIO(pg.screenshot(omit_background=True))).convert('RGBA')).astype(np.float32) / 255
            out.append(a)
        br.close()
    return out

def cena_base(cena):
    bg = Image.open(F + cena).convert('RGB').resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 40, 2))
    g = Image.linear_gradient('L').resize((W, H)).point(lambda v: int(min(235, max(0, (v - 105) * 1.9))))
    bg = Image.composite(Image.new('RGB', bg.size, (8, 2, 3)), bg, g)
    return np.asarray(bg).astype(np.float32) / 255

def neon_layer(w_neon, y_neon):
    c = Image.open(F + 'cortina_aberta_limpa.png').convert('RGB').crop((150, 560, 930, 1160)).point(lambda v: max(0, v - 62) * 1.35)
    c = c.resize((w_neon, round(c.height * w_neon / c.width)), Image.LANCZOS)
    full = np.zeros((H, W, 3), np.float32); x = (W - w_neon) // 2
    full[y_neon:y_neon + c.height, x:x + w_neon] = np.asarray(c).astype(np.float32) / 255
    return full

ease = lambda x: 1 - (1 - min(1, max(0, x))) ** 3
def entra(t, t0, dur=.6):  # alfa e deslocamento de uma camada que entra subindo
    k = ease((t - t0) / dur); return k, round((1 - k) * 34)

def particulas(n, seed):
    r = np.random.default_rng(seed)
    return dict(x=r.uniform(0, W, n), y=r.uniform(0, H, n), v=r.uniform(14, 46, n), s=r.uniform(1.2, 3.6, n), f=r.uniform(.4, 1.6, n), ph=r.uniform(0, 6.3, n))

def reel(nome, cena, w_neon, y_neon, textos, trilha, sino_em=None, dur=10.0, seed=1, drop=None):
    """drop: instante da batida forte da música -> flash, soco de zoom, neon estoura e partículas aceleram"""
    """textos: lista de (html, instante de entrada)"""
    base = cena_base(cena); neon = neon_layer(w_neon, y_neon)
    lays = camadas([h for h, _ in textos]); P = particulas(140, seed)
    rng = np.random.default_rng(seed + 7); pisca = rng.uniform(0, 1, 40)
    N = int(dur * FPS); tmp = OUT + '/_' + nome + '.mp4'
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    ultimo = None
    for i in range(N):
        t = i / FPS
        z = 1.10 - .10 * ease(t / dur * 1.15)          # zoom-out lento, assenta antes do fim
        bate = np.exp(-(t - drop) / .15) if drop is not None and t >= drop else 0.0
        z += .045 * bate
        M = cv2.getRotationMatrix2D((W / 2, H * .45), 0, z)
        bg = cv2.warpAffine(base, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        nz = cv2.warpAffine(neon, M, (W, H), flags=cv2.INTER_LINEAR)
        # neon: apagado, pisca entre 0.7s e 1.5s, firma e respira
        if t < .7: k = 0
        elif t < 1.5: k = 1.0 if pisca[int((t - .7) * 30) % 40] > .45 else .12
        else: k = .93 + .07 * np.sin(t * 5.1)
        k += .6 * bate
        fr = 1 - (1 - bg) * (1 - nz * k)
        # partículas douradas subindo e cintilando
        pl = np.zeros((H // 2, W // 2), np.float32)
        tp = t + (2.2 * min(1.0, max(0.0, t - drop)) if drop is not None and t >= drop else 0)
        ys = (P['y'] - P['v'] * tp * (1 + 2 * bate)) % H; br = .5 + .5 * np.sin(P['ph'] + t * 3 * P['f'])
        for x, y, s, b in zip(P['x'], ys, P['s'], br):
            cv2.circle(pl, (int(x / 2), int(y / 2)), max(1, int(s / 2 + .5)), float(b), -1, cv2.LINE_AA)
        pl = cv2.GaussianBlur(pl, (0, 0), 1.6) * 1.6 + cv2.GaussianBlur(pl, (0, 0), 6) * 2.2
        pl = cv2.resize(pl, (W, H))[..., None] * np.array([1, .78, .38], np.float32) * .55 * ease(t / 1.2)
        fr = 1 - (1 - fr) * (1 - np.clip(pl, 0, 1))
        for (h, t0), L in zip(textos, lays):
            a, dy = entra(t, t0)
            if a <= 0: continue
            Ls = np.roll(L, dy, axis=0) if dy else L
            al = Ls[..., 3:4] * a; fr = fr * (1 - al) + Ls[..., :3] * al
        if bate: fr = fr + (1 - fr) * .22 * bate * np.array([1, .78, .5], np.float32)   # flash quente
        q = (np.clip(fr, 0, 1) * 255).astype(np.uint8); ff.stdin.write(q.tobytes()); ultimo = q
    ff.stdin.close(); ff.wait()
    Image.fromarray(ultimo).save(OUT + f'/{nome}_CAPA.png')
    # áudio: trilha com fade-out; sino quando o neon acende
    ins = ['-i', tmp, '-i', TR + '/' + trilha]; filt = f"[1:a]volume=0.9,afade=t=out:st={dur - .25:.2f}:d=0.25[m]"; mix = '[m]'
    if sino_em is not None:
        ins += ['-i', TR + '/sino_b.mp3']; filt += f";[2:a]volume=0.55,adelay={int(sino_em * 1000)}|{int(sino_em * 1000)}[s];[m][s]amix=inputs=2:duration=first:normalize=0[a]"; mix = '[a]'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', *ins, '-filter_complex', filt, '-map', '0:v', '-map', mix, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                    '-t', str(dur), '-movflags', '+faststart', OUT + f'/{nome}.mp4'], check=True)
    os.remove(tmp); print(nome)

os.makedirs(OUT, exist_ok=True)
# trilhas próprias (ElevenLabs Music), uma por reels; o "drop" cai numa batida real de cada faixa
# 08.12 faltam 10: porta + deep tech com caixinha de música; o neon acende no primeiro kick
reel('reels_08.12_faltam-10', 'cena_faltam10.png', 560, 880,
     [(TOPO, .3), (DATA(1300, 84), 2.4), (SELO(1440, 'faltam', 32, 300), 3.1), (MSG(1540, '10 dias.', 96), 3.6)],
     'nova_deep_b.mp3', dur=10.0, seed=3, drop=1.5)
# 12.12 line completa: baile funk com sino; nomes no ritmo, estouro na batida de 9.17s e corte seco junto com a música
reel('reels_12.12_line-completa', 'cena_line.png', 460, 700,
     [(TOPO, .3), (DATA(1110, 76), 1.8), (SELO(1240, 'line-up', 30, 280), 2.4)] + [(NOME(i, 1340, 54, 74), t) for i, t in enumerate([2.48, 3.4, 4.32, 5.02, 5.48, 6.4])]
     + [(CAP(1590, 'ingressos no link', 34), 9.3)],
     'nova_funk_b.mp3', dur=11.3, seed=5, drop=9.17)
# 15.12 faltam 3: trailer com relógio; impacto em 11.75s solta o "ingressos no link"
reel('reels_15.12_faltam-3', 'cena_faltam3.png', 560, 880,
     [(TOPO, .3), (DATA(1300, 84), 1.93), (SELO(1440, 'faltam', 32, 300), 3.9), (MSG(1540, '3 dias.', 96), 4.88), (CAP(1690, 'ingressos no link', 26), 11.85)],
     'nova_trailer_b.mp3', dur=13.0, seed=9, drop=11.75)
