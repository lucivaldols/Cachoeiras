"""26/12 (pedido dele: "use o gemini para gerar vozes dos NPCs e das missões que estão sem"): falas dos moradores e das missões
com a voz do Gemini, uma voz fixa por morador (a mesma em todas as missões dele). Mesmo esquema do vozes.py:
audio/voz/<quem>/<md5 do texto>.ogg. As curiosidades narradas pelo personagem do jogador continuam com o vozes.py (Edge).
Cache em guia/voz_gemini/<quem>/<md5>.wav (só gera o que falta). Antes: cópia das vozes do Edge em guia/v/voz_edge_26-12/.
Uso: python vozes_gemini.py [--so-faltando]"""
import json, hashlib, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
D = os.path.dirname(os.path.abspath(__file__)); J = os.path.join(D, '..', 'Jogo_Godot')
ler = lambda n: json.load(open(f'{J}/data/{n}.json', encoding='utf-8'))
# quem fala: (voz do Gemini, jeito de falar). Masculinas e femininas conforme o vozes.py.
VOZ = dict(
 pesquisador=('Iapetus', 'pesquisador de campo baiano, calmo, claro e curioso'),
 brigadista=('Alnilam', 'brigadista florestal do sertão baiano, firme e cuidadoso'),
 guia=('Puck', 'guia de trilha jovem de Itaitu, animado e simpático'),
 vendedor=('Achird', 'vendedor da feira da vila, falante e brincalhão'),
 mestre_fitas=('Sadachbia', 'mestre de fitas da festa, alegre e cantado'),
 guardiao=('Algenib', 'guardião velho da serra, voz grave, pausada e sábia'),
 tropeiro=('Rasalgethi', 'tropeiro do sertão, voz rouca e tranquila'),
 vendedora=('Laomedeia', 'vendedora da praça, alegre e acolhedora'),
 dona_palha=('Sulafat', 'senhora artesã da palha, carinhosa e sem pressa'),
 raizeira=('Gacrux', 'raizeira idosa, sábia, fala baixa e pausada'),
 contadora=('Vindemiatrix', 'contadora de histórias da vila, suave e envolvente'),
 torcedora=('Zephyr', 'torcedora animada, rápida e cheia de energia'))
NPC, MIS = ler('npcs'), ler('missoes')
falas = []
for k, n in NPC.items(): falas += [(k, n['oi'])] + [(k, c[1]) for c in n['conversas']]
for m in MIS: falas += [(m['dono'], m[c]) for c in ('oferta', 'andamento', 'fim')]
falas = [f for f in dict.fromkeys(falas) if f[0] in VOZ and f[1].strip()]
h = lambda t: hashlib.md5(t.encode('utf-8')).hexdigest()
sem = lambda q, t: not os.path.exists(f'{J}/audio/voz/{q}/{h(t)}.ogg')
falas.sort(key=lambda f: not sem(*f))          # as que estão sem voz primeiro
if '--so-faltando' in sys.argv: falas = [f for f in falas if sem(*f)]
def uma(f):
    q, t = f; w = f'{D}/voz_gemini/{q}/{h(t)}.wav'; o = f'{J}/audio/voz/{q}/{h(t)}.ogg'
    os.makedirs(os.path.dirname(w), exist_ok=True); os.makedirs(os.path.dirname(o), exist_ok=True)
    if not os.path.exists(w):
        for m in ['gemini-3.1-flash-tts-preview', 'gemini-3.8-flash-tts', 'gemini-3.1-flash-tts-preview']:   # 26/12: o 3.8 bateu o limite do dia (too_many_requests)
            r = subprocess.run(['gemini-api', 'tts', t, '--style', VOZ[q][1], '-m', m, '-v', VOZ[q][0], '--language', 'pt-BR', '--out', w], capture_output=True, text=True)
            if r.returncode == 0 and os.path.exists(w): break
            time.sleep(8)
        else: return f'COTA {q} {t[:40]}'   # 3 tentativas sem voz: limite do Gemini, para e continua outro dia (o cache guarda o feito)
    # mesmo volume para todos (-16 LUFS) e corta o silêncio das pontas
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', w, '-af', 'silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,loudnorm=I=-16:TP=-2', '-ar', '24000', '-ac', '1', '-c:a', 'libvorbis', '-q:a', '4', o], check=True)
    return 'ok'
print(len(falas), 'falas'); t0 = time.time(); res = []
with ThreadPoolExecutor(1) as ex:
    for i, r in enumerate(ex.map(uma, falas)):
        res.append(r)
        if r != 'ok': print(r, flush=True)
        if r.startswith('COTA'): break
        time.sleep(4)
        if i % 20 == 0: print(i, 'feitas', round(time.time() - t0), 's', flush=True)
print('fim:', res.count('ok'), 'ok de', len(falas))
