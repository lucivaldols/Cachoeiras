"""Mapa da Memória: 54 missões novas sobre Itaitu (roteiro em Jogo_Godot/ROTEIRO-MAPA-DA-MEMORIA.md).

Todo fato vem dos dois documentos da vila e foi conferido no PDF; '_prova' guarda a página (pdf) e o trecho procurado:
  GEO  = "História Geoambiental de Itaitu" (Adonai Zanoni)
  HIST = "Do Riachão a Itaitu: trilhas históricas de um lugar" (Valter G. S. de Oliveira e Verusa P. de Sá)

Pode rodar quantas vezes quiser (troca pelo id, não duplica). Grava:
  - Jogo_Godot/data/missoes.json, loja.json (+ ícones dos itens novos)
  - lugares e NPCs novos em Jogo_Godot/data/historia.json e npcs.json (posição final, fora de rua e casa)
  - os mesmos lugares e NPCs em v/original/data/ (para o vila3d.py manter quando rodar de novo)
Ordem do pipeline: itaitu.py -> dados.py -> vila3d.py -> missoes_itaitu.py
"""
import json, os, sys
import numpy as np
from scipy.ndimage import distance_transform_edt

D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
G = os.path.abspath(D + '/../Jogo_Godot'); ORIG = D + '/v/original'

