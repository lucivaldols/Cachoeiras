"""Grava os textos do jogo (animais, pessoas, missoes) e as miniaturas do album."""
from PIL import Image
import json, os, math
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Jogo_Godot')); os.makedirs('textures/album', exist_ok=True)
V = N = lambda l: [[CX - x, z - CZ] for x, z in l]      # ponto que ja esta nas coordenadas da vila
MAPA = json.load(open('data/mapa.json')); CX, _, CZ = MAPA['serra']
mun = lambda l: [[round(CX - x, 1), round(z + CZ, 1)] for x, z in l]      # a regiao da cachoeira foi desenhada em coordenadas proprias, espelhadas
def beira(d, lado):
    'ponto a d metros do fim do asfalto da vila, na beira do caminho; devolve x, z e o giro para olhar a rua'
    C = MAPA['caminho']
    for (a, b), (c, e) in zip(C, C[1:]):
        l = math.hypot(c - a, e - b)
        if d < l: u, v = (c - a) / l, (e - b) / l; return round(a + u * d - v * lado, 1), round(b + v * d + u * lado, 1), round(math.degrees(math.atan2(v * lado, -u * lado)))
        d -= l
bx, bz, bg = beira(385, 3.4); tx, tz, tg = beira(398, 5.2); LOJA = (156.6, 56.5, -90)   # lojas: o giro aponta para o freguês
A = dict(
 Tatu=('Tatu','Caatinga','anda',.9,[[-30,22],[30,-12]],'Cava tocas que depois servem de abrigo para outros animais. Come insetos e raízes.'),
 Veado_Catingueiro=('Veado-catingueiro','Caatinga','foge',1.6,[[-36,-40],[34,30]],'É tímido e come folhas e frutos. Ao andar, ajuda a espalhar sementes pela mata.'),
 Raposa_do_Campo=('Raposa-do-campo','Caatinga','foge',1.5,[[-40,10],[66,-22]],'Come muitos cupins e outros insetos. Não deve ser alimentada por pessoas.'),
 Cabra=('Cabra','Caatinga','anda',.9,V([[-52,-38],[-60,-34],[-150,-150]]),'É um animal de criação, muito comum no sertão. Precisa de manejo para não comer todos os brotos da mata.'),
 Lagarto=('Lagarto','Caatinga','foge',1.3,[[17,24],[-8,-50],[46,14]],'Toma sol nas pedras para esquentar o corpo. Come insetos, frutos e pequenos animais.'),
 Bem_te_vi=('Bem-te-vi','Caatinga','voa',5,V([[157,36]])+[[-18,-38]],'O nome imita o seu canto: bem-te-vi! Come insetos e frutas.'),
 Sabia=('Sabiá','Caatinga','voa',5,V([[172,70]])+[[20,-60]],'Come frutas e espalha sementes. O sabiá-laranjeira é a ave símbolo do Brasil.'),
 Peixe_Nativo=('Peixe nativo','Aquático','nada',1.1,[[2,-80],[-3,-82],[6,-84],[16,-40]],'Precisa de água limpa e de mata na beira do rio, que dá sombra e alimento.'),
 Tartaruga_de_Agua_Doce=('Tartaruga de água doce','Aquático','anda',.35,[[-14,-74],[28,-42]],'Vive na água, mas sobe para respirar e sai para tomar sol.'),
 Abelha=('Abelha','Ajudante','paira',1.6,[[-10,26],[12,42],[-50,40]],'Leva o pólen de flor em flor. Sem polinização, muitas plantas não dão frutos.'),
 Borboleta=('Borboleta','Ajudante','paira',1.2,V([[158,31]])+[[4,34],[-20,-46],[40,8]],'Já foi lagarta! Adulta, bebe o néctar e ajuda a polinizar as flores.'),
 Joaninha=('Joaninha','Ajudante','parado',0,[[-4.5,20],[-18,-52]],'Come pulgões, que atacam as plantas. É uma ajudante natural das hortas.'),
 Cobra=('Cobra','Cuidado','perigo',0,[[26,16],[-31,-30]]+N([[-284,-146],[-332,-194]]),'Só ataca para se defender. Fique longe, não mexa e use bota na trilha. Em caso de picada, procure logo um hospital.'),
 Escorpiao=('Escorpião','Cuidado','perigo',0,[[-40,37],[-6,-58]]+N([[-308,-138]]),'Gosta de lugares escuros e entulho. Olhe os calçados e não ponha a mão em buracos. Se picar, procure atendimento.'),
 Carrapato=('Carrapato','Cuidado','perigo',0,[[14,-8]]+N([[-260,-130]]),'Espera na ponta do capim. Use calça comprida na trilha e olhe o corpo depois do passeio.'),
 Javali=('Javali','Cuidado','perigo',1.2,[[62,40]]+N([[-324,-178],[-212,-114]]),'Não é nativo do Brasil. Revira o solo, suja nascentes e disputa comida com os animais daqui.'))
# perigo: vida = susto que aguenta; raio = de onde ataca; ve = de onde percebe; corre = velocidade atras do jogador (0 = fica no lugar); pausa = segundos entre ataques
PER = dict(Cobra=dict(vida=40, raio=2.0, ve=5, corre=0, pausa=2.0, moedas=5), Escorpiao=dict(vida=30, raio=1.7, ve=4, corre=0, pausa=2.2, moedas=5),
 Carrapato=dict(vida=20, raio=1.3, ve=3, corre=0, pausa=3.0, moedas=3), Javali=dict(vida=80, raio=1.9, ve=7, corre=4.2, pausa=1.8, moedas=10))
