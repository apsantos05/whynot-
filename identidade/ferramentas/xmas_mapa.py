"""Mapa da festa do dia 18.12 nas cores de Natal (PNG transparente para o site).
Mesma disposição da planta enviada; os lounges são um pouco maiores para o toque no celular.
Gera assets/natal/mapa.png e imprime os espaços para config.mapaNatal.
Uso: python xmas_mapa.py"""
import os, subprocess, tempfile, json

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W, H = 473, 590
BROWSER = next(p for p in [r'C:\Program Files\Google\Chrome\Application\chrome.exe',
                           r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'] if os.path.exists(p))

OURO, MARFIM, VINHO, VERDE, VERM = '#e8c46e', '#fff3d6', '#2a070c', '#0d3b21', '#b0121e'

# lounges: nome -> (x, y)
LW, LH = 46, 56
L = {}
for i in range(4):  L[f'L{i + 1}'] = (128 + i * 52, 95)
L['L5'], L['L6'] = (84, 366), (134, 366)
L['L7'], L['L8'] = (293, 366), (343, 366)
for i in range(3):  L[f'L{i + 9}'] = (172 + i * 51, 490)


def ret(x, y, w, h, fill='none', stroke=OURO, sw=1.6, rx=0, op=1):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>'


def txt(x, y, t, fs=17, cor=MARFIM, rot=0):
    g = f' transform="rotate({rot} {x} {y})"' if rot else ''
    return (f'<text x="{x}" y="{y}" font-size="{fs}" fill="{cor}" text-anchor="middle" dominant-baseline="central"{g}>{t}</text>')


s = ret(1, 1, W - 2, H - 2, VINHO, OURO, 2)
s += ret(1, 1, 122, 293, 'none') + txt(60, 147, 'ENTRADA', 18, rot=90)
s += ret(123, 1, 211, 88, '#241013', '#7a5a3a') + txt(228, 45, 'SEM ACESSO', 14, '#b89a6a')
s += ret(410, 1, 62, 131, VERM) + txt(441, 67, 'CAIXA', 17, rot=-90)
s += ret(410, 132, 62, 248, VERDE) + txt(441, 256, 'BAR', 18, rot=-90)
s += txt(271, 262, 'PISTA', 21, OURO)
s += ret(88, 426, 297, 163, '#4a0d16') + txt(236, 456, 'BACKSTAGE', 19, OURO)
s += ret(165, 484, 164, 105, VINHO)
s += ret(88, 491, 31, 98, VERDE) + txt(103.5, 540, 'BAR', 14, rot=90)
s += ret(185, 360, 103, 66, VERM) + txt(236.5, 393, 'PALCO', 20)
s += txt(42, 482, 'WC', 17) + txt(42, 502, 'MASC', 17)
s += txt(430, 482, 'WC', 17) + txt(430, 502, 'FEM', 17)
for n, (x, y) in L.items():
    s += ret(x, y, LW, LH, 'url(#g)', MARFIM, 1.4, 7) + txt(x + LW / 2, y + LH / 2, n, 18, '#2a0408')

html = f'''<!doctype html><meta charset="utf-8"><style>
@import url("https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@800&display=block");
*{{margin:0}} html,body{{background:transparent;overflow:hidden}} svg{{display:block;width:{W}px;height:{H}px;font-family:"Hanken Grotesk",Arial,sans-serif;font-weight:800;letter-spacing:.03em}}
</style><svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff1c8"/><stop offset=".6" stop-color="#e8c46e"/><stop offset="1" stop-color="#c2943a"/></linearGradient></defs>{s}</svg>'''

with tempfile.TemporaryDirectory() as t:
    page = os.path.join(t, 'p.html')
    open(page, 'w', encoding='utf-8').write(html)
    out = os.path.join(R, 'assets', 'natal', 'mapa.png')
    subprocess.run([BROWSER, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=3',
                    '--default-background-color=00000000', f'--window-size={W},{H}', '--virtual-time-budget=6000',
                    f'--screenshot={out}', 'file:///' + page.replace('\\', '/')], check=True, capture_output=True)

# espaços para o config, com 2px de folga em volta de cada lounge
for n, (x, y) in L.items():
    a, b, c, d = x - 2, y - 2, x + LW + 2, y + LH + 2
    pts = f'{a:g},{b:g} {c:g},{b:g} {c:g},{d:g} {a:g},{d:g}'
    grupo = 'De frente pro palco' if int(n[1:]) <= 4 else 'Ao lado do palco' if int(n[1:]) <= 8 else 'Backstage'
    print('      ' + '{ nome: ' + json.dumps('Lounge ' + n) + f', grupo: "{grupo}", pontos: "{pts}", reservado: false }},')