def lj(p): return json.load(open(p, encoding='utf-8'))
def gj(p, o): json.dump(o, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---------------------------------------------------------------- lugares novos (id: placa, x, z, fato na chegada)
PL = dict(m='cenarios/Placa', c='poste')
LUG = dict(
 m_memorial=('Memorial da Vila', 150, 8, 'Aqui a vila guarda a sua história. Cada placa nova entra no Mapa da Memória.'),
 m_1720=('1720', 150, 30, '1720: o rei autoriza uma vila nos sertões das Jacobinas.'),
 m_cruzeiro=('Cruzeiro', 160, 86, 'A igreja do Riachão existe possivelmente desde 1810, dedicada ao Sagrado Coração de Jesus.'),
 m_escola=('1832', 120, 70, '1832: o povoado ganha uma cadeira escolar para meninos.'),
 m_cemiterio=('3.420 pessoas', -55, -42, 'No começo do século 20 o distrito tinha igreja, cemitério e um barracão para a feira.'),
 m_laudo=('Laudo 07/2024', 155, 70, 'Um laudo pediu para medir o relevo de toda a vila: os desníveis entre as casas mudam a paisagem.'),
 m_motor=('Luz de 1956', 140, 62, 'Junho de 1956: chega um motor de 26 cavalos para iluminar a vila inteira.'),
 m_divino=('Divino', 152, 80, 'Festa do Divino Espírito Santo, com a Marujada na praça.'),
 m_campo=('Botafogo 1940', -10, -46, 'Botafogo de Itaitu: fundado em 12 de agosto de 1940 e jogando até hoje.'),
 m_acai=('Associação', 100, -52, 'Associação Comunitária e Assistencial de Itaitu: a ACAI nasceu com o turismo.'),
 m_parque=('Parque das Cachoeiras', 14, -30, 'Itaitu é o lugar com mais cachoeiras do roteiro Parque das Cachoeiras.'),
 m_casarao=('Casarão', 124, 46, 'Casarão colonial restaurado em 2023: hoje é espaço de memória, cultura e arte.'),
 m_canavial=('Canavial', 262, 80, 'Cana-de-açúcar: a terra de Itaitu sempre foi conhecida pela fertilidade.'),
 m_taipa=('Casa de taipa', 230, 90, 'Casa de taipa: parede de barro e madeira, como se fazia antigamente.'),
 m_fazenda=('Fazenda Medeiros', 30, -90, 'A casa da Fazenda Medeiros podia virar monumento, mas corre risco de cair.'),
 m_liga=('Liga de melhoramentos', 112, 76, 'Um tempo de promessas de progresso para o Riachão.'),
 m_povos=('Povos da serra', 248, 172, 'Payayá, Sapoiá, Topins, Maracás, Moritises e Anaiós: os povos do Sertão das Jacobinas.'),
 m_caruru=('Caruru', 258, 186, 'Caruru de sete meninos: prato de quiabo servido em promessa.'),
 m_rezadeira=('Benzedeira', 224, 52, 'A benzedeira reza, sopra e usa ramos de arruda ou espada-de-são-jorge.'),
 m_flores=('Flores de setembro', 210, 64, 'Depois da seca, com a volta da chuva, os quintais e a serra se enchem de flor.'),
 m_clareira=('Clareira', -146, -66, 'Clareira antiga: a mata cobre de novo o que foi aberto com cuidado.'),
 m_fonte=('Água da Bahia', -276, -270, '7,57% da gente da Bahia bebe água que desce destas serras.'),
 m_cafundo=('Rio Cafundó', -332, -326, 'Rio Cafundó: vem da Bacia do Salitre e forma quedas d\'água no distrito.'),
 m_marinheira=('Rio Marinheira', -319, -358, 'Rio Marinheira: outro rio do Salitre que faz cachoeira em Itaitu.'),
 m_sonhos=('Cachoeira dos Sonhos', -318, -378, 'Cachoeira dos Sonhos: uma das quedas que deram fama a Itaitu.'),
 m_pianco=('Cachoeira do Piancó', -345, -334, 'Cachoeira do Piancó: mais uma das principais da vila.'),
 m_crista=('Crista da serra', -390, -306, 'A Serra de Jacobina tem mais de 200 km e cristas de até 1.200 m de altitude.'),
 m_craton=('Cráton', -440, -190, 'Esta pedra é parte do Cráton do São Francisco, um dos pedaços de continente mais antigos do Brasil.'),
 m_f_corrego=('Serra do Córrego', -324.5, -229, 'Formação Serra do Córrego: quartzito, a pedra dura que segura a serra de pé.'),
 m_f_rio_ouro=('Rio do Ouro', -331.4, -242.8, 'Formação Rio do Ouro: uma das cinco camadas do Grupo Jacobina.'),
 m_f_cruz=('Cruz das Almas', -335.1, -256.8, 'Formação Cruz das Almas: mais uma página da pedra.'),
 m_f_meio=('Serra do Meio', -335, -270, 'Formação Serra do Meio: a quarta camada do Grupo Jacobina.'),
 m_f_paciencia=('Serra da Paciência', -344.1, -288.3, 'Formação Serra da Paciência: a quinta. A serra é um livro de cinco capítulos.'),
 m_devoniano=('Floresta antiga', -305, -215, 'Há uns 400 milhões de anos, já havia floresta nestas encostas.'),
 m_savana=('Savana de 20 mil anos', -46, -144, 'Há 20 mil anos, aqui era savana e cerrado: a casa da preguiça gigante.'),
 m_polinizadores=('Polinizadores', -418, -218, 'O beija-flor-de-gravata-verde e as mamangavas levam o pólen de flor em flor.'),
 m_trilha_bichos=('Trilha dos bichos', -184, -80, 'As trilhas em volta da vila abrigam raposas e macacos-prego.'),
 m_taboca=('Taboca', -238, -99, 'Bambu-taboca, a taquara: planta nativa daqui, usada no artesanato e nas casas.'),
 m_coroa=('Jardim de altitude', -427, -258, 'Coroa-de-frade e quaresmeira-da-serra crescem nas fendas da pedra.'),
 m_topo=('Topo da serra', -402, -318, 'Quem vive no topo da serra não tem para onde subir se o clima esquentar.'),
 m_nascente_mata=('Nascente sem parque', -52, -356, 'Itaitu ainda não tem unidade de conservação para proteger as nascentes.'),
)
# chegar: raio (m) para contar a visita
CHEGA = dict(m_campo=6.0, m_acai=6.0, m_casarao=6.0, m_fazenda=6.0)

# ---------------------------------------------------------------- NPCs novos
NPCS = dict(
 tropeiro=dict(nome='Seu Tropeiro', modelo='Guia', reserva='Turista', x=236, z=72, g=-90,
  oi='No meu tempo a rapadura saía daqui no lombo do burro!',
  conversas=[['O que era um tropeiro?', 'Quem levava a carga no lombo do burro: rapadura, melaço, cachaça, beiju e brevidade.'],
             ['Para onde ia a carga?', 'Para Mairi, Baixa Grande, Queimadas e Capim Grosso. Era dia e dia de estrada.']]),
 torcedora=dict(nome='Torcedora do Botafogo', modelo='Aventureira', reserva='Turista', x=-6, z=-40, g=60,
  oi='Domingo tem jogo! O Botafogo de Itaitu existe desde 1940.',
  conversas=[['Quem joga aqui?', 'O Botafogo e o Ipiranga movimentavam os domingos da vila com os torneios.'],
             ['O que mudou na vila?', 'Chegou o turismo das cachoeiras. Hoje vem gente de todo lugar fazer trilha.']]),
)

# ---------------------------------------------------------------- itens novos da loja
LOJA = dict(
 banana=dict(nome='Banana', tipo='vida', valor=20, preco=8, texto='Recupera 20 de vida. A banana é a fruta de destaque das roças de Itaitu.'),
 melaco=dict(nome='Melaço', tipo='vida', valor=25, preco=10, texto='Recupera 25 de vida. Os engenhos faziam rapadura, melaço e cachaça.'),
)

# ---------------------------------------------------------------- missões
def M(id, titulo, dono, requer, tipo, alvo, total, moedas, xp, oferta, objetivo, andamento, fim, prova):
    return dict(id=id, titulo=titulo, dono=dono, requer=requer, tipo=tipo, alvo=alvo, total=total, moedas=moedas, xp=xp,
                oferta=oferta, objetivo=objetivo, andamento=andamento, fim=fim, _prova=prova)

NOVAS = [
 # ---- Trilha 1: o Mapa da Memória (fio principal, Contadora)
 M('mapa_memoria', 'O Mapa da Memória', 'contadora', 'freguesia', 'local', 'm_memorial', 1, 120, 60,
   'Vou montar o Mapa da Memória de Itaitu: uma história de cada canto. Comece pelo Memorial da Vila.',
   'Vá até o Memorial da Vila', 'Fica perto da praça, descendo a rua.',
   'Primeira página! Em 1682 o primeiro arcebispo do Brasil mandou fundar a Freguesia de Santo Antônio de Jacobina, onde hoje é Campo Formoso.',
   ('HIST', 6, '1682')),
 M('vila_1720', 'Carta do rei', 'contadora', 'mapa_memoria', 'local', 'm_1720', 1, 100, 50,
   'Em 1720 chegou uma carta do rei de Portugal. Ache a placa de 1720 na praça e descubra o que ela dizia.',
   'Ache a placa de 1720', 'Ela fica no caminho da igreja.',
   'Em 5 de agosto de 1720, D. João V autorizou uma vila nos sertões das Jacobinas. Já havia fazendas, arraiais e duas missões indígenas.',
   ('HIST', 6, '5 de agosto de 1720')),
 M('desobriga', 'Padre só na Quaresma', 'contadora', 'vila_1720', 'local', 'm_cruzeiro', 1, 100, 50,
   'O Riachão já foi um sítio sem igreja e sem padre. Vá até o cruzeiro e pense em como era rezar assim.',
   'Vá até o cruzeiro da igreja', 'É a cruz branca perto do sino.',
   'No começo dos anos 1700 o padre só vinha na desobriga, quase sempre na Quaresma. A igreja do Sagrado Coração veio depois, talvez em 1810.',
   ('HIST', 7, 'desobriga')),
 M('escola_1832', 'A primeira escola', 'contadora', 'desobriga', 'local', 'm_escola', 1, 100, 50,
   'Você sabe quando o Riachão ganhou escola? A resposta está numa placa na rua de cima da praça.',
   'Ache a placa de 1832', 'Procure perto do mercadinho.',
   'Em 1832 o povoado conquistou uma cadeira escolar para meninos. Seis anos depois virou freguesia.',
   ('HIST', 11, '1832')),
 M('limites', 'Do Brejo ao Umbuzeiro', 'contadora', 'escola_1832', 'local', 'ruinas_brejo', 1, 120, 60,
   'A freguesia do Riachão tinha limite marcado. Um dos marcos era o Arraial do Brejo. Volte às ruínas.',
   'Volte às ruínas do Brejo', 'Ficam na estrada de entrada da vila.',
   'A freguesia ia do Arraial do Brejo até a Fazenda do Umbuzeiro. Nas ruínas ainda tem pedra da igreja do antigo arraial.',
   ('HIST', 12, 'Umbuzeiro')),
 M('tres_mil', 'Três mil e quatrocentos', 'contadora', 'limites', 'local', 'm_cemiterio', 1, 120, 60,
   'Um historiador contou a gente do distrito há mais de cem anos. Vá até a placa perto do cemitério.',
   'Ache a placa perto do cemitério', 'Siga a rua do cemitério.',
   'Segundo Afonso Costa, o distrito tinha 3.420 moradores, mais de cem casas, igreja matriz, cemitério e um barracão para a feira.',
   ('HIST', 14, '3.420')),
 M('futurosa', 'A futurosa vila', 'contadora', 'tres_mil', 'radio', 'comunitaria', 1, 60, 30,
   'Notícia antiga também se ouve no rádio. Ligue a Rádio Comunitária e escute os avisos da vila.',
   'Ouça a Rádio Comunitária', 'Abra o rádio no menu.',
   'Em 1942 o jornal O Lidador chamou o lugar de "futurosa vila de Riachão (Serra Azul)". Já se esperava muito daqui.',
   ('HIST', 19, 'futurosa')),
 M('nome_paroquia', 'O nome que ficou', 'contadora', 'futurosa', 'local', 'igreja', 1, 100, 50,
   'A vila trocou de nome três vezes. Mas teve um nome que não mudou. Vá até a igreja e descubra.',
   'Vá até a frente da Igreja Matriz', 'Fica no meio da praça.',
   'Em 1952 Afonso Costa escreveu que só a paróquia guardava o nome antigo: Sagrado Coração de Jesus.',
   ('HIST', 20, '1952')),
 M('laudo', 'Medir a vila', 'contadora', 'nome_paroquia', 'local', 'm_laudo', 1, 120, 60,
   'As casas antigas da praça são protegidas. Um laudo técnico pediu uma coisa diferente. Ache a placa do laudo.',
   'Ache a placa do laudo', 'Fica do lado da praça.',
   'O Laudo 07/2024 do NUDEPHAC recomendou medir o relevo de toda a vila, para ver o efeito dos desníveis entre as casas na paisagem.',
   ('HIST', 31, 'NUDEPHAC')),
 # ---- Trilha 2: povos da terra (Raizeira e Seu Guardião)
 M('povos_da_serra', 'Seis povos', 'raizeira', 'raizeira', 'local', 'm_povos', 1, 120, 60,
   'Antes da vila, esta terra tinha dono. E não era um povo só. Vá até a placa no caminho do Timbó.',
   'Ache a placa dos povos da serra', 'Fica no caminho do Timbó.',
   'Payayá, Sapoiá, Topins, Maracás, Moritises e Anaiós viviam no Sertão das Jacobinas. Itaitu é nome tupi.',
   ('HIST', 4, 'Sapoi')),
 M('cinzas', 'Fogo que não destrói', 'guardiao', 'guardiao', 'local', 'm_clareira', 1, 120, 60,
   'Os povos antigos também usavam fogo. A diferença era o cuidado. Vá até a clareira na trilha.',
   'Vá até a clareira', 'Fica na trilha, depois do campo.',
   'Os indígenas abriam clareiras que voltavam a ser mata, e as cinzas das fogueiras adubavam o chão. Queimar a serra inteira é outra coisa.',
   ('GEO', 17, 'cinzas')),
 M('solidariedade', 'Trabalho e amizade', 'raizeira', 'povos_da_serra', 'local', 'timbo', 1, 140, 70,
   'Indígenas e africanos trabalharam juntos, à força, nas minas e no gado. Volte ao Timbó para ouvir essa história.',
   'Volte ao Timbó', 'Siga o caminho para o leste.',
   'Desse trabalho forçado nasceram laços de solidariedade. O rio Timbó é afluente do Itapicuru-mirim, e o Timbó dá nome a dois quilombos.',
   ('HIST', 5, 'solidariedade')),
 M('caruru', 'Caruru de sete meninos', 'raizeira', 'solidariedade', 'local', 'm_caruru', 1, 120, 60,
   'Em setembro tem caruru! Vá até a placa perto do Timbó e conheça essa tradição.',
   'Ache a placa do caruru', 'Fica perto do Timbó.',
   'No dia 27 de setembro, festa de São Cosme e São Damião, o caruru de sete meninos é servido em promessa e homenageia também os Ibejis.',
   ('HIST', 38, 'sete meninos')),
 M('benzedeira', 'Reza e raminho', 'raizeira', 'caruru', 'local', 'm_rezadeira', 1, 100, 50,
   'Tem saber que passa de avó para neta. Vá até a casa da benzedeira, aqui perto do meu quintal.',
   'Vá até a placa da benzedeira', 'É aqui do lado.',
   'Rezadeiras usam oração, sopro e raminhos de arruda ou espada-de-são-jorge. É um saber respeitado da vila. Doença séria é com o posto de saúde.',
   ('HIST', 37, 'arruda')),
 M('flores_setembro', 'A serra floresce', 'raizeira', 'benzedeira', 'local', 'm_flores', 1, 100, 50,
   'Sabe quando a vila fica mais bonita? Vá até a placa das flores no meu quintal.',
   'Ache a placa das flores', 'Fica no quintal.',
   'Depois da seca, lá por meados de setembro, a chuva volta e as flores desabrocham nos quintais e na serra.',
   ('HIST', 43, 'setembro')),
 # ---- Trilha 3: o caminho das águas (Pesquisador e Guia)
 M('bahia_bebe', 'Um pedaço da Bahia', 'pesquisador', 'castelo_dagua', 'local', 'm_fonte', 1, 140, 70,
   'Já sabe que 51 cidades bebem desta água. Tem um número ainda maior. Vá até a placa perto da nascente.',
   'Ache a placa perto da nascente', 'Fica rio acima.',
   '7,57% da população da Bahia bebe, direta ou indiretamente, a água que desce das Serras de Jacobina até o mar.',
   ('GEO', 16, '7,57')),
 M('dois_rios', 'Dois rios, uma bacia', 'guia', 'agua_escura', 'local', 'm_cafundo,m_marinheira', 2, 160, 80,
   'Dois rios fazem cachoeira aqui. Ache as placas do Cafundó e da Marinheira, na descida da cachoeira.',
   'Ache as placas dos dois rios', 'Uma perto da ponte, outra rio abaixo.',
   'Os rios Cafundó e Marinheira vêm da Bacia do Salitre. Parte do distrito fica na Bacia do Itapicuru.',
   ('HIST', 43, 'Cafund')),
 M('sonhos', 'Rumo aos Sonhos', 'guia', 'dois_rios', 'local', 'm_sonhos', 1, 140, 70,
   'Tem cachoeira com nome de sonho. Siga a trilha depois da cachoeira grande e ache a placa.',
   'Ache a placa da Cachoeira dos Sonhos', 'Fica no fim da trilha.',
   'Véu de Noiva, Cachoeira dos Sonhos e Piancó estão entre as quedas que deram fama a Itaitu.',
   ('GEO', 16, 'Sonhos')),
 M('pianco', 'O Piancó', 'guia', 'sonhos', 'local', 'm_pianco', 1, 140, 70,
   'Falta mais uma da lista: o Piancó. A placa fica na trilha entre a ponte e a cachoeira.',
   'Ache a placa do Piancó', 'Fica perto da ponte.',
   'As nascentes destas serras se espalham por quase 200 km, acima dos 1.000 m. Água filtrada na pedra vira cachoeira.',
   ('GEO', 16, '200')),
 M('crista', 'A serra de 200 km', 'pesquisador', 'bahia_bebe', 'local', 'm_crista', 1, 140, 70,
   'Do alto dá para ver como a serra é comprida. Suba até a crista, perto do mirante.',
   'Suba até a crista da serra', 'Fica perto do mirante.',
   'A Serra de Jacobina tem mais de 200 km e cristas de até 1.200 m, separadas por vales fundos.',
   ('GEO', 15, '1.200')),
 M('rapel', 'Aventura com segurança', 'guia', 'pianco', 'local', 'cachoeira', 1, 120, 60,
   'Tem gente que desce a cachoeira de corda. Volte à cachoeira e veja de onde eles descem.',
   'Volte à cachoeira', 'Siga a trilha.',
   'Itaitu faz parte do Circuito Chapada Norte: rapel na Véu de Noiva, trilha, bicicleta, cavalgada. Aventura é sempre com guia e equipamento.',
   ('HIST', 28, 'Chapada Norte')),
 # ---- Trilha 4: a pedra conta (Pesquisador)
 M('craton', 'O chão mais antigo', 'pesquisador', 'pedra_antiga', 'local', 'm_craton', 1, 140, 70,
   'O paredão é velho. Mas o chão debaixo dele é parte de algo maior. Ache a placa perto do paredão.',
   'Ache a placa do cráton', 'Fica no alto, perto do paredão.',
   'A serra fica no Cráton do São Francisco, um dos pedaços de continente mais antigos e firmes do Brasil.',
   ('GEO', 3, 'Cr.ton')),
 M('cinco_formacoes', 'A serra em cinco capítulos', 'pesquisador', 'craton', 'local',
   'm_f_corrego,m_f_rio_ouro,m_f_cruz,m_f_meio,m_f_paciencia', 5, 250, 120,
   'A pedra da serra tem cinco camadas com nome. Suba a trilha e leia as cinco placas.',
   'Leia as 5 placas da pedra', 'Elas ficam na subida da trilha.',
   'O Grupo Jacobina tem cinco formações: Serra do Córrego, Rio do Ouro, Cruz das Almas, Serra do Meio e Serra da Paciência.',
   ('GEO', 4, 'Paci.ncia')),
 M('devoniano', 'A floresta de 400 milhões', 'pesquisador', 'cinco_formacoes', 'local', 'm_devoniano', 1, 140, 70,
   'Antes de qualquer bicho de pelo, já tinha árvore aqui. Vá até a placa na mata da serra.',
   'Ache a placa da floresta antiga', 'Fica na mata da encosta.',
   'No Devoniano, entre 416 e 359 milhões de anos atrás, as encostas tinham árvores de 20 m, como a Archaeopteris, de até 8 m.',
   ('GEO', 10, 'Archaeopteris')),
 M('savana', 'Quando aqui era savana', 'pesquisador', 'devoniano', 'local', 'm_savana', 1, 140, 70,
   'A preguiça gigante não vivia na mata. Ache a placa da savana, na caatinga, e veja onde ela comia.',
   'Ache a placa da savana', 'Fica na caatinga.',
   'Há 20 mil anos o clima era mais seco: aqui era savana e cerrado, a casa da megafauna. Mata fechada só nos vales úmidos.',
   ('GEO', 12, 'savana')),
 M('refugio', 'A serra-abrigo', 'pesquisador', 'savana', 'painel', 'toque:mata,ano:1985', 2, 160, 80,
   'Quero ver a mata da serra no mapa de verdade. No Painel ambiental, escolha 1985 e toque numa mata.',
   'No Painel: ano 1985 e toque na mata', 'Abra o Menu e o Painel ambiental.',
   'Nas glaciações dos últimos 2,6 milhões de anos, as serras de Jacobina foram abrigo para plantas e bichos da Mata Atlântica.',
   ('GEO', 14, '2,6 milh')),
 # ---- Trilha 5: vida na serra
 M('nove_mil', 'Nove mil plantas', 'guardiao', 'recuperacao', 'local', 'campo_rupestre', 1, 140, 70,
   'O campo de pedra parece pobre, mas é um tesouro. Volte ao campo rupestre e olhe com calma.',
   'Volte ao campo rupestre', 'Fica no alto da serra.',
   'Os campos rupestres têm umas 9.000 espécies de plantas, quase um terço do Brasil, e 40% só existem neles.',
   ('GEO', 15, '9.000')),
 M('jardim_altitude', 'Jardim nas fendas', 'guardiao', 'nove_mil', 'local', 'm_coroa', 1, 120, 60,
   'Na pedra também tem jardim. Ache a placa do jardim de altitude, perto do campo rupestre.',
   'Ache o jardim de altitude', 'Fica entre as pedras do alto.',
   'Nas fendas das rochas crescem os "jardins de altitude", como a coroa-de-frade e a quaresmeira-da-serra.',
   ('HIST', 43, 'coroa-de-frade')),
 M('polinizadores', 'Quem carrega o pólen', 'brigadista', 'gaiola', 'local', 'm_polinizadores', 1, 140, 70,
   'Sem bicho pequeno, a flor não vira semente. Vá até a placa dos polinizadores, no alto da serra.',
   'Ache a placa dos polinizadores', 'Fica perto das sempre-vivas.',
   'O beija-flor Augastes scutatus e as abelhas Xylocopa abbreviata e Xylocopa truxali ligam muitas plantas da serra.',
   ('GEO', 16, 'Augastes')),
 M('borboletas', 'Três borboletinhas', 'mestre_fitas', 'danca_de_fitas', 'registro', 'Borboleta', 1, 100, 50,
   'Tinha uma cantiga de criança sobre borboleta. Fotografe uma borboleta que eu te conto.',
   'Fotografe uma borboleta', 'Elas voam perto das flores.',
   'Em dezembro as borboletas fazem um balé na vila. As crianças cantavam as três borboletinhas: verde-amarela, verde cor de cana e branca e cor-de-rosa.',
   ('HIST', 43, 'borboleta')),
 M('trilha_bichos', 'Casa de raposa', 'guia', 'tres_biomas', 'local', 'm_trilha_bichos', 1, 120, 60,
   'As trilhas da vila são casa de bicho. Ache a placa na trilha, depois do campo.',
   'Ache a placa da trilha dos bichos', 'Fica na trilha da serra.',
   'As trilhas são abrigo de raposas e macacos-prego. Mas a especulação imobiliária e a falta de fiscalização aumentam o desmatamento.',
   ('HIST', 43, 'macacos-prego')),
 M('taboca', 'Bambu da terra', 'dona_palha', 'feira_de_segunda', 'local', 'm_taboca', 1, 120, 60,
   'Meu artesanato começa no mato. Vá até a placa da taboca, na trilha.',
   'Ache a placa da taboca', 'Fica na trilha, onde a mata engrossa.',
   'O bambu-taboca, ou taquara, é nativo daqui e serve para artesanato e para construir casas.',
   ('HIST', 43, 'taboca')),
 # ---- Trilha 6: serra em perigo
 M('sem_subir', 'Sem para onde subir', 'brigadista', 'guardioes', 'local', 'm_topo', 1, 140, 70,
   'O calor também é um perigo para a serra. Suba até o topo, perto do mirante, e leia a placa.',
   'Suba até o topo da serra', 'Fica perto do mirante.',
   'Com o clima esquentando, as plantas e bichos do topo não têm para onde subir. Por isso o topo precisa de cuidado.',
   ('GEO', 18, 'para onde')),
 M('em_2070', 'O campo em 2070', 'brigadista', 'sem_subir', 'painel', 'toque:cerrado,toque:queimou', 2, 160, 80,
   'Quero ver no mapa real o que pode sumir. No Painel ambiental, toque num campo e num lugar que queimou.',
   'No Painel: toque em campo e onde queimou', 'Verde claro é campo e cerrado; laranja é fogo.',
   'Até 2070 os campos rupestres podem perder 82% da área, uns 68 mil km², por clima, mineração, pasto, poluição e cidade.',
   ('GEO', 19, '82%')),
 M('sem_parque', 'Nascente sem parque', 'guardiao', 'jardim_altitude', 'local', 'm_nascente_mata', 1, 140, 70,
   'Tem nascente que ninguém protege por lei. Vá até a placa perto da nascente do sul.',
   'Ache a placa da nascente sem parque', 'Fica perto da terceira nascente.',
   'Itaitu não tem unidade de conservação. Sem ela, fica mais difícil proteger a mata, os bichos e as nascentes.',
   ('HIST', 43, 'unidades de conserva')),
 M('especulacao', 'A vila que cresce', 'guardiao', 'sem_parque', 'painel', 'ano:2025,toque:virou_cidade', 2, 160, 80,
   'A vila cresce rápido. No Painel ambiental, veja 2025 e toque num lugar que virou cidade.',
   'No Painel: ano 2025 e toque onde virou cidade', 'Vermelho é cidade.',
   'A especulação imobiliária e a fiscalização fraca aumentam o desmatamento e estragam as nascentes. Crescer com cuidado é possível.',
   ('HIST', 43, 'especula')),
 # ---- Trilha 7: trabalho de antigamente (Seu Tropeiro, Vendedor, Vendedora)
 M('tropeiro', 'A carga do tropeiro', 'tropeiro', '', 'local', 'engenho', 1, 120, 60,
   'Eu levava a carga do engenho no lombo do burro. Vá até o engenho e veja o que saía de lá.',
   'Vá até o engenho', 'Fica no leste da vila.',
   'Saía rapadura, melaço, cachaça, beiju e brevidade. A rapadura ia para Mairi, Baixa Grande, Queimadas e Capim Grosso.',
   ('HIST', 35, 'brevidade')),
 M('cana_3m', 'Cana de três metros', 'tropeiro', 'tropeiro', 'local', 'm_canavial', 1, 120, 60,
   'Um dia a cana daqui foi parar no jornal. Vá até o canavial atrás do engenho.',
   'Vá até o canavial', 'Fica atrás do engenho.',
   'Em 1958 levaram ao jornal Vanguarda canas de três metros colhidas em Itaitu, como prova da terra fértil.',
   ('HIST', 21, 'tr.s metros')),
 M('roca', 'Da roça para a mesa', 'tropeiro', 'cana_3m', 'compra', 'banana,melaco,beiju', 2, 60, 30,
   'Roça boa dá de tudo. Compre 2 coisas da roça: banana, melaço ou beiju.',
   'Compre banana, melaço ou beiju', 'As vendedoras da praça têm.',
   'As roças plantavam cana, feijão, milho, arroz, mandioca, verdura e fruta. A banana era o destaque.',
   ('HIST', 22, 'banana')),
 M('taipa', 'Casa de barro', 'tropeiro', 'roca', 'local', 'm_taipa', 1, 120, 60,
   'Antes do tijolo era barro e madeira. Vá até a casa de taipa perto do engenho.',
   'Vá até a casa de taipa', 'Fica perto do engenho.',
   'As casas de taipa deram lugar à alvenaria. Carro de boi, moinho, gamela e tacho viraram trator ou enfeite.',
   ('HIST', 29, 'taipa')),
 M('fazenda', 'Gente de longe', 'vendedor', 'engenho', 'local', 'm_fazenda', 1, 140, 70,
   'A terra boa atraiu gente do mundo todo. Vá até a placa da Fazenda Medeiros, na estrada da vila.',
   'Ache a placa da Fazenda Medeiros', 'Fica na estrada de entrada.',
   'Japoneses, europeus e sul-africanos vieram pela terra fértil e trocaram saberes com a gente daqui. A casa da Fazenda Medeiros corre risco de cair.',
   ('HIST', 29, 'japoneses')),
 M('liga', 'Liga de melhoramentos', 'vendedora', 'feira', 'local', 'm_liga', 1, 100, 50,
   'Já teve até uma liga para melhorar o Riachão. Ache a placa perto do mercadinho.',
   'Ache a placa da Liga', 'Fica perto do mercadinho.',
   'No governo militar criaram uma "Liga de melhoramentos para o Riachão de Jacobina". Um curso apontou a vila para frutas e cana.',
   ('HIST', 24, 'Liga de melhoramentos')),
 M('estrada', 'A estrada da BR', 'vendedora', 'liga', 'dirigir', '', 40, 120, 60,
   'Me dá outra carona? Rode pela vila e pela estrada de entrada.',
   'Dirija pela vila', 'Pegue um carro ou a moto.',
   'A estrada de acesso fica a poucos quilômetros da BR-324 e passa pelas ruínas do Brejo e pela Fazenda Medeiros.',
   ('HIST', 33, 'BR 324')),
 # ---- Trilha 8: festa na praça (Mestre das Fitas, Dona da Palha, Torcedora)
 M('luz_1956', 'O motor de 26 cavalos', 'mestre_fitas', 'danca_de_fitas', 'local', 'm_motor', 1, 120, 60,
   'A primeira festa junina com luz foi uma beleza. Ache a placa da luz, perto da padaria.',
   'Ache a placa da luz de 1956', 'Fica perto da padaria.',
   'Em junho de 1956 chegou um motor de 26 cavalos, no lugar do de 15, para iluminar a vila inteira.',
   ('HIST', 20, '26 cavalos')),
 M('conjunto_tupi', 'Som de festa', 'mestre_fitas', 'luz_1956', 'radio', 'itaitu', 1, 60, 30,
   'Festa sem música não é festa. Ligue a Rádio Itaitu e escute um forró.',
   'Ouça a Rádio Itaitu', 'Abra o rádio no menu.',
   'Na festa junina de 1956 tocou o Conjunto Tupi, o grupo de música da vila.',
   ('HIST', 20, 'Tupi')),
 M('divino', 'Festa do Divino', 'mestre_fitas', 'conjunto_tupi', 'local', 'm_divino', 1, 120, 60,
   'Além de São Roque, tem outra festa grande. Ache a placa do Divino na praça.',
   'Ache a placa do Divino', 'Fica na praça.',
   'A festa do Divino Espírito Santo tem novena, procissão, leilão e a Marujada, e foi ganhando espaço na vila.',
   ('HIST', 39, 'Marujada')),
 M('natal', 'Doce de Natal', 'dona_palha', 'taboca', 'compra', 'rapadura', 1, 60, 30,
   'No Natal a praça ficava cheia de barraca de doce. Compre uma rapadura para lembrar.',
   'Compre uma rapadura', 'A vendedora da praça tem.',
   'No Natal a praça era rodeada de barracas de doce de rapadura e de leite de calda, e tinha concurso de Lapinhas.',
   ('HIST', 41, 'Lapinha')),
 M('botafogo', 'O time da vila', 'torcedora', '', 'local', 'm_campo', 1, 100, 50,
   'Você conhece o time da vila? Vá até a placa do Botafogo, aqui na quadra.',
   'Ache a placa do Botafogo', 'É aqui do lado.',
   'O Botafogo de Itaitu foi fundado em 12 de agosto de 1940 e joga até hoje. Com o Ipiranga, animava os domingos.',
   ('HIST', 41, 'Botafogo')),
 M('sao_roque', 'A festa de agosto', 'contadora', 'laudo', 'local', 'igreja,m_cruzeiro', 2, 400, 200,
   'Última página do Mapa da Memória. Vá à igreja e ao cruzeiro e ouça por que São Roque virou padroeiro.',
   'Vá à igreja e ao cruzeiro', 'Os dois ficam na praça.',
   'Nos anos 1920 a peste e a febre amarela seguiam o trem. O povo fez promessa a São Roque, que virou padroeiro. O Mapa está pronto, e o próximo capítulo é você.',
   ('HIST', 14, 'febre amarela')),
 # ---- Trilha 9: Itaitu de hoje (Torcedora, Vendedor, Dona da Palha)
 M('turismo_96', 'Quando o turismo chegou', 'torcedora', 'botafogo', 'local', 'm_acai', 1, 120, 60,
   'A vila mudou muito nos anos 90. Ache a placa da Associação e veja por quê.',
   'Ache a placa da Associação', 'Fica na rua da praça de baixo.',
   'Em 1996 o governo reconheceu o turismo da região. Nos anos 90 vinham turistas e os parentes que moravam em São Paulo.',
   ('HIST', 26, '1996')),
 M('parque_2004', 'Parque das Cachoeiras', 'torcedora', 'turismo_96', 'local', 'm_parque', 1, 120, 60,
   'Itaitu tem um apelido no roteiro turístico. Ache a placa perto da pousada.',
   'Ache a placa do Parque das Cachoeiras', 'Fica perto da pousada.',
   'Em 2004 as prefeituras de Miguel Calmon, Saúde e Jacobina, com o Governo da Bahia, criaram o roteiro Parque das Cachoeiras. Itaitu é o destaque.',
   ('HIST', 44, 'Miguel Calmon, Sa')),
 M('acai', 'Guia de verdade', 'vendedor', 'estoque', 'local', 'm_acai', 1, 120, 60,
   'Guia bom faz curso. Ache a placa da Associação da vila.',
   'Ache a placa da Associação', 'Fica na rua da praça de baixo.',
   'O turismo fez nascer associações como a ACAI e cursos de guias com apoio da ASPAFF-Chapada Norte.',
   ('HIST', 30, 'ACAI')),
 M('amuva', 'O Casarão', 'dona_palha', 'natal', 'local', 'm_casarao', 1, 120, 60,
   'Tem casa antiga que voltou a ser viva. Vá até o Casarão perto da praça.',
   'Vá até o Casarão', 'Fica na rua do restaurante.',
   'O Casarão Vila Itaitu foi restaurado em 2023. Ali, em 8 de março de 2023, nasceu a AMUVA, a Associação das Mulheres do Vale das Arapongas.',
   ('HIST', 32, '8 de mar')),
 M('quintal_sementes', 'Quintal das Sementes', 'dona_palha', 'amuva', 'compra', 'banana', 1, 60, 30,
   'No Casarão tem cozinha que faz comida de banana verde. Compre uma banana para ajudar.',
   'Compre uma banana', 'A vendedora da praça tem.',
   'A cozinha do Casarão faz biomassa de banana verde, e o projeto Quintal das Sementes ensina as crianças.',
   ('HIST', 32, 'Quintal das Sementes')),
]

# ---------------------------------------------------------------- posição livre (fora de rua, casa e laje) e altura do chão
A = np.load(D + '/v/auditoria_dados.npz', allow_pickle=True)
SG = 4; X0 = Z0 = -480.0
import ruas_comum as RC
OCUP = (A['M_RUA'] > 0) | (A['M_CASA'] > 0) | (A['M_LAJE'] > 0)
POS = A['pos']; CH = A['A']; TIPO = A['tipo']; CEN = POS.mean(1)
def _chao(x, z):
    return CH[int(np.clip((z + 480) / 2, 0, CH.shape[0] - 1)), int(np.clip((x + 480) / 2, 0, CH.shape[1] - 1))]

def livre(x, z, R=14.0, folga=1.2):
    """ponto livre mais perto: fora de rua, casa e laje, sem nada acima de 2 m (telhado, beiral, copa) e fora da rua de pedra"""
    n = int(2 * R * SG); ox, oz = x - R, z - R
    occ = np.zeros((n, n), bool)
    i0, j0 = int((oz - Z0) * SG), int((ox - X0) * SG)
    sub = OCUP[max(i0, 0):i0 + n, max(j0, 0):j0 + n]; occ[max(-i0, 0):max(-i0, 0) + sub.shape[0], max(-j0, 0):max(-j0, 0) + sub.shape[1]] = sub
    perto = np.where((np.abs(CEN[:, 0] - x) < R + 8) & (np.abs(CEN[:, 2] - z) < R + 8))[0]
    for k in perto:
        t = POS[k]
        if TIPO[k] != 15 and t[:, 1].max() - _chao(t[:, 0].mean(), t[:, 2].mean()) < 2.0: continue
        q = RC._pixels(t, ox, oz, SG, n, n)
        if q is not None: occ[q[0], q[1]] = True
        else:
            ii, jj = int((t[:, 2].mean() - oz) * SG), int((t[:, 0].mean() - ox) * SG)
            if 0 <= ii < n and 0 <= jj < n: occ[ii, jj] = True
    ok = distance_transform_edt(~occ) / SG >= folga
    if not ok.any(): return x, z
    ii, jj = np.nonzero(ok); c = n // 2; k = np.argmin((ii - c) ** 2 + (jj - c) ** 2)
    return round(ox + (jj[k] + .5) / SG, 2), round(oz + (ii[k] + .5) / SG, 2)

MAPA = lj(G + '/data/mapa.json')
def altura(arq, x, z):
    W, H = MAPA['celulas']; T = np.fromfile(arq, '<f4').reshape(H, W, 4)[..., 0]
    (x0, z0), p = MAPA['origem'], MAPA['passo']; i, j = (z - z0) / p, (x - x0) / p; a, b = int(i), int(j); u, v = i - a, j - b
    return round(float(T[a, b] * (1 - u) * (1 - v) + T[a + 1, b] * u * (1 - v) + T[a, b + 1] * (1 - u) * v + T[a + 1, b + 1] * u * v), 2)

def lugares(terreno):
    out = {}
    for k, (t, x, z, f) in LUG.items():
        x, z = livre(x, z); y = altura(terreno, x, z)
        px, pz = round(x + 1.2, 2), z
        out[k] = dict(t=t, x=x, y=y, z=z, f=f, raio=CHEGA.get(k, 4.5),
                      coisas=[dict(PL, x=px, z=pz, y=round(altura(terreno, px, pz) - .02, 3))])
    return out

def npcs_novos():
    return {k: dict(n, **dict(zip(('x', 'z'), livre(n['x'], n['z'])))) for k, n in NPCS.items()}

# ---------------------------------------------------------------- conferências antes de gravar
MS = lj(G + '/data/missoes.json')
ids_velhos = {m['id'] for m in MS} - {n['id'] for n in NOVAS}
ids = [n['id'] for n in NOVAS]
assert len(ids) == len(set(ids)), 'id repetido'
assert not (set(ids) & ids_velhos), 'id já existe nas missões antigas'
HIS = lj(G + '/data/historia.json'); LJ = lj(G + '/data/loja.json'); NP = lj(G + '/data/npcs.json')
pontos = set(HIS['lugares']) | set(LUG) | set(MAPA['pontos'])
donos = set(NP) | set(NPCS)
todas = ids_velhos | set(ids)
ANIMAIS = set(lj(G + '/data/animais.json'))
for m in NOVAS:
    assert m['dono'] in donos, (m['id'], m['dono'])
    assert m['requer'] == '' or m['requer'] in todas, (m['id'], m['requer'])
    if m['tipo'] == 'local':
        for p in m['alvo'].split(','): assert p in pontos, (m['id'], p)
        assert m['total'] == len(m['alvo'].split(',')), m['id']
    if m['tipo'] == 'compra':
        for p in m['alvo'].split(','): assert p in LJ or p in LOJA, (m['id'], p)
    if m['tipo'] == 'registro':
        for p in m['alvo'].split(','): assert p in ANIMAIS, (m['id'], p)
    for c, lim in (('oferta', 190), ('objetivo', 50), ('andamento', 60), ('fim', 240)):
        assert len(m[c]) <= lim, (m['id'], c, len(m[c]))

# ---------------------------------------------------------------- grava
MS = [m for m in MS if m['id'] not in set(ids)] + [{k: v for k, v in m.items() if not k.startswith('_')} for m in NOVAS]
gj(G + '/data/missoes.json', MS)
LJ.update(LOJA); gj(G + '/data/loja.json', LJ)
from PIL import Image, ImageDraw
for k, (fundo, forma) in dict(banana=('#fdf3c4', '#f2c230'), melaco=('#f3e3c4', '#7a3b12')).items():
    i = Image.new('RGB', (192, 192), fundo); d = ImageDraw.Draw(i)
    if k == 'banana': d.arc((30, 20, 170, 170), 100, 200, fill=forma, width=34); d.arc((30, 20, 170, 170), 100, 200, fill='#c99a1c', width=4)
    else: d.rounded_rectangle((62, 40, 130, 160), 16, fill=forma, outline='#4a2208', width=5); d.rectangle((80, 24, 112, 44), fill='#c9a46a')
    i.save(G + f'/textures/album/item_{k}.png')
for base, terreno in ((G, G + '/data/terreno.bin'), (ORIG, ORIG + '/data/terreno.bin')):
    if not os.path.exists(base + '/data/historia.json'): continue
    h = lj(base + '/data/historia.json'); h['lugares'].update(lugares(terreno)); gj(base + '/data/historia.json', h)
    n = lj(base + '/data/npcs.json'); n.update(npcs_novos()); gj(base + '/data/npcs.json', n)
print('missões novas', len(NOVAS), '| total', len(MS), '| lugares novos', len(LUG), '| NPCs novos', len(NPCS), '| itens', len(LOJA))
gj(D + '/v/provas_mapa_memoria.json', [dict(id=m['id'], doc=m['_prova'][0], pag=m['_prova'][1], trecho=m['_prova'][2], fim=m['fim']) for m in NOVAS])
