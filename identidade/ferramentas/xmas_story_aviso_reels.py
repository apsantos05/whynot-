"""Story aviso: hoje 13h sai o reels da cortina. uso: python3 xmas_story_aviso_reels.py <pasta fontes> <hora>"""
import sys, os
HORA = sys.argv[2] if len(sys.argv) > 2 else '13h'
sys.argv = sys.argv[:2]
src = open(os.path.join(os.path.dirname(__file__), 'xmas_spoilers.py')).read()
src = src.split("peca('story_spoiler_1")[0] + src[src.index('# ==== PADRÃO'):src.index('# story: data em 1170')]
exec(src)
peca(f'story_aviso_reels_{HORA}.png', 'cortina_entreaberta.png', TOPO +
     "<div style='position:absolute;left:120px;right:120px;top:1180px;height:560px;background:radial-gradient(ellipse at 50% 45%,rgba(6,1,2,.75),rgba(6,1,2,0) 70%)'></div>"
     + SELO(1200, 'hoje', 32, 260) + MSG(1300, f'às {HORA}.', 150)
     + "<div class='c ouro' style='top:1480px;font-size:76px'>a cortina abre.</div>"
     + "<div class='c cap' style='top:1600px;font-size:24px'>reels novo no perfil</div>", (200, 1.3))
