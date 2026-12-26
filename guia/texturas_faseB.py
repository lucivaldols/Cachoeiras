"""Texturas que emendam (Fase B, aparência, 26/12/2026): reboco das paredes, tábuas de madeira, casca de árvore e nuvem.
As paredes, madeiras e troncos do GLB chegam ao jogo com cor lisa (os nós procedurais do Blender não passam no glTF).
Aqui sai uma textura cinza-clara de cada tipo, com média 1,0; no jogo ela multiplica a cor de cada material
(a casa azul continua azul, só ganha reboco). Também sai o relevo no formato do piso_glb (R e G = inclinação).
Uso: py -I guia/texturas_faseB.py   ->   Jogo_Godot/textures/{reboco,madeira,casca}{,_relevo}.png e nuvem.png
"""
import os
import numpy as np
from PIL import Image

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Jogo_Godot', 'textures')
N = 512
rng = np.random.default_rng(26)


def ruido(n, escala, ex=1.0, ey=1.0):
    """ruído que emenda: ruído branco filtrado no espectro (a FFT já é periódica). escala = tamanho do grão em pixels"""
    f = np.fft.fftfreq(n)
    fx, fy = np.meshgrid(f * ex, f * ey)
    r = np.hypot(fx, fy) * escala
    s = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * np.exp(-r * r * 4)).real
    return (s - s.mean()) / (s.std() + 1e-9)


def relevo(h, forca):
    """inclinação da altura -> RG em 0..255 (128 = plano), como calcada_relevo.png"""
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * forca
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * forca
    out = np.zeros(h.shape + (3,), np.uint8)
    out[..., 0] = np.clip(128 - gx * 127, 0, 255)
    out[..., 1] = np.clip(128 - gy * 127, 0, 255)
    out[..., 2] = 255
    return out


def salva(nome, lum, h, forca, cor=(1.0, 1.0, 1.0)):
    lum = lum / lum.mean()                                  # média 1,0: não muda a cor do material
    srgb = np.clip(lum[..., None] * np.array(cor) * 0.78, 0, 1) ** (1 / 2.2)   # 0,78 * 1/2,2: o shader volta ao linear e divide por 0,78
    Image.fromarray((srgb * 255).astype(np.uint8)).save(os.path.join(D, nome + '.png'))
    Image.fromarray(relevo(h, forca)).save(os.path.join(D, nome + '_relevo.png'))
    print(nome, 'ok', 'faixa de brilho %.2f a %.2f' % (lum.min(), lum.max()))


# reboco caiado: manchas largas suaves + grão fino + algumas falhas (1 quadro = 2 m)
m = ruido(N, 9) * 0.06 + ruido(N, 40) * 0.03 + ruido(N, 220) * 0.015      # 26/12: conferido nas fotos dos pontos 5, 6 e 7: parede pintada lisa, só manchas suaves
falha = np.clip(ruido(N, 30) - 2.6, 0, None) * 0.5
salva('reboco', 1.0 + m - falha * 0.25, ruido(N, 160) * 0.6 + ruido(N, 25) * 0.3 - falha, 1.2)

# tábuas: 8 tábuas no quadro (1 quadro = 1,2 m -> 15 cm cada), veio comprido, junta escura entre elas
y = np.arange(N)[:, None] * np.ones((1, N))
tab = (y // (N // 8)).astype(int)
tom = rng.uniform(0.85, 1.15, 8)[tab]
veio = ruido(N, 26, ex=10.0, ey=1.0) * 0.07 + ruido(N, 9, ex=6.0, ey=1.0) * 0.05      # ex alto = veio comprido na direção da tábua
junta = (y % (N // 8)) < 3
lum = tom * (1 + veio)
lum[junta] *= 0.45
h = veio * 2 - junta * 1.0
salva('madeira', lum, h, 1.5)

# casca de árvore: sulcos verticais compridos e placas (1 quadro = 1,5 m; v = altura no mundo)
sulco = np.abs(ruido(N, 11, ex=1.0, ey=8.0))       # ey alto = sulco comprido na vertical
placa = ruido(N, 10, ex=1.0, ey=3.0)
lum = 0.75 + 0.35 * np.clip(sulco, 0, 1.5) + placa * 0.06
h = np.clip(sulco, 0, 1.5) + placa * 0.3
salva('casca', lum, h, 2.5)

# nuvem: branca, base quase reta e topo de bolhas (natureza-estilizada), alfa suave; 512 x 256
W, H = 512, 256
xx, yy = np.meshgrid(np.linspace(-1, 1, W), np.linspace(1, -1, H))
alfa = np.zeros((H, W))
for cx, cy, r in [(-0.62, -0.32, 0.3), (-0.35, -0.1, 0.42), (-0.05, 0.12, 0.55), (0.32, 0.0, 0.47), (0.6, -0.22, 0.36), (0.15, 0.38, 0.34), (-0.25, 0.3, 0.3), (0.78, -0.4, 0.22)]:
    alfa = np.maximum(alfa, np.clip(1 - np.hypot((xx - cx) / 1.0, (yy - cy) / 0.9) / r, 0, 1))
alfa *= np.clip((yy + 0.55) / 0.12, 0, 1)                 # base reta
alfa = np.clip(alfa * 3.0, 0, 1) ** 1.6      # borda das bolhas mais definida (topo recortado, não uma pílula)
som = np.clip(0.78 + 0.3 * (yy + 0.4), 0.72, 1.0)         # baixo um pouco mais cinza
img = np.dstack([som * 255, som * 255, np.clip(som * 1.03, 0, 1) * 255, alfa * 255]).astype(np.uint8)
Image.fromarray(img).save(os.path.join(D, 'nuvem.png'))
print('nuvem ok')
