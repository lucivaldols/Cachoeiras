"""Falas do jogo com vozes neurais do Edge (grátis). Cada fala vira audio/voz/<quem>/<md5 do texto>.ogg;
o jogo calcula o mesmo md5 do texto mostrado (Voz.falar), então qualquer texto novo só precisa rodar isto de novo.
Uso: python vozes.py [--so N]   (cache em guia/voz_wav: só gera o que falta)"""
import json, hashlib, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
D = os.path.dirname(os.path.abspath(__file__)); J = os.path.join(D, '..', 'Jogo_Godot')
ler = lambda n: json.load(open(f'{J}/data/{n}.json', encoding='utf-8'))
# quem fala: (voz neural do Edge, tom, ritmo). Só há 3 vozes nativas pt-BR; tom e ritmo diferenciam cada pessoa.
A, F, T = 'pt-BR-AntonioNeural', 'pt-BR-FranciscaNeural', 'pt-BR-ThalitaMultilingualNeural'
VOZ = dict(
 pesquisador=(A, '+0Hz', '-6%'), brigadista=(A, '-8Hz', '-4%'), guia=(A, '+6Hz', '+6%'),
 vendedor=(A, '+4Hz', '+8%'), mestre_fitas=(A, '+2Hz', '+10%'), guardiao=(A, '-16Hz', '-14%'),
 vendedora=(F, '+5Hz', '+8%'), dona_palha=(F, '-7Hz', '-8%'), raizeira=(F, '-14Hz', '-16%'),
 contadora=(T, '-3Hz', '-6%'),
 tropeiro=(A, '-12Hz', '-10%'), torcedora=(F, '+9Hz', '+10%'),      # 23/12: NPCs das missões novas
 # personagens que a pessoa joga: narram as curiosidades
 Guia=(A, '+10Hz', '+2%'), Turista=(A, '+3Hz', '+0%'), Brigadista=(A, '-5Hz', '+0%'),
 Ambientalista=(A, '+7Hz', '-3%'), Aventureira=(T, '+5Hz', '+4%'))
NPC, MIS, ANI, HIS = ler('npcs'), ler('missoes'), ler('animais'), ler('historia')
falas = []
for k, n in NPC.items():
    falas += [(k, n['oi'])] + [(k, c[1]) for c in n['conversas']]
for m in MIS:
    falas += [(m['dono'], m[c]) for c in ('oferta', 'andamento', 'fim')]
curio = [l['f'] for l in HIS['lugares'].values() if l['f']] + [a['fato'] for a in ANI.values()]
for p in ('Guia', 'Turista', 'Aventureira', 'Brigadista', 'Ambientalista'):
    falas += [(p, t) for t in curio]
falas = list(dict.fromkeys(falas))
h = lambda t: hashlib.md5(t.encode('utf-8')).hexdigest()
if '--so' in sys.argv: falas = falas[:int(sys.argv[sys.argv.index('--so') + 1])]
def gera(qt):
    quem, t = qt; voz, tom, ritmo = VOZ[quem]
    pasta = 'eu_' + quem if quem[0].isupper() else quem   # 'guia' (vila) e 'Guia' (jogador) seriam a mesma pasta no Windows
    w = f'{D}/voz_mp3/{pasta}/{h(t)}.mp3'; o = f'{J}/audio/voz/{pasta}/{h(t)}.ogg'
    os.makedirs(os.path.dirname(w), exist_ok=True); os.makedirs(os.path.dirname(o), exist_ok=True)
    if not os.path.exists(w):
        for k in range(4):
            r = subprocess.run([sys.executable, '-m', 'edge_tts', '--voice', voz, f'--pitch={tom}', f'--rate={ritmo}', '--text', t, '--write-media', w], capture_output=True, text=True)
            if r.returncode == 0 and os.path.exists(w) and os.path.getsize(w) > 1000: break
            time.sleep(3 * (k + 1))
        else: return f'FALHOU {quem}: {t[:40]}'
    if '--refaz' in sys.argv or not os.path.exists(o) or os.path.getmtime(o) < os.path.getmtime(w):
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', w, '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-16:TP=-1.5', '-ar', '24000', '-ac', '1', '-c:a', 'libvorbis', '-q:a', '2', o])
    return None
print(len(falas), 'falas')
with ThreadPoolExecutor(int(os.environ.get('VOZES_JUNTAS', '4'))) as ex:
    for i, r in enumerate(ex.map(gera, falas)):
        if r: print(r)
        if i % 25 == 0: print(i, flush=True)
print('pronto')
