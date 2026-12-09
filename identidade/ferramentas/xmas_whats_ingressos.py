"""Arte de WhatsApp (1080x1350) dos ingressos da XMAS PARTY, sem "no link": horário e endereço no lugar.
uso: python3 xmas_whats_ingressos.py <pasta fontes>"""
import sys, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'xmas_spoilers.py')).read()
L = src.split('\n')
defs = '\n'.join(L[:34]) + '\n' + '\n'.join(l for l in src[src.index('AB = '):src.index('# story: data em 1170')].split('\n')) + '\n' + src[src.index('LOTE = '):src.index("peca('story_ingressos.png'")]
exec(defs)
peca('whats_ingressos.png', 'grav_ingressos.png', topo(745, 400) + SELO(850, 'ingressos', 24, 240) + PRECOS(945, 20, 68, 180)
     + f"<div class='c cap' style='top:1063px;font-size:19px;color:#e9cf96'>{LOTE}</div>"
     + MSG(1112, 'sexta, 23h.', 60)
     + "<div class='c cap' style='top:1208px;font-size:18px;color:#e9cf96'>The House &nbsp;|&nbsp; Av. Arthur Nonato, 6505</div>", (150, 1.6), H=1350, y0=170)
