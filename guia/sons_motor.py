"""26/12 (pedido dele: som de carro e moto quando acelera): ronco de motor em loop sem emenda, feito por síntese.
O jogo (carro.gd) sobe o tom (pitch_scale) e o volume com a velocidade e o acelerador.
carro: 4 cilindros em marcha lenta (~30 explosões/s), grave e redondo. moto: 1 cilindro (~24/s), mais rasgado e agudo.
Saída: Jogo_Godot/audio/motor_carro.wav, motor_moto.wav (1 s, loop)."""
import numpy as np, wave, os
SR = 22050; D = os.path.dirname(os.path.abspath(__file__)); J = os.path.join(D, '..', 'Jogo_Godot', 'audio')
def grava(nome, x):
    x = x / np.max(np.abs(x)) * 0.8; b = (x * 32767).astype('<i2')
    with wave.open(os.path.join(J, nome), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(b.tobytes())
def motor(f0, harm, aspero, seed):
    rng = np.random.default_rng(seed); n = SR; t = np.arange(n) / SR      # 1 s exato: f0 inteiro fecha o loop
    x = sum(a * np.sin(2 * np.pi * f0 * k * t + rng.uniform(0, 6.28)) for k, a in harm)
    # cada explosão é um pulso: envelope periódico na frequência de explosão
    fase = (t * f0) % 1.0; pulso = np.exp(-fase * aspero)
    ruido = np.fft.irfft(np.fft.rfft(rng.normal(size=n)) * (np.arange(n // 2 + 1) < 1800))   # ruído grave periódico (FFT = loop)
    x = x * (0.55 + 0.45 * pulso) + 0.25 * ruido / np.std(ruido) * pulso * 0.3
    # leve oscilação de rotação (2 Hz, inteiro: fecha o loop)
    return x * (1 + 0.06 * np.sin(2 * np.pi * 2 * t))
grava('motor_carro.wav', motor(30, [(1, 1.0), (2, 0.7), (3, 0.35), (4, 0.25), (6, 0.12), (8, 0.06)], 5.0, 1))
grava('motor_moto.wav', motor(24, [(1, 0.8), (2, 0.9), (3, 0.6), (4, 0.5), (5, 0.4), (7, 0.25), (9, 0.18), (12, 0.1)], 9.0, 2))
print('ok')
