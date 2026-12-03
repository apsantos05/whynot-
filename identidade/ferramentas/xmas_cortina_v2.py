"""Reels 05.12 (cortina abrindo), versão 2 no padrão das artes:
- tira a data que veio gravada pela IA (fonte diferente) e coloca o bloco DATA padrão (18.12 Playfair itálico dourado + SEXTA-FEIRA Cinzel);
- no lugar só da The House, entra o par why not? × The House no topo quando a cortina abre.
Uso: python3 xmas_cortina_v2.py <pasta fontes> <entrada sem logo .mp4> <saida.mp4>"""
import os, sys, io, base64, subprocess
import numpy as np, cv2
from PIL import Image
from playwright.sync_api import sync_playwright

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FD, IN, OUT = sys.argv[1:4]
W, H, FPS = 1080, 1920, 24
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
CAMADAS = [  # (html, entra em s, duração do fade)
    (f"<img src='data:image/png;base64,{b64(PAR)}' style='position:absolute;left:270px;top:395px;width:540px;filter:drop-shadow(0 3px 10px rgba(0,0,0,.8))'>", 6.0, .6),
    ("<div class='c ouro' style='top:1150px;font-size:92px'>18.12</div><div class='c cap' style='top:1254px;font-size:27px'>sexta-feira</div>", 6.7, .7),
]
def render():
    out = []
    with sync_playwright() as p:
        br = p.chromium.launch(); pg = br.new_page(viewport={'width': W, 'height': H})
        for h, _, _ in CAMADAS:
            pg.set_content(f"<style>{CSS}</style>{h}"); pg.evaluate('document.fonts.ready.then(()=>0)'); pg.wait_for_timeout(250)
            out.append(np.asarray(Image.open(io.BytesIO(pg.screenshot(omit_background=True))).convert('RGBA')).astype(np.float32) / 255)
        br.close()
    return out
lays = render()
# máscara da data gravada, tirada do último quadro
last = subprocess.run(['ffmpeg', '-v', 'error', '-sseof', '-0.1', '-i', IN, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
im = np.frombuffer(last[:W * H * 3], np.uint8).reshape(H, W, 3).astype(int)
gold = (im[..., 1] > 45) & (im[..., 2] > 60) & (im[..., 1] > .5 * im[..., 2])
m = np.zeros((H, W), np.uint8); Y0, Y1, X0, X1 = 1135, 1280, 370, 730
m[Y0:Y1, X0:X1] = gold[Y0:Y1, X0:X1].astype(np.uint8) * 255
m = cv2.dilate(m, np.ones((11, 11), np.uint8))
P = 40
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', IN, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', IN,
                        '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
                        '-c:a', 'copy', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
ease = lambda x: 1 - (1 - min(1, max(0, x))) ** 3
n = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    t = n / FPS; f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
    if t >= 6.2:  # a data da IA começa a surgir ~6.5s
        sub = f[Y0 - P:Y1 + P, X0 - P:X1 + P]; ms = m[Y0 - P:Y1 + P, X0 - P:X1 + P]
        f[Y0 - P:Y1 + P, X0 - P:X1 + P] = cv2.inpaint(sub, ms, 9, cv2.INPAINT_TELEA)
    fr = f[..., ::-1].astype(np.float32) / 255
    for (h, t0, d), L in zip(CAMADAS, lays):
        a = ease((t - t0) / d)
        if a > 0: al = L[..., 3:4] * a; fr = fr * (1 - al) + L[..., :3] * al
    enc.stdin.write((np.clip(fr, 0, 1) * 255).astype(np.uint8)[..., ::-1].tobytes()); n += 1
enc.stdin.close(); enc.wait(); print(n, 'quadros ->', OUT)
