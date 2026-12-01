"""XMAS PARTY, vídeo de suspense para story (1080x1920, 30fps, 10s).
Cortina fechada; a luz da fresta pulsa no ritmo do grave abafado da festa do outro lado, o veludo balança,
a câmera aproxima devagar; logos, data e a pergunta entram em sequência; no fim a luz estoura e corta.
Uso: python3 xmas_story_suspense.py <pasta fontes> <som.mp3> <saida.mp4>"""
import os, sys, base64, io, subprocess
import numpy as np, cv2
from PIL import Image
from playwright.sync_api import sync_playwright

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FD, SOM, OUT = sys.argv[1:4]
F = R + '/xmas-party/spoilers/fundos/'
W, H, FPS, DUR = 1080, 1920, 30, 10.0
b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
PF = FD + '/fontsource-playfair-display-5.3.0/package/files/'; CZ = FD + '/fontsource-cinzel-5.3.0/package/files/'
CSS = f"""@font-face{{font-family:P;font-style:italic;src:url(data:font/woff2;base64,{b64(PF+'playfair-display-latin-400-italic.woff2')})}}
@font-face{{font-family:C;src:url(data:font/woff2;base64,{b64(CZ+'cinzel-latin-400-normal.woff2')})}}
*{{margin:0}} body{{width:1080px;height:1920px;background:transparent;position:relative}}
.c{{position:absolute;left:0;right:0;text-align:center}}
.ouro{{font-family:P;font-style:italic;line-height:1.02;background:linear-gradient(180deg,#fff1c8 0%,#e8c46e 45%,#b8862b 72%,#f3d98f 100%);
 -webkit-background-clip:text;color:transparent;filter:drop-shadow(0 3px 10px rgba(0,0,0,.85))}}
.cap{{font-family:C;color:#f3e2b6;letter-spacing:.34em;padding-left:.34em;text-shadow:0 2px 3px rgba(0,0,0,.95)}}"""
PAR = R + '/assets/parceiros/xmas_par_logos.png'
TEXTOS = [  # (html, entra em)
    (f"<img src='data:image/png;base64,{b64(PAR)}' style='position:absolute;left:260px;top:230px;width:560px'>", 1.2),
    ("<div class='c ouro' style='top:1540px;font-size:96px'>18.12</div><div class='c cap' style='top:1648px;font-size:28px'>sexta-feira</div>", 4.2),
    ("<div class='c cap' style='top:1740px;font-size:24px;color:#e9cf96'>o que tem atrás da cortina?</div>", 6.6),
]

def camadas():
    out = []
    with sync_playwright() as p:
        br = p.chromium.launch(); pg = br.new_page(viewport={'width': W, 'height': H})
        for h, _ in TEXTOS:
            pg.set_content(f"<style>{CSS}</style>{h}"); pg.evaluate('document.fonts.ready.then(()=>0)'); pg.wait_for_timeout(250)
            out.append(np.asarray(Image.open(io.BytesIO(pg.screenshot(omit_background=True))).convert('RGBA')).astype(np.float32) / 255)
        br.close()
    return out

ease = lambda x: 1 - (1 - min(1, max(0, x))) ** 3
# envelope do grave: lê o áudio e mede a energia em cada quadro, para a luz pulsar junto com o som
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', SOM, '-ac', '1', '-ar', '12000', '-af', 'lowpass=f=160', '-f', 's16le', '-'], capture_output=True).stdout
au = np.frombuffer(raw, np.int16).astype(np.float32) / 32768; spf = 12000 // FPS
env = np.array([np.sqrt((au[i * spf:(i + 1) * spf] ** 2).mean() + 1e-9) for i in range(int(DUR * FPS))])
env = (env - np.percentile(env, 10)) / (np.percentile(env, 98) - np.percentile(env, 10) + 1e-6); env = np.clip(env, 0, 1)

base = np.asarray(Image.open(F + 'cortina_fechada.png').convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
SX = 537  # fresta entre as duas cortinas
xx = np.arange(W, dtype=np.float32); yy = np.arange(H, dtype=np.float32)
gx, gy = np.meshgrid(xx, yy)
perto = np.exp(-np.abs(gx - SX) / 240)                       # quanto o veludo perto da fresta mexe
luz_perfil = lambda larg: np.exp(-((gx - SX) / larg) ** 2)      # faixa de luz vertical na fresta
fade_v = np.clip(1 - np.abs(gy - H * .52) / (H * .55), 0, 1) ** .6
lays = camadas()
r = np.random.default_rng(4); n = 90
px, py0, pv, ps = r.uniform(SX - 160, SX + 160, n), r.uniform(0, H, n), r.uniform(10, 35, n), r.uniform(1.0, 2.6, n)

ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', OUT + '.tmp.mp4'], stdin=subprocess.PIPE)
for i in range(int(DUR * FPS)):
    t = i / FPS; e = env[i]
    # veludo balança com o grave
    dx = (6 + 10 * e) * np.sin(gy / 140 + t * 2.2) * perto * (.35 + .65 * e)
    fr = cv2.remap(base, gx + dx, gy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    # zoom lento na fresta
    z = 1.0 + .10 * ease(t / DUR)
    M = cv2.getRotationMatrix2D((SX, H * .5), 0, z); fr = cv2.warpAffine(fr, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    # luz da fresta: pulsa com o som e cresce; no fim estoura
    estouro = ease((t - 9.0) / .45) if t > 9.0 else 0
    k = .25 + .55 * e * ease(t / 2) + .25 * ease((t - 5) / 4) + 1.1 * estouro
    larg = 18 + 30 * e + 80 * estouro
    luz = (luz_perfil(larg) * fade_v)[..., None] * np.array([1, .35, .2], np.float32) * k
    luz += (luz_perfil(larg * .35) * fade_v)[..., None] * np.array([1, .85, .6], np.float32) * k * .7
    fr = 1 - (1 - fr) * (1 - np.clip(luz, 0, 1))
    # poeira dourada na luz
    pl = np.zeros((H, W), np.float32)
    for x, y0, v, s in zip(px, py0, pv, ps):
        cv2.circle(pl, (int(x), int((y0 - v * t) % H)), int(s + .5), 1.0, -1, cv2.LINE_AA)
    pl = cv2.GaussianBlur(pl, (0, 0), 1.4) * (luz_perfil(150) * .9) * (.3 + .7 * e)
    fr = 1 - (1 - fr) * (1 - np.clip(pl[..., None] * np.array([1, .8, .45], np.float32), 0, 1))
    fr = fr + (1 - fr) * (.35 * estouro) * np.array([1, .55, .35], np.float32)   # a sala inteira esquenta no estouro
    # textos
    for (h, t0), L in zip(TEXTOS, lays):
        a = ease((t - t0) / .7)
        if a > 0: al = L[..., 3:4] * a; fr = fr * (1 - al) + L[..., :3] * al
    # entra do preto e sai no preto depois do estouro
    fr *= ease(t / .8) * (1 - ease((t - 9.55) / .3))
    ff.stdin.write((np.clip(fr, 0, 1) * 255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait()
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', OUT + '.tmp.mp4', '-i', SOM, '-filter_complex', f'[1:a]afade=t=in:d=0.6,afade=t=out:st={DUR - .35:.2f}:d=0.35[a]',
                '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', str(DUR), '-movflags', '+faststart', OUT], check=True)
os.remove(OUT + '.tmp.mp4'); print(OUT)
