"""Conserta o borrão tremendo acima do neon no vídeo da cortina.
Causa: a primeira limpeza do "why not?" gravado pela IA usava uma máscara fixa em TODOS os quadros, então,
enquanto a cortina se mexia, o inpaint borrava o veludo ali. Agora o trecho é refeito a partir do vídeo bruto da IA,
com máscara calculada quadro a quadro: só pinta onde o "why not?" dourado realmente aparece.
Uso: python3 xmas_cortina_conserta_borrao.py <FINAL sem logo.mp4> <bruto_ia.mp4> <saida.mp4>"""
import sys, subprocess
import numpy as np, cv2

FIN, RAW, OUT = sys.argv[1:4]
W, H, FPS = 1080, 1920, 24
Y0, Y1, X0, X1 = 455, 630, 360, 730            # caixa onde a limpeza antiga agia
MY0, MY1, MX0, MX1 = 495, 590, 400, 690        # onde o "why not?" da IA fica

def ler(f):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return np.frombuffer(p, np.uint8).reshape(-1, H, W, 3)
fin, raw = ler(FIN), ler(RAW)
NR = len(raw)
# FINAL = começo da IA esticado (abertura "why not? apresenta") e depois a IA em velocidade normal, 36 quadros atrasada
def qual_raw(i):
    return min(NR - 1, max(0, i - 36)) if i >= 88 else 12   # na abertura a cortina está parada: usa um quadro já aceso (os primeiros da IA vêm do preto)

pena = np.zeros((Y1 - Y0, X1 - X0), np.float32); pena[8:-8, 8:-8] = 1
pena = cv2.GaussianBlur(pena, (0, 0), 4)[..., None]
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', FIN,
                        '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-crf', '12', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'copy', OUT],
                       stdin=subprocess.PIPE)
pintados = 0
for i, f in enumerate(fin):
    r = raw[qual_raw(i)]
    reg = r[Y0:Y1, X0:X1].copy()
    im = reg.astype(int); b, g, rr = im[..., 0], im[..., 1], im[..., 2]
    ouro = (g > 70) & (rr > 110) & (g > .62 * rr) & (b < .75 * g)   # só o dourado do texto; veludo vermelho não passa
    m = np.zeros(reg.shape[:2], np.uint8)
    m[MY0 - Y0:MY1 - Y0, MX0 - X0:MX1 - X0] = ouro[MY0 - Y0:MY1 - Y0, MX0 - X0:MX1 - X0]
    if m.sum() > 20:   # só pinta quando o texto dourado está de fato visível
        # histerese: pega também as bordas mais fracas das letras (antialias e pontinhos), mas só perto do texto forte
        fraco = (g > 30) & (g > .45 * rr) & (b < .85 * g)
        perto = cv2.dilate(m, np.ones((31, 31), np.uint8)) > 0
        m = ((m > 0) | (fraco & perto)).astype(np.uint8)
        m = cv2.dilate(m * 255, np.ones((9, 9), np.uint8)); reg = cv2.inpaint(reg, m, 7, cv2.INPAINT_TELEA); pintados += 1
    out = f.copy(); base = out[Y0:Y1, X0:X1].astype(np.float32)
    # iguala o brilho do remendo ao do quadro final (a abertura tem escurecimento por cima), medindo na borda da caixa
    anel = (pena[..., 0] < .35)
    ganho = (base[anel].mean() + .5) / (reg.astype(np.float32)[anel].mean() + .5)   # um ganho só (não por cor), pra não tingir
    reg = np.clip(reg.astype(np.float32) * np.clip(ganho, 0, 3), 0, 255)
    out[Y0:Y1, X0:X1] = (base * (1 - pena) + reg * pena).astype(np.uint8)
    enc.stdin.write(out.tobytes())
enc.stdin.close(); enc.wait(); print(len(fin), 'quadros,', pintados, 'com limpeza do why not?')