alc = dict(nada=6.5, voa=6.5, foge=5.5, perigo=5.5)
grava = lambda n, d: json.dump(d, open(f'data/{n}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
grava('animais', {k: dict(nome=a, grupo=b, jeito=c, vel=d, lugares=mun(e), fato=f, alcance=dict(Javali=13, Cobra=8, Escorpiao=8, Carrapato=7).get(k, alc.get(c, 3.6)), **({'perigo': dict(dano=10, **PER[k])} if k in PER else {})) for k, (a, b, c, d, e, f) in A.items()})
for k in A: Image.open(f'../guia/p/{k}.png').convert('RGB').resize((256, 256), Image.LANCZOS).save(f'textures/album/{k}.png')
ICO = dict(umbu='Umbu', manga='Manga', agua='Agua', coco='Coco', kit='Kit_SOS', cajado='Cajado', lanterna='Lanterna', bota='Bota', perneira='Perneira', cantil='Cantil')
COR = dict(umbu=(150, 120, 420, 420), manga=(150, 120, 430, 400), agua=(130, 110, 450, 450), coco=(150, 120, 430, 430), bota=(110, 100, 480, 440), perneira=(130, 120, 450, 460))
for k, n in ICO.items():
    i = Image.open(f'../guia/p/{n}.png').convert('RGB'); f = i.width / 560
    if k in COR: a, b, c, d = COR[k]; l = max(c - a, d - b); x, y = (a + c - l) / 2, (b + d - l) / 2; i = i.crop(tuple(round(q * f) for q in (x, y, x + l, y + l)))
    i.resize((192, 192), Image.LANCZOS).save(f'textures/album/item_{k}.png')
Image.open('../guia/p/Fogo_Florestal.png').convert('RGB').resize((256, 256), Image.LANCZOS).save('textures/album/Fogo.png')
for n in ('Guia', 'Turista', 'Aventureira', 'Brigadista', 'Ambientalista'): Image.open(f'../guia/p/{n}_34.png').convert('RGB').crop((150, 40, 470, 360)).resize((256, 256), Image.LANCZOS).save(f'textures/album/rosto_{n}.png')
Image.open('../guia/p/Medalha.png').convert('RGB').resize((256, 256), Image.LANCZOS).save('textures/album/Medalha.png')
grava('npcs', dict(
 pesquisador=dict(nome='Pesquisador', modelo='Ambientalista', reserva='Turista', x=151.5, z=51, g=-152,
  oi='Oi! Eu estudo as águas da serra. Cuidar da nascente é cuidar do rio inteiro.',
  conversas=[['O que é uma nascente?', 'É o lugar onde a água guardada debaixo da terra aparece na superfície. Ali pode começar um rio.'], ['Por que a mata é importante?', 'As raízes seguram a terra e ajudam a chuva a entrar no chão. Sem mata na beira, a terra cai dentro do rio.']]),
 brigadista=dict(nome='Brigadista', modelo='Brigadista', reserva='Aventureira', x=bx, z=bz, g=bg,
  oi='Olá! A brigada cuida da mata o ano todo. Fogo e lixo são grandes problemas na trilha.',
  conversas=[['Como evitar incêndio?', 'Não faça fogueira na mata, não jogue bituca nem vidro e não queime lixo. Viu fogo? Ligue 193.'], ['O que levar na trilha?', 'Água, boné, calçado fechado, lanche e um saquinho para trazer o seu lixo de volta.']]),
 guia=dict(nome='Guia da trilha', modelo='Guia', reserva='Aventureira', x=CX + 5.6, z=CZ - 31, g=-60,
  oi='Boa trilha! Daqui já dá para ouvir a cachoeira.',
  conversas=[['Como nadar com segurança?', 'Entre devagar, não pule de cabeça e não suba em pedra molhada. Nunca vá sozinho.'], ['O que é cabeça d\'água?', 'É quando chove lá em cima da serra e o rio sobe de repente. Se a água ficar barrenta ou subir, saia na hora.']]),
 vendedora=dict(nome='Vendedora', modelo='Aventureira', reserva='Turista', loja=True, x=LOJA[0], z=LOJA[1], g=LOJA[2],
  oi='Olha a fruta fresquinha! Fruta recupera a vida e água recupera a mana. Tem bota e perneira para quem vai subir a serra.',
  conversas=[['Como ganho moedas?', 'Cumpra missões, recolha lixo, registre bichos no álbum e espante os bichos bravos.'], ['Como me protejo na trilha?', 'Bota e perneira protegem de picada. Elas diminuem o dano dos ataques. Abra a mochila para equipar.']]),
 vendedor=dict(nome='Vendedor da trilha', modelo='Turista', reserva='Aventureira', loja=True, x=tx, z=tz, g=tg,
  oi='Última parada antes da serra! Vai subir sem água? Abasteça aqui.',
  conversas=[['Como espanto um bicho bravo?', 'Chegue perto e use Atacar. Ninguém se machuca: o bicho leva um susto e vai embora. Se a vida baixar, corra!'], ['O que são os chefões?', 'São três desafios grandes da serra. Quem dá essas missões são o guia, o pesquisador e o brigadista. Vá com a vida cheia.']])))
grava('loja', {
 'umbu': dict(nome='Umbu', tipo='vida', valor=25, preco=10, texto='Recupera 25 de vida. Fruta da Caatinga: o umbuzeiro guarda água nas raízes para aguentar a seca.'),
 'manga': dict(nome='Manga', tipo='vida', valor=50, preco=18, texto='Recupera 50 de vida. Doce e cheia de energia.'),
 'agua': dict(nome='Água', tipo='mana', valor=30, preco=10, texto='Recupera 30 de mana. Guarde a garrafa vazia e traga de volta.'),
 'coco': dict(nome='Água de coco', tipo='mana', valor=60, preco=18, texto='Recupera 60 de mana. A casca do coco vira adubo.'),
 'kit': dict(nome='Kit de socorro', tipo='cura', valor=100, preco=40, texto='Recupera toda a vida. É só no jogo: em picada de verdade, vá logo ao hospital ou ligue 192.'),
 'cajado': dict(nome='Cajado', tipo='equipa', lugar='mao', ataque=20, alcance=3.2, preco=80, modelo='itens/Item_Cajado', texto='Ataque 20. Bate no chão e espanta o bicho de mais longe.'),
 'lanterna': dict(nome='Lanterna forte', tipo='equipa', lugar='mao', ataque=35, alcance=5.0, preco=240, modelo='itens/Item_Lanterna', texto='Ataque 35. A luz forte assusta a até 5 metros.'),
 'bota': dict(nome='Bota reforçada', tipo='equipa', lugar='pes', defesa=20, preco=100, texto='Defesa 20%. Calçado fechado é a primeira proteção na trilha.'),
 'perneira': dict(nome='Perneira', tipo='equipa', lugar='pernas', defesa=30, preco=180, texto='Defesa 30%. Cobre a canela, onde a cobra costuma picar.'),
 'cantil': dict(nome='Cantil', tipo='equipa', lugar='cinto', mana=50, preco=120, texto='Aumenta a mana máxima de 100 para 150.')})
LUG=json.load(open('../guia/geo/chefes_lugares.json'))   # extremos do mapa (geo/chefes_lugares.py)
grava('chefes', {
 'escorpiao': dict(nome='Escorpião-rei', modelo='animais/Escorpiao', escala=3.4, meio=1.0, x=-316, z=-234, vida=450, dano=10, raio=3.2, ve=12, corre=3.0, pausa=1.7, especial='volta', alto=2.5, lugares=LUG['escorpiao']),
 'javali': dict(nome='Javali-rei', modelo='animais/Javali', escala=2.3, meio=1.1, x=-356, z=-254, vida=750, dano=10, raio=2.9, ve=13, corre=4.8, pausa=1.5, especial='volta', alto=2.9, lugares=LUG['javali']),
 'fogo': dict(nome='Fogo da Serra', modelo='riscos/Fogo_Florestal', escala=2.6, meio=1.4, x=-236, z=-124, vida=650, dano=10, raio=3.0, ve=13, corre=1.6, pausa=2.2, especial='brasa', alto=3.6, lugares=LUG['fogo'])})   # o fogo era forte demais: menos vida, mais lento, golpe menor
grava('missoes', [
 dict(id='nascente', titulo='O mistério da nascente', dono='pesquisador', requer='', tipo='local', alvo='nascente', total=1, moedas=150, xp=50,
  oferta='Estou investigando uma nascente aqui na serra. Você pode me ajudar? Suba a Rua do Cemitério até a trilha e, na placa, vire à direita.',
  objetivo='Encontre a nascente', andamento='Siga a linha amarela do mapa. Na trilha, a nascente fica à direita.',
  fim='Você achou a nascente! A chuva entra nas rachaduras da pedra, é filtrada e volta a sair aqui. Cada nascente é a pedra e a mata trabalhando juntas.'),
 dict(id='bichos', titulo='Amigos da serra', dono='pesquisador', requer='nascente', tipo='registro', alvo='', total=5, moedas=200, xp=80,
  oferta='Boa notícia sobre a nascente! Agora quero saber quais bichos vivem por aqui. Registre 5 espécies no seu álbum, sem assustar nenhum.',
  objetivo='Registre espécies no álbum', andamento='Chegue devagar, sem correr, e registre o bicho. Vale ave, peixe e até inseto.',
  fim='Cinco espécies! Itaitu fica entre a caatinga e a mata atlântica, por isso tem bicho dos dois. Continue completando o álbum.'),
 dict(id='lixo', titulo='Trilha limpa', dono='brigadista', requer='', tipo='coleta', alvo='lixo', total=6, moedas=180, xp=60,
  oferta='Deixaram lixo pela trilha. Os bichos podem engolir, e o plástico fica ali por muitos anos. Me ajuda a recolher 6 peças?',
  objetivo='Recolha o lixo da trilha', andamento='Tem lixo na beira da estrada, na trilha e dentro da mata.',
  fim='Trilha limpa! Garrafa no poço e bituca nas pedras chegaram com o turismo sem regra. Traga o seu lixo de volta para casa.'),
 dict(id='cachoeira', titulo='Caça à cachoeira', dono='guia', requer='', tipo='local', alvo='cachoeira', total=1, moedas=250, xp=100,
  oferta='Quer conhecer a cachoeira? Siga a trilha para o norte até o poço. Vá com calma e aproveite a vista.',
  objetivo='Chegue ao poço da cachoeira', andamento='É só seguir a trilha depois da ponte, sempre para o norte.',
  fim='Primeira medalha! Itaitu tem mais de 30 cachoeiras catalogadas. Cada uma marca onde a pedra dura encontra a pedra mais mole. Só deixe pegadas.'),
 dict(id='mirante', titulo='Olho de brigadista', dono='brigadista', requer='lixo', tipo='local', alvo='mirante', total=1, moedas=150, xp=60,
  oferta='Do mirante a gente vê fumaça de longe. Suba a escada da torre, à esquerda da trilha, e olhe a serra por mim.',
  objetivo='Suba no mirante', andamento='O mirante fica no morro à esquerda da trilha. Para subir a escada, é só andar para a frente.',
  fim='Nenhuma fumaça à vista! Daqui se vê a vila, que já se chamou Riachão e Serra Azul. As serras de Jacobina têm uns 200 km.'),
 dict(id='compras', titulo='Mochila pronta', dono='vendedor', requer='nascente', tipo='compra', alvo='', total=3, moedas=60, xp=30,
  oferta='Daqui para cima tem bicho bravo. Compre 3 coisas numa das lojas, qualquer uma, e eu devolvo um agrado em moedas.',
  objetivo='Compre na loja', andamento='Escolha na loja. Fruta para a vida, água para a mana.',
  fim='Mochila pronta! Comprar de quem mora aqui deixa o dinheiro com a gente da vila. Abra a mochila para usar ou equipar.'),
 dict(id='escorpiao', titulo='Chefão: Escorpião-rei', dono='guia', requer='cachoeira', tipo='chefe', alvo='escorpiao', total=len(LUG['escorpiao']), moedas=200, xp=120,
  oferta='Juntaram entulho pela serra, e apareceram 3 escorpiões enormes, cada um num canto longe do mapa! Espante todos. Leve frutas e um cajado.',
  objetivo='Espante os Escorpiões-rei', andamento='Quando aparecer o círculo vermelho no chão, saia de dentro dele.',
  fim='Os Escorpiões-rei foram embora! Escorpião gosta de lixo e entulho. Coleta seletiva e quintal limpo protegem a vila.'),
 dict(id='javali', titulo='Chefão: Javali-rei', dono='pesquisador', requer='bichos', tipo='chefe', alvo='javali', total=len(LUG['javali']), moedas=300, xp=160,
  oferta='Quatro javalis gigantes estão revirando a terra nos cantos mais longes da serra. Eles não são daqui e estragam a água. Consegue espantar todos?',
  objetivo='Espante os Javalis-rei', andamento='Ele corre atrás de você. Guarde o fôlego para fugir do círculo vermelho.',
  fim='Os Javalis-rei largaram a serra! Bicho de fora, como javali, capim africano e gato que fica bravo, toma o lugar dos nativos.'),
 dict(id='fogo', titulo='Chefão: Fogo da Serra', dono='brigadista', requer='mirante', tipo='chefe', alvo='fogo', total=len(LUG['fogo']), moedas=500, xp=250,
  oferta='Alerta! O fogo começou em 5 pontos longe da vila, o maior desafio da brigada. Vá com mana cheia, proteção e muita fruta.',
  objetivo='Apague os focos do Fogo da Serra', andamento='As brasas caem onde você está. Não fique parado!',
  fim='Fogo apagado! O fogo corre pela serra inteira, e queimar pasto ainda é costume perigoso aqui. Na vida real: saia de perto e ligue 193.'),
 # ---- v0.4: cada pessoa só oferece a próxima depois que a anterior termina (campo requer)
 dict(id='radio_vila', titulo='Ouvinte da vila', dono='vendedora', requer='', tipo='radio', alvo='comunitaria', total=1, moedas=50, xp=30,
  oferta='Você já ouviu a Rádio Comunitária? Ela dá os avisos da vila e da serra. Aperte o botão Rádio e procure a estação.',
  objetivo='Sintonize a Rádio Comunitária', andamento='Botão Rádio, no canto de cima. Use Estação até chegar na Comunitária.',
  fim='Agora você sabe de tudo! Desde 1937 a vila lia as notícias do mundo no jornal O Lidador. O sertão nunca foi tão isolado.'),
 dict(id='carona', titulo='Volta na vila', dono='vendedora', requer='radio_vila', tipo='dirigir', alvo='', total=30, moedas=120, xp=60,
  oferta='Preciso que alguém leve o carro para dar uma volta e ver se está tudo certo. Pegue um carro parado na rua e rode 300 metros, devagar.',
  objetivo='Dirija pela vila', andamento='Chegue perto de um carro parado e aperte Usar. Na vila, devagar: tem gente e criança na rua.',
  fim='Carro em ordem! A estrada para Tapiranga é de 1955. Na rua da vila, devagar: quem anda a pé tem a preferência.'),
 dict(id='feira', titulo='Feira limpa', dono='vendedora', requer='carona', tipo='coleta', alvo='lixo', total=14, moedas=160, xp=70,
  oferta='Depois da feira sempre sobra embalagem pelo chão. Me ajuda a deixar a vila e a estrada limpas?',
  objetivo='Recolha o lixo', andamento='Conta todo o lixo que você já recolheu. O resto está na estrada e na mata.',
  fim='Vila limpa! A feira de segunda na Praça da Matriz vendia rapadura, beiju, caçuá e balaio feitos pelas mulheres da vila.'),
 dict(id='estoque', titulo='Mochila de aventureiro', dono='vendedor', requer='compras', tipo='compra', alvo='', total=4, moedas=80, xp=40,
  oferta='A serra é grande. Quem vai longe leva água, fruta e kit. Compre mais 4 coisas e eu dou um troco.',
  objetivo='Compre na loja', andamento='Qualquer item da loja conta, até equipamento.',
  fim='Mochila completa! Guia com curso conhece a trilha e protege o visitante. Itaitu tem associação de guias, a ACAGI.'),
 dict(id='poco_limpo', titulo='Cachoeira sem lixo', dono='guia', requer='escorpiao', tipo='coleta', alvo='lixo', total=10, moedas=180, xp=90,
  oferta='Depois do escorpião, sobrou muito lixo pela trilha da cachoeira. Vamos deixar tudo limpo para quem vem depois?',
  objetivo='Recolha o lixo', andamento='Conta todo o lixo que você já recolheu. Procure na trilha e na mata.',
  fim='Poço limpo! A água destas serras abastece 51 municípios e 1,3 milhão de pessoas. Garrafa aqui é garrafa na torneira de alguém.'),
 dict(id='catalogo', titulo='Catálogo da serra', dono='pesquisador', requer='javali', tipo='registro', alvo='', total=12, moedas=300, xp=150,
  oferta='Com o javali longe, os bichos nativos voltaram. Quero 12 espécies no álbum para o meu catálogo.',
  objetivo='Registre espécies no álbum', andamento='Procure na mata, no rio e perto das pedras. Devagar e sem assustar.',
  fim='Doze espécies! Qualquer pessoa pode registrar bichos em apps como iNaturalist e eBird e ajudar a ciência.'),
 dict(id='mutirao', titulo='Mutirão na floresta', dono='brigadista', requer='fogo', tipo='coleta', alvo='lixo', total=25, moedas=400, xp=200,
  oferta='Lixo seco na mata vira combustível para o fogo. A brigada está fazendo um mutirão. Você entra?',
  objetivo='Recolha o lixo da mata', andamento='Conta todo o lixo que você já recolheu. A floresta é o lugar que mais tem.',
  fim='Mutirão concluído! Mutirão é tradição da vila: o adjutório, herdado dos povos indígenas e africanos. Mata limpa queima menos.')])

# ---------- Roteiro (ROTEIRO.md): lugares com placa, pessoas, itens e as missoes novas. Fatos dos documentos de Itaitu.
import numpy as np
_T = np.fromfile('data/terreno.bin', '<f4').reshape(MAPA['celulas'][1], MAPA['celulas'][0], 4)[..., 0]
def chao(x, z):
    (x0, z0), p = MAPA['origem'], MAPA['passo']; i, j = (z - z0) / p, (x - x0) / p; a, b = int(i), int(j); u, v = i - a, j - b
    return round(float(_T[a, b] * (1 - u) * (1 - v) + _T[a + 1, b] * u * (1 - v) + _T[a, b + 1] * (1 - u) * v + _T[a + 1, b + 1] * u * v), 2)
PL = dict(m='cenarios/Placa', c='poste'); PD = lambda dx, dz, e=1.2, g=0: dict(m='cenarios/Pedra', dx=dx, dz=dz, e=e, g=g, c='malha')
FL = lambda m, e=1.6: dict(m=m, e=e)
LUG = dict(   # id: (placa, x, z, fato ao chegar, coisas em volta)
 igreja=('', 150, 92, '', []),
 placa_1838=('1838', 147, 48, '1838: o Riachão vira Freguesia do Coração de Jesus.', [PL]),
 placa_1839=('1839', 146, 76, '1839: vira Distrito de Paz, com juiz eleito para resolver as brigas pequenas.', [PL]),
 placa_1956=('1956', 146, 106, '1956: chega a luz elétrica. É a primeira festa junina com luz na vila.', [PL]),
 placa_2020=('2020', 160, 118, '2020: a lei protege as fachadas antigas num raio de 150 m da Igreja Matriz.', [PL]),
 danca=('', 147, 64, '', []),
 nascente_2=('Nascente', -184.7, -292.9, 'Mais uma nascente: a água da chuva entrou nas rachaduras da pedra e saiu aqui, filtrada.', [PL, PD(3, 2, .8)]),
 nascente_3=('Nascente', -57.2, -362.2, 'Daqui a água desce para longe. A serra é um castelo d\'água para meio estado.', [PL, PD(-3, 2, .8)]),
 poco_escuro=('Poço escuro', -255, -362, '', [PL]),
 caatinga=('Caatinga', -40, -150, 'Caatinga: plantas que guardam água e perdem as folhas na seca. Não é deserto, é cheia de vida.', [PL, FL('natureza/Cacto_Leve', 1.4) | dict(dx=3, dz=1)]),
 mata=('Mata da serra', -300, -209, 'Mata úmida da encosta: uma ilha de Mata Atlântica que ficou presa na serra.', [PL]),
 campo_rupestre=('Campo rupestre', -433, -251.7, 'Campo rupestre: planta crescendo na pedra, no vento e no sol forte do alto.', [PL]),
 sempre_viva_1=('Sempre-viva', -425, -232, 'Sempre-viva: a flor seca e continua bonita. Arrancar para vender ameaça a planta.', [FL('natureza/Flor_Amarela') | dict(dx=1.5, dz=0)]),
 sempre_viva_2=('Canela-de-ema', -443, -272, 'Canela-de-ema: planta típica do campo de pedra, que só cresce em lugares assim.', [FL('natureza/Flor_Roxa') | dict(dx=1.5, dz=0)]),
 sempre_viva_3=('Flor da mamangava', -412, -212, 'A mamangava, uma abelha grande, poliniza as flores do campo de pedra.', [FL('natureza/Flor_Amarela') | dict(dx=1.5, dz=0)]),
 sempre_viva_4=('Flor do beija-flor', -446.4, -295.9, 'O beija-flor-de-gravata-verde só vive nos campos rupestres e ajuda as flores daqui.', [FL('natureza/Flor_Roxa') | dict(dx=1.5, dz=0)]),
 queimada_1=('Área queimada', 16, -378, 'Muda plantada! Semente nativa daqui ajuda a mata a voltar.', [PL]),
 queimada_2=('Área queimada', -19.8, 262, 'Muda plantada! O campo de pedra pode levar décadas para voltar depois do fogo.', [PL]),
 queimada_3=('Área queimada', -424, -140, 'Muda plantada! Não é por mim, é pelas outras gerações.', [PL]),
 queimada_4=('Área queimada', 383, 39.9, 'Muda plantada! Cada árvore de pé é menos terra caindo no rio.', [PL]),
 gaiola=('Quintal', 222, 92, '', [PL]),
 engenho=('Engenho', 240, 65, '', [PL, dict(m='cenarios/Barraca', dx=4, dz=0, g=90, e=1.0, c='caixa')]),
 erva_1=('Aroeira', 214, 56, 'Aroeira: árvore nativa. A raizeira sabe o nome e o uso que aprendeu com os mais velhos.', [FL('natureza/Arbusto', 1.3) | dict(dx=1.6, dz=0)]),
 erva_2=('Barbatimão', 225, 56, 'Barbatimão: planta do quintal, guardada no saber das raizeiras da vila.', [FL('natureza/Arbusto', 1.1) | dict(dx=1.6, dz=0)]),
 erva_3=('Pitanga', 226, 67, 'Pitanga: dá fruta e sombra no quintal, e os passarinhos adoram.', [FL('natureza/Arbusto', 1.4) | dict(dx=1.6, dz=0)]),
 erva_4=('Sucupira', 214, 68, 'Sucupira: árvore do sertão que também aparece na lista das plantas da vila.', [FL('natureza/Arbusto', 1.2) | dict(dx=1.6, dz=0)]),
 ruinas_brejo=('Ruínas do Brejo', 60, -60, 'Ruínas do Brejo: pedras de um tempo antigo da vila, que contam a história de quem viveu aqui.', [PL, PD(3, 3, 1.1), PD(-3, 4, .9, 40)]),
 timbo=('Timbó', 254, 180, 'Timbó: hoje Itaitu tem 4 comunidades quilombolas certificadas, como Lázaro do Timbó e Lagoa do Timbó.', [PL]),
 garimpo=('Garimpo velho', -151, -410, 'Garimpo velho: dizem que os primeiros a chegar foram garimpeiros, perto da cachoeira das Arapongas.', [PL, PD(3, -2, 1.0)]),
 paredao=('Quartzito', -448, -195, '', [PL, PD(-5, 0, 3.0, 20)]),
 gruta=('Gruta dos ossos', -328, 110, '', [PL, PD(-4, -3, 2.2), PD(-4, 3, 2.2, 90), PD(-6.5, 0, 2.6, 45)]))
CHEGA = dict(igreja=9.0, danca=6.0, paredao=5.0, gruta=5.0)
import vistoria as VI   # nada em cima da rua de pedra nem da trilha (vistoria.py)
for k, (t, x, z, f, cs) in list(LUG.items()):
    if cs:
        nx, nz = VI.afastar(x, z, 1.3 + max([max(abs(c.get('dx', 0)), abs(c.get('dz', 0))) for c in cs] + [0]))
        LUG[k] = (t, nx, nz, f, cs)
_MP = json.load(open('data/mapa.json', encoding='utf-8'))
for p in _MP['props']:
    if p['m'] == 'cenarios/Placa' and not VI.livre(p['x'], p['z'], 1.3):
        p['x'], p['z'] = VI.afastar(p['x'], p['z'], 1.3); p['y'] = round(chao(p['x'], p['z']) - .02, 3)
grava('mapa', _MP)
H = dict(lugares={k: dict(t=t, x=x, y=chao(x, z), z=z, f=f, raio=CHEGA.get(k, 4.5), coisas=[dict(c, x=round(x + c.get('dx', 0), 1), z=round(z + c.get('dz', 0), 1), y=chao(x + c.get('dx', 0), z + c.get('dz', 0))) for c in cs]) for k, (t, x, z, f, cs) in LUG.items()})
grava('historia', H)

NP = json.load(open('data/npcs.json', encoding='utf-8'))
NP.update(
 contadora=dict(nome='Contadora de histórias', modelo='Aventureira', reserva='Turista', x=147, z=96, g=-110,
  oi='Cada canto desta vila tem uma história. Quer ouvir?',
  conversas=[['De onde vem o nome Itaitu?', 'É tupi e quer dizer "pedra grande". Antes a vila se chamava Riachão, e depois Serra Azul.'], ['Quem morava aqui antes?', 'Os Payayá e outros povos indígenas. Depois chegaram garimpeiros, gente escravizada da África e europeus.']]),
 dona_palha=dict(nome='Dona da Palha', modelo='Aventureira', reserva='Turista', x=147, z=32, g=-100,
  oi='Vassoura de palha de licuri e cesto de cipó: tudo feito à mão aqui na vila.',
  conversas=[['Como era a feira?', 'Era na Praça da Matriz, às segundas. Tinha rapadura, beiju, caçuá e balaio feitos pelas mulheres.'], ['Por que comprar daqui?', 'O dinheiro fica com a gente da vila, e o saber de fazer não se perde.']]),
 mestre_fitas=dict(nome='Mestre das Fitas', modelo='Guia', reserva='Ambientalista', x=146, z=60, g=-100,
  oi='Sanfona, pandeiro e triângulo! Bora trançar as fitas?',
  conversas=[['O que é a Dança de Fitas?', 'Cada um segura uma fita presa num mastro e a gente dança trançando, cantando junto.'], ['Por que ensinar as crianças?', 'Se ninguém ensinar, a brincadeira some. Cultura viva é cultura que passa adiante.']]),
 raizeira=dict(nome='Raizeira', modelo='Aventureira', reserva='Turista', x=220, z=61, g=-90,
  oi='Cada planta do meu quintal tem nome e história.',
  conversas=[['Quem são as raizeiras?', 'Mulheres e homens que conhecem as plantas. É um saber que veio dos povos indígenas e africanos.'], ['Posso usar planta como remédio?', 'Só com orientação de quem sabe e do posto de saúde. Planta errada também faz mal.']]),
 guardiao=dict(nome='Seu Guardião', modelo='Ambientalista', reserva='Guia', x=-160, z=-66, g=30,
  oi='Eu não corto árvore, não toco fogo e não caço. Me chamavam de doido!',
  conversas=[['Por que cuidar da mata?', 'Não é por mim, é pelas outras gerações. A mata segura a água e a terra.'], ['O fogo faz mal à serra?', 'O campo de pedra não nasceu para o fogo. Depois que queima, pode levar décadas para voltar.']]))
for k, n in NP.items():
    n['x'], n['z'] = VI.afastar(n['x'], n['z'], 1.3)
grava('npcs', NP)

LJ = json.load(open('data/loja.json', encoding='utf-8'))
LJ.update(rapadura=dict(nome='Rapadura', tipo='vida', valor=40, preco=14, texto='Recupera 40 de vida. Os engenhos de Itaitu mandavam rapadura no lombo do burro para as cidades vizinhas.'),
 beiju=dict(nome='Beiju', tipo='vida', valor=30, preco=12, texto='Recupera 30 de vida. Feito de mandioca, nas casas de farinha da vila.'))
grava('loja', LJ)
from PIL import ImageDraw
for k, (fundo, forma) in dict(rapadura=('#f3e3c4', '#8a4b1c'), beiju=('#e9f0e2', '#f7f1e3')).items():
    i = Image.new('RGB', (192, 192), fundo); d = ImageDraw.Draw(i)
    if k == 'rapadura': d.rounded_rectangle((40, 60, 152, 132), 14, fill=forma, outline='#5a2f10', width=5); d.line((60, 80, 132, 80), fill='#a8652a', width=4)
    else: d.ellipse((30, 60, 162, 132), fill=forma, outline='#c9b48c', width=5); d.arc((52, 74, 140, 118), 200, 340, fill='#d8c79f', width=4)
    i.save(f'textures/album/item_{k}.png')

M = lambda **k: k
NOVAS = [
 M(id='nome_da_vila', titulo='Pedra grande', dono='contadora', requer='', tipo='local', alvo='igreja', total=1, moedas=100, xp=40,
  oferta='Sabe o que quer dizer Itaitu? É tupi. Vá até a frente da Igreja Matriz e olhe a serra atrás dela.', objetivo='Vá até a frente da Igreja Matriz', andamento='A igreja fica no meio da praça.',
  fim='Itaitu quer dizer "pedra grande". A vila já se chamou Riachão, virou Serra Azul em 1938 e Itaitu em 1943.'),
 M(id='freguesia', titulo='A vila que não sumiu', dono='contadora', requer='nome_da_vila', tipo='local', alvo='placa_1838,placa_1839,placa_1956,placa_2020', total=4, moedas=160, xp=70,
  oferta='Em 1918 um escritor disse que o Riachão "prometia desaparecimento". Leia as 4 placas da praça e veja se ele acertou.', objetivo='Leia as placas de história da praça', andamento='Cada placa tem um ano.',
  fim='Ele errou! A vila não sumiu porque o povo cuidou dela. As casas antigas em volta da igreja são a memória em pedra e cal.'),
 M(id='feira_de_segunda', titulo='Feira na praça', dono='dona_palha', requer='', tipo='compra', alvo='rapadura,beiju,umbu', total=3, moedas=60, xp=40,
  oferta='A feira era às segundas, na Praça da Matriz. Compre 3 coisas da terra: rapadura, beiju ou umbu.', objetivo='Compre rapadura, beiju ou umbu', andamento='As vendedoras da praça têm.',
  fim='As mulheres da vila sempre tiraram renda do que faziam: vassoura de licuri, cesto de cipó, beiju. Comprar daqui deixa o dinheiro aqui.'),
 M(id='castelo_dagua', titulo='Água para 1,3 milhão', dono='pesquisador', requer='nascente', tipo='local', alvo='nascente,nascente_2,nascente_3', total=3, moedas=220, xp=100,
  oferta='As serras seguram o vento úmido e fazem brotar água. Visite 3 nascentes e veja de onde vem a água de meio estado.', objetivo='Visite 3 nascentes', andamento='Siga a luz até a próxima nascente.',
  fim='As nascentes das Serras de Jacobina abastecem pelo menos 51 municípios e 1,3 milhão de pessoas. Por isso a serra é um "castelo d\'água".'),
 M(id='agua_escura', titulo='A água é suja?', dono='guia', requer='cachoeira', tipo='local', alvo='poco_escuro', total=1, moedas=120, xp=60,
  oferta='Tem turista que se assusta com o poço marrom e acha que é sujeira. Vá lá ver de perto.', objetivo='Vá até o poço escuro', andamento='Fica rio acima da ponte.',
  fim='Não é sujeira! A cor escura vem da matéria orgânica, das folhas da serra. Sujeira mesmo é lixo e esgoto.'),
 M(id='esgoto', titulo='Onde vai o esgoto?', dono='pesquisador', requer='castelo_dagua', tipo='coleta', alvo='lixo', total=8, moedas=150, xp=80,
  oferta='O esgoto de muitas casas vai direto para os córregos. Enquanto isso não muda, ajude a tirar o lixo da beira da água.', objetivo='Recolha lixo', andamento='Lixo perto da água estraga a água de todo mundo.',
  fim='Esgoto no córrego estraga a água que desce para 51 cidades. A solução é tratar: fossa certa, biodigestor, bacia de evapotranspiração.'),
 M(id='tres_biomas', titulo='Três mundos numa trilha', dono='guia', requer='bichos', tipo='local', alvo='caatinga,mata,campo_rupestre', total=3, moedas=220, xp=110,
  oferta='Numa caminhada dá para sair da caatinga, passar pela mata úmida e chegar ao campo de pedra no alto. Vá aos três.', objetivo='Visite caatinga, mata e campo rupestre', andamento='Cada placa marca um ambiente.',
  fim='Poucos lugares juntam três ambientes tão perto. A mata da serra é uma ilha verde que ficou presa no alto quando o clima esquentou, há uns 10 mil anos.'),
 M(id='sempre_vivas', titulo='Jardim de pedra', dono='pesquisador', requer='tres_biomas', tipo='local', alvo='sempre_viva_1,sempre_viva_2,sempre_viva_3,sempre_viva_4', total=4, moedas=200, xp=100,
  oferta='No alto da serra tem planta que só existe ali. Visite 4 delas. Só olhe e fotografe: não arranque nada!', objetivo='Visite 4 plantas do campo rupestre', andamento='Elas ficam no alto, perto do mirante.',
  fim='O campo rupestre ocupa menos de 1% do Brasil e tem milhares de plantas, muitas que só existem nele. Planta bonita é planta no lugar.'),
 M(id='tatu_bola', titulo='Bichos da caatinga', dono='pesquisador', requer='catalogo', tipo='registro', alvo='Tatu,Veado_Catingueiro,Raposa_do_Campo,Lagarto', total=4, moedas=200, xp=100,
  oferta='A caatinga não é deserto. Fotografe tatu, veado-catingueiro, raposa-do-campo e lagarto.', objetivo='Fotografe 4 bichos da caatinga', andamento='Os que você já tem no álbum contam.',
  fim='A caatinga tem 178 tipos de mamíferos e 591 de aves, e bichos ameaçados como o tatu-bola. Caçar e prender bicho é crime.'),
 M(id='gaiola', titulo='Passarinho é no céu', dono='brigadista', requer='mirante', tipo='local', alvo='gaiola', total=1, moedas=120, xp=60,
  oferta='Um morador ainda prende sabiá na gaiola. Vá conversar com ele no quintal, com calma e respeito.', objetivo='Vá até o quintal da gaiola', andamento='Conversar resolve mais que brigar.',
  fim='Ele soltou o sabiá! Pegar passarinho do mato ajuda o tráfico de animais. Passarinho bonito é passarinho solto.'),
 M(id='guardiao', titulo='Plantar onde queimou', dono='guardiao', requer='fogo', tipo='local', alvo='queimada_1,queimada_2,queimada_3,queimada_4', total=4, moedas=400, xp=200,
  oferta='Onde você apagou o fogo a terra ficou pelada. Me ajuda a plantar uma muda nativa em cada lugar queimado?', objetivo='Plante mudas nas áreas queimadas', andamento='São os lugares dos focos de fogo.',
  fim='O campo de pedra não nasceu para o fogo como o cerrado: pode levar décadas para voltar. Plantar nativa com semente daqui ajuda.'),
 M(id='engenho', titulo='Rapadura de tropeiro', dono='vendedor', requer='estoque', tipo='local', alvo='engenho', total=1, moedas=150, xp=70,
  oferta='Itaitu tinha dezenas de engenhos. A rapadura ia no lombo do burro para Mairi, Baixa Grande e Capim Grosso. Vá ver o engenho.', objetivo='Vá até o engenho', andamento='Fica no leste da vila.',
  fim='Engenho, casa de farinha e olaria eram lugar de trabalho e de encontro. Os mutirões, os adjutórios, vêm dos povos indígenas e africanos.'),
 M(id='danca_de_fitas', titulo='A união faz a força', dono='mestre_fitas', requer='', tipo='local', alvo='danca', total=1, moedas=100, xp=50,
  oferta='Junte-se à roda na praça! Cada um segura uma fita e a gente trança cantando.', objetivo='Vá até a roda de fitas na praça', andamento='É ali do lado.',
  fim='A Dança de Fitas ensina união: quando cada um faz a sua parte, a fita fica bonita. Se ninguém ensinar, a brincadeira some.'),
 M(id='raizeira', titulo='O quintal que cura', dono='raizeira', requer='', tipo='local', alvo='erva_1,erva_2,erva_3,erva_4', total=4, moedas=160, xp=80,
  oferta='Cada planta do meu quintal tem um nome que aprendi com os mais velhos. Visite 4 e eu te conto.', objetivo='Visite 4 plantas do quintal', andamento='Elas têm plaquinha.',
  fim='Raizeiras e rezadeiras guardam um saber que veio dos povos indígenas e africanos. É patrimônio da vila. Nunca use planta como remédio sem orientação.'),
 M(id='povos_da_terra', titulo='Quem chegou primeiro', dono='contadora', requer='freguesia', tipo='local', alvo='ruinas_brejo,timbo,garimpo', total=3, moedas=250, xp=120,
  oferta='Antes da vila, esta terra era dos Payayá e de outros povos. Depois vieram garimpeiros e gente escravizada da África. Visite 3 lugares dessa história.', objetivo='Visite 3 lugares da memória', andamento='Cada lugar tem uma placa.',
  fim='A história de Itaitu é feita de indígenas, africanos e europeus. Hoje a vila tem 4 comunidades quilombolas certificadas.'),
 M(id='ouro', titulo='O ouro de 1,9 bilhão de anos', dono='guia', requer='povos_da_terra', tipo='local', alvo='garimpo', total=1, moedas=200, xp=100,
  oferta='Volte ao garimpo velho e olhe a pedra com outros olhos: o ouro dali é antigo demais.', objetivo='Volte ao garimpo velho', andamento='Fica do outro lado do rio.',
  fim='Esse ouro se juntou na pedra há uns 1,9 bilhão de anos. O garimpo tirou em décadas o que a Terra levou eras para fazer, e deixou mercúrio na água.'),
 M(id='pedra_antiga', titulo='Mais velha que o oxigênio', dono='pesquisador', requer='ouro', tipo='local', alvo='paredao', total=1, moedas=250, xp=120,
  oferta='Estas pedras viram o oxigênio aparecer no ar. Suba até o paredão de quartzito e encoste a mão nele.', objetivo='Suba até o paredão de quartzito', andamento='Fica no alto, a oeste.',
  fim='A serra nasceu do fundo de um mar antigo, entre dois pedaços de continente que bateram há uns 2,6 bilhões de anos. O quartzito é duro: por isso ficou de pé.'),
 M(id='megafauna', titulo='A preguiça do tamanho de um elefante', dono='pesquisador', requer='pedra_antiga', tipo='local', alvo='gruta', total=1, moedas=500, xp=250,
  oferta='Há 20 mil anos tinha preguiça gigante, tatu enorme e tigre-dente-de-sabre por aqui. Ache a gruta dos ossos.', objetivo='Ache a gruta dos ossos', andamento='Fica num vale ao sul da serra.',
  fim='Em Jacobina acharam a preguiça Eremotherium: até 6 m e 4 a 5 toneladas, maior que um elefante. Sumiu há 10 mil anos. As pedras grandes vão ficar. O que mais vai ficar com elas?')]
# 0.7.0 Itaitu Território Vivo: missões do Painel Ambiental (números conferidos nos dados reais do MapBiomas, data/territorio.*)
NOVAS += [
 M(id="guardioes", titulo="Guardiões da Floresta", dono="brigadista", requer="fogo", tipo="painel", alvo="ano:2012,toque:queimou", total=2, moedas=300, xp=150, oferta="O Fogo da Serra que você apagou é do jogo. Mas o fogo de verdade também passa por aqui. Abra o Painel ambiental no Menu, vá até 2012 e toque num lugar que queimou.", objetivo="No Painel ambiental: veja 2012 e toque onde queimou", andamento="Menu, Painel ambiental. Volte os anos até 2012 e toque na mancha laranja, lá embaixo no mapa.", fim="Isso é dado real do MapBiomas. De 1985 a 2025, o distrito de Itaitu teve cicatriz de fogo em 25 anos. Perto da vila, o fogo de 2012 pegou 0,7% da área. Viu fumaça? Ligue 193."),
 M(id="recuperacao", titulo="Floresta em Recuperação", dono="guardiao", requer="guardiao", tipo="painel", alvo="ano:1985,ano:2015,toque:voltou", total=3, moedas=300, xp=150, oferta="Muda plantada é só o começo. Quer ver a natureza voltando de verdade? No Painel ambiental, compare 1985 com 2015 e toque num lugar que era pasto e virou mato de novo.", objetivo="No Painel: veja 1985 e 2015 e toque onde a vegetação voltou", andamento="Em 1985 o amarelo é pasto. Vá para 2015 e toque num lugar que era amarelo e ficou verde.", fim="No mapa do MapBiomas, em 1985 mais da metade desta área era pasto. Em 2015, quase nenhum: o cerrado voltou em quase metade do mapa. Quando a gente deixa, a serra se recupera."),
 M(id="observadores", titulo="Observadores da Paisagem", dono="guia", requer="nascente", tipo="painel", alvo="ano:2005,ano:2025,toque:virou_cidade", total=3, moedas=250, xp=120, oferta="Guia de trilha precisa enxergar a paisagem mudando. No Painel ambiental, compare 2005 com 2025 e toque num lugar que virou cidade.", objetivo="No Painel: veja 2005 e 2025 e toque onde virou cidade", andamento="O vermelho é área urbana. Toque num quadrado vermelho de 2025 que ainda não era vermelho em 2005.", fim="Em 2005 a área urbana ocupava 9,5% do mapa; em 2025, 15,4%. A vila cresce, e crescer com cuidado é deixar mata nas nascentes e nos morros."),
 M(id="nascentes", titulo="Proteção das Nascentes", dono="pesquisador", requer="bichos", tipo="painel", alvo="toque:nascente,ano:1985", total=2, moedas=250, xp=120, oferta="Lembra da nascente? Quero entender o lugar dela. No Painel ambiental, toque na nascente e depois veja como era em 1985.", objetivo="No Painel: toque na nascente e veja 1985", andamento="A nascente é o ponto azul. As linhas finas são as curvas de nível: cada uma sobe 10 metros.", fim="A nascente do jogo fica a uns 580 metros de altitude, um pouco acima da praça. Em 1985 o MapBiomas mostrava pasto em volta dela; em 2025, cerrado. Mata em volta da nascente ajuda a segurar a água."),
 M(id="ciencia", titulo="Ciência Cidadã", dono="pesquisador", requer="catalogo", tipo="painel", alvo="toque:mata,toque:cerrado,toque:cidade,toque:queimou", total=4, moedas=300, xp=150, oferta="Cientista também confere mapa. Faça um levantamento no Painel ambiental: toque num lugar de mata, num de cerrado, num de cidade e num que já queimou.", objetivo="No Painel: toque em mata, cerrado, cidade e onde queimou", andamento="Verde escuro é mata, verde claro é cerrado, vermelho é cidade e laranja é fogo. Vale qualquer ano.", fim="Levantamento feito! O MapBiomas é feito por uma rede de universidades, ONGs e empresas de tecnologia, e os mapas são abertos: qualquer pessoa pode ver Itaitu em plataforma.mapbiomas.org.")]
MS = json.load(open('data/missoes.json', encoding='utf-8')); MS = [m for m in MS if m['id'] not in {n['id'] for n in NOVAS}] + NOVAS
for m in MS:
    if m['tipo'] == 'local':
        for p in m['alvo'].split(','): assert p in H['lugares'] or p in MAPA['pontos'], p
grava('missoes', MS)
