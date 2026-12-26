# Roteiro: O Mapa da Memória

Segundo arco de Caça às Cachoeiras, versão Vila 3D. São 54 missões novas sobre Itaitu, somadas às 39 que já existiam (93 no total).
Elas nascem de `guia/missoes_itaitu.py`. Edite as missões lá e rode o script de novo: ele troca cada missão pelo id, sem duplicar.

## A história

Depois que o jogador vira "Guardião da Serra", a Contadora de Histórias tem um plano: montar o **Mapa da Memória** de Itaitu, uma página para cada canto da vila.
Cada placa nova que o jogador encontra entra no mapa. Os outros moradores ajudam, cada um com o pedaço da história que conhece:
- a Raizeira e o Seu Guardião contam dos povos da terra;
- o Pesquisador e o Guia contam da água e da pedra;
- o Seu Tropeiro conta do trabalho de antigamente;
- o Mestre das Fitas e a Torcedora do Botafogo contam das festas.

O fio principal tem 10 missões e termina na **Festa de São Roque**, quando o mapa fica pronto e a Contadora diz: "o próximo capítulo é você".
As outras 8 trilhas são livres. O jogador faz na ordem que quiser, porque cada trilha só pede uma missão que ele já fez antes.

**Personagens novos** (inspirados no texto, sem retratar ninguém de verdade):
- Seu Tropeiro, perto do engenho;
- Torcedora do Botafogo, na quadra.

**Itens novos na loja:** banana e melaço.

## Regras que as missões seguem (pesquisa de gamificação)

Caderno NotebookLM `8e28bce0-708c-4f40-b0c9-999ac89c38ac`.
- Cada missão tem 4 partes: convite, objetivo, dica e fim. O fim traz **um** fato real.
- Os textos são curtos. Não há missão de buscar coisa sem motivo, nem missão que termina sozinha.
- Os tipos variam: lugar, foto de bicho, compra, Painel ambiental com dado real do MapBiomas, rádio e carro.
- Recompensa: 1 lugar dá 100 a 140 moedas; 2 lugares dão 160; 5 lugares dão 250. O final dá 400.

## Fontes e conferência

Todo fato vem de dois documentos da vila:
- **GEO**: "História Geoambiental de Itaitu";
- **HIST**: "Do Riachão a Itaitu: trilhas históricas de um lugar".

Cada missão guarda a página e o trecho procurado. A lista está em `guia/v/provas_mapa_memoria.json`. As 54 foram conferidas por busca no texto dos PDFs.
Dois fatos sugeridos pela IA do NotebookLM não estavam nos livros e ficaram de fora:
- quaresmeiras que florescem entre as cinzas e a Páscoa;
- os meses da festa do Divino.

**Antes de lançar**, a comunidade precisa revisar as missões de religião, de povos indígenas e quilombolas e de saberes tradicionais: Casa de Cultura/ASPAFF, AMUVA e as comunidades. São elas: desobriga, solidariedade, caruru, benzedeira, divino e sao_roque.

## 1. O Mapa da Memória

