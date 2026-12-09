"""Arte do menu (Jogo_Godot/textures/menu): topo do logo (serra low-poly com cachoeira) e ícones brancos dos botões."""
import os, math
from PIL import Image, ImageDraw, ImageFilter
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Jogo_Godot', 'textures', 'menu'); os.makedirs(D, exist_ok=True)
S = 4  # desenha grande e reduz (bordas lisas)
def salva(im, nome, w): im.resize((w, int(im.height * w / im.width)), Image.LANCZOS).save(f'{D}/{nome}.png')
# ---------- topo do logo: pedras, cachoeira, copas
W, H = 520 * S, 230 * S; im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
p = lambda pts: [(x * S, y * S) for x, y in pts]
d.polygon(p([(60, 230), (130, 70), (205, 40), (250, 120), (230, 230)]), '#8a7b6d'); d.polygon(p([(130, 70), (205, 40), (190, 130), (120, 150)]), '#a79a8b')
d.polygon(p([(290, 230), (275, 110), (330, 35), (400, 60), (460, 230)]), '#8a7b6d'); d.polygon(p([(330, 35), (400, 60), (380, 140), (320, 120)]), '#a79a8b')
d.polygon(p([(232, 60), (292, 60), (300, 230), (226, 230)]), '#4fb6e8')
for i, x in enumerate(range(238, 292, 9)): d.line(p([(x, 62), (x + (i % 2) * 2, 228)]), '#c9ecfb', 3 * S)
d.ellipse(p([(200, 196), (325, 236)]), '#e9f7fd')
for cx, cy, r, c in [(95, 150, 42, '#3f8a38'), (140, 118, 32, '#58a83e'), (60, 190, 38, '#4f9a3a'), (410, 140, 40, '#3f8a38'), (455, 185, 40, '#58a83e'), (370, 110, 28, '#6dbb45'), (215, 55, 22, '#58a83e'), (305, 52, 24, '#6dbb45')]:
    for k in range(3): d.regular_polygon((cx * S, (cy - k * 6) * S, (r - k * 9) * S), 6, rotation=k * 20, fill=c if k else '#2f6e2c')
salva(im, 'logo_topo', 520)
# ---------- ícones (brancos, 96 px)
def icone(nome, desenha):
    im = Image.new('RGBA', (96 * S, 96 * S)); desenha(ImageDraw.Draw(im), lambda *v: tuple(a * S for a in v)); salva(im, 'ic_' + nome, 96)
B = 'white'
icone('jogar', lambda d, k: d.polygon([k(26, 14), k(80, 48), k(26, 82)], B))
icone('pincel', lambda d, k: (d.line([k(70, 14), k(36, 58)], B, 12 * S), d.ellipse(k(14, 54, 44, 84), B)))
def carro(d, k):
    d.rounded_rectangle(k(8, 40, 88, 70), 10 * S, B); d.polygon([k(24, 42), k(34, 20), k(64, 20), k(76, 42)], B)
    for x in (26, 70): d.ellipse(k(x - 11, 60, x + 11, 82), B); d.ellipse(k(x - 5, 66, x + 5, 76), (0, 0, 0, 0))
icone('carro', carro)
def engrenagem(d, k):
    for a in range(8): t = a * math.pi / 4; d.line([k(48, 48), k(48 + 38 * math.cos(t), 48 + 38 * math.sin(t))], B, 16 * S)
    d.ellipse(k(18, 18, 78, 78), B); d.ellipse(k(36, 36, 60, 60), (0, 0, 0, 0))
icone('config', engrenagem)
def brilho(d, k):
    for cx, cy, r in ((40, 52, 32), (74, 22, 14)): d.polygon([k(cx, cy - r), k(cx + r * .28, cy - r * .28), k(cx + r, cy), k(cx + r * .28, cy + r * .28), k(cx, cy + r), k(cx - r * .28, cy + r * .28), k(cx - r, cy), k(cx - r * .28, cy - r * .28)], B)
icone('novo', brilho)
def continuar(d, k):
    d.arc(k(10, 10, 86, 86), 40, 330, B, 10 * S); d.polygon([k(36, 30), k(66, 48), k(36, 66)], B)
icone('continuar', continuar)
def pessoa(d, k): d.ellipse(k(30, 10, 66, 46), B); d.pieslice(k(14, 50, 82, 118), 180, 360, B)
icone('pessoa', pessoa)
def pessoas(d, k):
    for x, e in ((28, .8), (68, .8), (48, 1.0)): d.ellipse(k(x - 15 * e, 14 + (1 - e) * 20, x + 15 * e, 44 + (1 - e) * 10), B); d.pieslice(k(x - 28 * e, 50 + (1 - e) * 20, x + 28 * e, 112), 180, 360, B)
icone('pessoas', pessoas)
icone('voltar', lambda d, k: d.line([k(62, 14), k(30, 48), k(62, 82)], B, 14 * S, joint='curve'))
icone('moeda', lambda d, k: (d.ellipse(k(10, 10, 86, 86), '#f7bf3a'), d.ellipse(k(22, 22, 74, 74), '#ffd968')))
icone('pino', lambda d, k: (d.pieslice(k(22, 8, 74, 60), 0, 360, B), d.polygon([k(26, 46), k(70, 46), k(48, 90)], B), d.ellipse(k(38, 24, 58, 44), (0, 0, 0, 0))))
print(sorted(os.listdir(D)))
