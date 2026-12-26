"""Falas da Rádio Comunitária com a voz do Gemini (Aoede, pt-BR). Os textos ficam em fala.ps1.
Depois: python radio/boletim.py e ffmpeg -i radio/wav/comunitaria_N.wav -c:a libvorbis -q:a 3 ../Jogo_Godot/audio/radio/comunitaria_N.ogg"""
import re, subprocess, time, os
D = os.path.dirname(os.path.abspath(__file__))
T = dict(re.findall(r'"(b\d+)" = "(.*?)";', open(f'{D}/fala.ps1', encoding='utf-8').read()))
ESTILO = 'locutora de rádio comunitária do interior da Bahia, animada, calorosa e natural, sem pressa'
for k, t in sorted(T.items(), key=lambda i: int(i[0][1:])):
    if os.path.exists(f'{D}/fala_gemini/{k}.wav'): continue   # 26/12: só gera o que falta
    for m in ['gemini-3.8-flash-tts'] * 3 + ['gemini-3.1-flash-tts-preview']:   # o principal às vezes fica ocupado
        r = subprocess.run(['gemini-api', 'tts', t, '--style', ESTILO, '-m', m, '-v', 'Aoede', '--language', 'pt-BR', '--out', f'{D}/fala_gemini/{k}.wav'], capture_output=True, text=True, shell=True)
        if r.returncode == 0: print(k, m); break
        time.sleep(5)