| # | Missão | Quem dá | Tipo | Onde / o quê | Fato no fim | Fonte |
|---|---|---|---|---|---|---|
| 1 | **O Mapa da Memória** (`mapa_memoria`) | Contadora | local | Vá até o Memorial da Vila | Primeira página! Em 1682 o primeiro arcebispo do Brasil mandou fundar a Freguesia de Santo Antônio de Jacobina, onde hoje é Campo Formoso. | HIST p.6 |
| 2 | **Carta do rei** (`vila_1720`) | Contadora | local | Ache a placa de 1720 | Em 5 de agosto de 1720, D. João V autorizou uma vila nos sertões das Jacobinas. Já havia fazendas, arraiais e duas missões indígenas. | HIST p.6 |
| 3 | **Padre só na Quaresma** (`desobriga`) | Contadora | local | Vá até o cruzeiro da igreja | No começo dos anos 1700 o padre só vinha na desobriga, quase sempre na Quaresma. A igreja do Sagrado Coração veio depois, talvez em 1810. | HIST p.7 |
| 4 | **A primeira escola** (`escola_1832`) | Contadora | local | Ache a placa de 1832 | Em 1832 o povoado conquistou uma cadeira escolar para meninos. Seis anos depois virou freguesia. | HIST p.11 |
| 5 | **Do Brejo ao Umbuzeiro** (`limites`) | Contadora | local | Volte às ruínas do Brejo | A freguesia ia do Arraial do Brejo até a Fazenda do Umbuzeiro. Nas ruínas ainda tem pedra da igreja do antigo arraial. | HIST p.12 |
| 6 | **Três mil e quatrocentos** (`tres_mil`) | Contadora | local | Ache a placa perto do cemitério | Segundo Afonso Costa, o distrito tinha 3.420 moradores, mais de cem casas, igreja matriz, cemitério e um barracão para a feira. | HIST p.14 |
| 7 | **A futurosa vila** (`futurosa`) | Contadora | radio | Ouça a Rádio Comunitária | Em 1942 o jornal O Lidador chamou o lugar de "futurosa vila de Riachão (Serra Azul)". Já se esperava muito daqui. | HIST p.19 |
| 8 | **O nome que ficou** (`nome_paroquia`) | Contadora | local | Vá até a frente da Igreja Matriz | Em 1952 Afonso Costa escreveu que só a paróquia guardava o nome antigo: Sagrado Coração de Jesus. | HIST p.20 |
| 9 | **Medir a vila** (`laudo`) | Contadora | local | Ache a placa do laudo | O Laudo 07/2024 do NUDEPHAC recomendou medir o relevo de toda a vila, para ver o efeito dos desníveis entre as casas na paisagem. | HIST p.31 |
| 10 | **A festa de agosto** (`sao_roque`) | Contadora | local | Vá à igreja e ao cruzeiro | Nos anos 1920 a peste e a febre amarela seguiam o trem. O povo fez promessa a São Roque, que virou padroeiro. O Mapa está pronto, e o próximo capítulo é você. | HIST p.14 |

## 2. Povos da terra

| # | Missão | Quem dá | Tipo | Onde / o quê | Fato no fim | Fonte |
|---|---|---|---|---|---|---|
| 1 | **Seis povos** (`povos_da_serra`) | Raizeira | local | Ache a placa dos povos da serra | Payayá, Sapoiá, Topins, Maracás, Moritises e Anaiós viviam no Sertão das Jacobinas. Itaitu é nome tupi. | HIST p.4 |
| 2 | **Fogo que não destrói** (`cinzas`) | Seu Guardião | local | Vá até a clareira | Os indígenas abriam clareiras que voltavam a ser mata, e as cinzas das fogueiras adubavam o chão. Queimar a serra inteira é outra coisa. | GEO p.17 |
| 3 | **Trabalho e amizade** (`solidariedade`) | Raizeira | local | Volte ao Timbó | Desse trabalho forçado nasceram laços de solidariedade. O rio Timbó é afluente do Itapicuru-mirim, e o Timbó dá nome a dois quilombos. | HIST p.5 |
| 4 | **Caruru de sete meninos** (`caruru`) | Raizeira | local | Ache a placa do caruru | No dia 27 de setembro, festa de São Cosme e São Damião, o caruru de sete meninos é servido em promessa e homenageia também os Ibejis. | HIST p.38 |
| 5 | **Reza e raminho** (`benzedeira`) | Raizeira | local | Vá até a placa da benzedeira | Rezadeiras usam oração, sopro e raminhos de arruda ou espada-de-são-jorge. É um saber respeitado da vila. Doença séria é com o posto de saúde. | HIST p.37 |
| 6 | **A serra floresce** (`flores_setembro`) | Raizeira | local | Ache a placa das flores | Depois da seca, lá por meados de setembro, a chuva volta e as flores desabrocham nos quintais e na serra. | HIST p.43 |

## 3. O caminho das águas

| # | Missão | Quem dá | Tipo | Onde / o quê | Fato no fim | Fonte |
|---|---|---|---|---|---|---|
| 1 | **Um pedaço da Bahia** (`bahia_bebe`) | Pesquisador | local | Ache a placa perto da nascente | 7,57% da população da Bahia bebe, direta ou indiretamente, a água que desce das Serras de Jacobina até o mar. | GEO p.16 |
| 2 | **Dois rios, uma bacia** (`dois_rios`) | Guia | local | Ache as placas dos dois rios | Os rios Cafundó e Marinheira vêm da Bacia do Salitre. Parte do distrito fica na Bacia do Itapicuru. | HIST p.43 |
| 3 | **Rumo aos Sonhos** (`sonhos`) | Guia | local | Ache a placa da Cachoeira dos Sonhos | Véu de Noiva, Cachoeira dos Sonhos e Piancó estão entre as quedas que deram fama a Itaitu. | GEO p.16 |
| 4 | **O Piancó** (`pianco`) | Guia | local | Ache a placa do Piancó | As nascentes destas serras se espalham por quase 200 km, acima dos 1.000 m. Água filtrada na pedra vira cachoeira. | GEO p.16 |
| 5 | **A serra de 200 km** (`crista`) | Pesquisador | local | Suba até a crista da serra | A Serra de Jacobina tem mais de 200 km e cristas de até 1.200 m, separadas por vales fundos. | GEO p.15 |
| 6 | **Aventura com segurança** (`rapel`) | Guia | local | Volte à cachoeira | Itaitu faz parte do Circuito Chapada Norte: rapel na Véu de Noiva, trilha, bicicleta, cavalgada. Aventura é sempre com guia e equipamento. | HIST p.28 |

## 4. A pedra conta

| # | Missão | Quem dá | Tipo | Onde / o quê | Fato no fim | Fonte |
|---|---|---|---|---|---|---|
| 1 | **O chão mais antigo** (`craton`) | Pesquisador | local | Ache a placa do cráton | A serra fica no Cráton do São Francisco, um dos pedaços de continente mais antigos e firmes do Brasil. | GEO p.3 |
| 2 | **A serra em cinco capítulos** (`cinco_formacoes`) | Pesquisador | local | Leia as 5 placas da pedra | O Grupo Jacobina tem cinco formações: Serra do Córrego, Rio do Ouro, Cruz das Almas, Serra do Meio e Serra da Paciência. | GEO p.4 |
| 3 | **A floresta de 400 milhões** (`devoniano`) | Pesquisador | local | Ache a placa da floresta antiga | No Devoniano, entre 416 e 359 milhões de anos atrás, as encostas tinham árvores de 20 m, como a Archaeopteris, de até 8 m. | GEO p.10 |
| 4 | **Quando aqui era savana** (`savana`) | Pesquisador | local | Ache a placa da savana | Há 20 mil anos o clima era mais seco: aqui era savana e cerrado, a casa da megafauna. Mata fechada só nos vales úmidos. | GEO p.12 |
| 5 | **A serra-abrigo** (`refugio`) | Pesquisador | painel | No Painel: ano 1985 e toque na mata | Nas glaciações dos últimos 2,6 milhões de anos, as serras de Jacobina foram abrigo para plantas e bichos da Mata Atlântica. | GEO p.14 |

## 5. Vida na serra

| # | Missão | Quem dá | Tipo | Onde / o quê | Fato no fim | Fonte |
|---|---|---|---|---|---|---|
| 1 | **Nove mil plantas** (`nove_mil`) | Seu Guardião | local | Volte ao campo rupestre | Os campos rupestres têm umas 9.000 espécies de plantas, quase um terço do Brasil, e 40% só existem neles. | GEO p.15 |
| 2 | **Jardim nas fendas** (`jardim_altitude`) | Seu Guardião | local | Ache o jardim de altitude | Nas fendas das rochas crescem os "jardins de altitude", como a coroa-de-frade e a quaresmeira-da-serra. | HIST p.43 |
| 3 | **Quem carrega o pólen** (`polinizadores`) | Brigadista | local | Ache a placa dos polinizadores | O beija-flor Augastes scutatus e as abelhas Xylocopa abbreviata e Xylocopa truxali ligam muitas plantas da serra. | GEO p.16 |
| 4 | **Três borboletinhas** (`borboletas`) | Mestre das Fitas | registro | Fotografe uma borboleta | Em dezembro as borboletas fazem um balé na vila. As crianças cantavam as três borboletinhas: verde-amarela, verde cor de cana e branca e cor-de-rosa. | HIST p.43 |
| 5 | **Casa de raposa** (`trilha_bichos`) | Guia | local | Ache a placa da trilha dos bichos | As trilhas são abrigo de raposas e macacos-prego. Mas a especulação imobiliária e a falta de fiscalização aumentam o desmatamento. | HIST p.43 |
| 6 | **Bambu da terra** (`taboca`) | Dona da Palha | local | Ache a placa da taboca | O bambu-taboca, ou taquara, é nativo daqui e serve para artesanato e para construir casas. | HIST p.43 |

## 6. Serra em perigo

| # | Missão | Quem dá | Tipo | Onde / o quê | Fato no fim | Fonte |
|---|---|---|---|---|---|---|
| 1 | **Sem para onde subir** (`sem_subir`) | Brigadista | local | Suba até o topo da serra | Com o clima esquentando, as plantas e bichos do topo não têm para onde subir. Por isso o topo precisa de cuidado. | GEO p.18 |
| 2 | **O campo em 2070** (`em_2070`) | Brigadista | painel | No Painel: toque em campo e onde queimou | Até 2070 os campos rupestres podem perder 82% da área, uns 68 mil km², por clima, mineração, pasto, poluição e cidade. | GEO p.19 |
| 3 | **Nascente sem parque** (`sem_parque`) | Seu Guardião | local | Ache a placa da nascente sem parque | Itaitu não tem unidade de conservação. Sem ela, fica mais difícil proteger a mata, os bichos e as nascentes. | HIST p.43 |
| 4 | **A vila que cresce** (`especulacao`) | Seu Guardião | painel | No Painel: ano 2025 e toque onde virou cidade | A especulação imobiliária e a fiscalização fraca aumentam o desmatamento e estragam as nascentes. Crescer com cuidado é possível. | HIST p.43 |

## 7. Trabalho de antigamente

| # | Missão | Quem dá | Tipo | Onde / o quê | Fato no fim | Fonte |
|---|---|---|---|---|---|---|
| 1 | **A carga do tropeiro** (`tropeiro`) | Seu Tropeiro | local | Vá até o engenho | Saía rapadura, melaço, cachaça, beiju e brevidade. A rapadura ia para Mairi, Baixa Grande, Queimadas e Capim Grosso. | HIST p.35 |
| 2 | **Cana de três metros** (`cana_3m`) | Seu Tropeiro | local | Vá até o canavial | Em 1958 levaram ao jornal Vanguarda canas de três metros colhidas em Itaitu, como prova da terra fértil. | HIST p.21 |
| 3 | **Da roça para a mesa** (`roca`) | Seu Tropeiro | compra | Compre banana, melaço ou beiju | As roças plantavam cana, feijão, milho, arroz, mandioca, verdura e fruta. A banana era o destaque. | HIST p.22 |
| 4 | **Casa de barro** (`taipa`) | Seu Tropeiro | local | Vá até a casa de taipa | As casas de taipa deram lugar à alvenaria. Carro de boi, moinho, gamela e tacho viraram trator ou enfeite. | HIST p.29 |
| 5 | **Gente de longe** (`fazenda`) | Vendedor | local | Ache a placa da Fazenda Medeiros | Japoneses, europeus e sul-africanos vieram pela terra fértil e trocaram saberes com a gente daqui. A casa da Fazenda Medeiros corre risco de cair. | HIST p.29 |
| 6 | **Liga de melhoramentos** (`liga`) | Vendedora | local | Ache a placa da Liga | No governo militar criaram uma "Liga de melhoramentos para o Riachão de Jacobina". Um curso apontou a vila para frutas e cana. | HIST p.24 |
| 7 | **A estrada da BR** (`estrada`) | Vendedora | dirigir | Dirija pela vila | A estrada de acesso fica a poucos quilômetros da BR-324 e passa pelas ruínas do Brejo e pela Fazenda Medeiros. | HIST p.33 |

## 8. Festa na praça

| # | Missão | Quem dá | Tipo | Onde / o quê | Fato no fim | Fonte |
|---|---|---|---|---|---|---|
| 1 | **O motor de 26 cavalos** (`luz_1956`) | Mestre das Fitas | local | Ache a placa da luz de 1956 | Em junho de 1956 chegou um motor de 26 cavalos, no lugar do de 15, para iluminar a vila inteira. | HIST p.20 |
| 2 | **Som de festa** (`conjunto_tupi`) | Mestre das Fitas | radio | Ouça a Rádio Itaitu | Na festa junina de 1956 tocou o Conjunto Tupi, o grupo de música da vila. | HIST p.20 |
| 3 | **Festa do Divino** (`divino`) | Mestre das Fitas | local | Ache a placa do Divino | A festa do Divino Espírito Santo tem novena, procissão, leilão e a Marujada, e foi ganhando espaço na vila. | HIST p.39 |
| 4 | **Doce de Natal** (`natal`) | Dona da Palha | compra | Compre uma rapadura | No Natal a praça era rodeada de barracas de doce de rapadura e de leite de calda, e tinha concurso de Lapinhas. | HIST p.41 |
| 5 | **O time da vila** (`botafogo`) | Torcedora | local | Ache a placa do Botafogo | O Botafogo de Itaitu foi fundado em 12 de agosto de 1940 e joga até hoje. Com o Ipiranga, animava os domingos. | HIST p.41 |

## 9. Itaitu de hoje

| # | Missão | Quem dá | Tipo | Onde / o quê | Fato no fim | Fonte |
|---|---|---|---|---|---|---|
| 1 | **Quando o turismo chegou** (`turismo_96`) | Torcedora | local | Ache a placa da Associação | Em 1996 o governo reconheceu o turismo da região. Nos anos 90 vinham turistas e os parentes que moravam em São Paulo. | HIST p.26 |
| 2 | **Parque das Cachoeiras** (`parque_2004`) | Torcedora | local | Ache a placa do Parque das Cachoeiras | Em 2004 as prefeituras de Miguel Calmon, Saúde e Jacobina, com o Governo da Bahia, criaram o roteiro Parque das Cachoeiras. Itaitu é o destaque. | HIST p.44 |
| 3 | **Guia de verdade** (`acai`) | Vendedor | local | Ache a placa da Associação | O turismo fez nascer associações como a ACAI e cursos de guias com apoio da ASPAFF-Chapada Norte. | HIST p.30 |
| 4 | **O Casarão** (`amuva`) | Dona da Palha | local | Vá até o Casarão | O Casarão Vila Itaitu foi restaurado em 2023. Ali, em 8 de março de 2023, nasceu a AMUVA, a Associação das Mulheres do Vale das Arapongas. | HIST p.32 |
| 5 | **Quintal das Sementes** (`quintal_sementes`) | Dona da Palha | compra | Compre uma banana | A cozinha do Casarão faz biomassa de banana verde, e o projeto Quintal das Sementes ensina as crianças. | HIST p.32 |

