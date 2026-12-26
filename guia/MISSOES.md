# Missões do Caça às Cachoeiras (mapa novo)

Gerado em 25/12/2026 a partir de `Jogo_Godot/data/missoes.json` (script: `guia/rel_missoes.js`).

## Como funciona

- Cada missão tem um **dono** (o NPC que oferece), um **tipo**, um **alvo**, um **total** a cumprir e o prêmio em **moedas** e **XP**.
- **Ligação:** o campo `requer` diz qual missão precisa estar concluída antes. O NPC oferece a primeira missão dele que está "nova" e cujo `requer` já foi concluído (`oferta_de` em `scripts/core/jogo.gd`). Por isso a ordem das missões no arquivo importa: dentro do mesmo NPC, a de cima sai primeiro.
- Estados: nova → ativa (aceitou) → concluida. O que o jogador já fez antes de aceitar conta (fotos, lixo, rádio ligado).
- Ao concluir: soma as moedas e o XP. Cada **100 XP = 1 nível**; ao subir de nível a vida e a mana enchem.
- Ganhos fora das missões: fotografar espécie nova +10 moedas e +10 XP; a cada 5 espécies no álbum +25 moedas; catar um lixo +5 moedas.
- Tipos e como contam:
  - `local`: chegar perto de cada ponto do alvo (vírgula separa vários). Pontos vêm de `historia.json` (lugares) ou de `mapa.json` (pontos: nascente, cachoeira, mirante, ponte, vila). Raio padrão 4,5 m.
  - `painel`: tocar no ano ou na camada certa do Painel Ambiental (ex.: `ano:2012`, `toque:queimou`).
  - `compra`: comprar na loja (alvo vazio = qualquer item).
  - `coleta`: catar lixo. `registro`: fotografar espécies (alvo vazio = qualquer). `chefe`: vencer o chefe. `radio`: ligar a rádio da estação. `dirigir`: segundos dirigindo.

## Números

- **93 missões**, 12 NPCs.
- Por tipo: ir a lugar 62, Painel Ambiental 8, comprar 6, catar lixo 5, fotografar bicho 4, vencer chefe 3, ouvir rádio 3, dirigir 2.
- Prêmio total: **15.070 moedas** e **7.400 XP** (≈ nível 75 só com missões).
- Missões livres (sem `requer`): 10. Maior cadeia: 12 missões em sequência.

## Missões por NPC (na ordem em que aparecem)

### Pesquisador (`pesquisador`) — 19 missões, 4130 moedas, 2010 XP

| # | id | Título | Tipo | Alvo | Total | Moedas | XP | Precisa antes | Libera |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `nascente` | O mistério da nascente | ir a lugar | nascente | 1 | 150 | 50 | — | `bichos`, `compras` (Vendedor da trilha), `castelo_dagua`, `observadores` (Guia da trilha) |
| 2 | `bichos` | Amigos da serra | fotografar bicho | qualquer | 5 | 200 | 80 | `nascente` | `javali`, `tres_biomas` (Guia da trilha), `nascentes` |
| 3 | `javali` | Chefão: Javali-rei | vencer chefe | javali | 4 | 300 | 160 | `bichos` | `catalogo` |
| 4 | `catalogo` | Catálogo da serra | fotografar bicho | qualquer | 12 | 300 | 150 | `javali` | `tatu_bola`, `ciencia` |
| 5 | `castelo_dagua` | Água para 1,3 milhão | ir a lugar | nascente, nascente_2, nascente_3 | 3 | 220 | 100 | `nascente` | `esgoto`, `bahia_bebe` |
| 6 | `esgoto` | Onde vai o esgoto? | catar lixo | lixo | 8 | 150 | 80 | `castelo_dagua` | — |
| 7 | `sempre_vivas` | Jardim de pedra | ir a lugar | sempre_viva_1, sempre_viva_2, sempre_viva_3, sempre_viva_4 | 4 | 200 | 100 | `tres_biomas` (Guia da trilha) | — |
| 8 | `tatu_bola` | Bichos da caatinga | fotografar bicho | Tatu, Veado_Catingueiro, Raposa_do_Campo, Lagarto | 4 | 200 | 100 | `catalogo` | — |
| 9 | `pedra_antiga` | Mais velha que o oxigênio | ir a lugar | paredao | 1 | 250 | 120 | `ouro` (Guia da trilha) | `megafauna`, `craton` |
| 10 | `megafauna` | A preguiça do tamanho de um elefante | ir a lugar | gruta | 1 | 500 | 250 | `pedra_antiga` | — |
| 11 | `nascentes` | Proteção das Nascentes | Painel Ambiental | toque:nascente, ano:1985 | 2 | 250 | 120 | `bichos` | — |
| 12 | `ciencia` | Ciência Cidadã | Painel Ambiental | toque:mata, toque:cerrado, toque:cidade, toque:queimou | 4 | 300 | 150 | `catalogo` | — |
| 13 | `bahia_bebe` | Um pedaço da Bahia | ir a lugar | m_fonte | 1 | 140 | 70 | `castelo_dagua` | `crista` |
| 14 | `crista` | A serra de 200 km | ir a lugar | m_crista | 1 | 140 | 70 | `bahia_bebe` | — |
| 15 | `craton` | O chão mais antigo | ir a lugar | m_craton | 1 | 140 | 70 | `pedra_antiga` | `cinco_formacoes` |
| 16 | `cinco_formacoes` | A serra em cinco capítulos | ir a lugar | m_f_corrego, m_f_rio_ouro, m_f_cruz, m_f_meio, m_f_paciencia | 5 | 250 | 120 | `craton` | `devoniano` |
| 17 | `devoniano` | A floresta de 400 milhões | ir a lugar | m_devoniano | 1 | 140 | 70 | `cinco_formacoes` | `savana` |
| 18 | `savana` | Quando aqui era savana | ir a lugar | m_savana | 1 | 140 | 70 | `devoniano` | `refugio` |
| 19 | `refugio` | A serra-abrigo | Painel Ambiental | toque:mata, ano:1985 | 2 | 160 | 80 | `savana` | — |

### Brigadista (`brigadista`) — 9 missões, 2090 moedas, 1000 XP

| # | id | Título | Tipo | Alvo | Total | Moedas | XP | Precisa antes | Libera |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `lixo` | Trilha limpa | catar lixo | lixo | 6 | 180 | 60 | — | `mirante` |
| 2 | `mirante` | Olho de brigadista | ir a lugar | mirante | 1 | 150 | 60 | `lixo` | `fogo`, `gaiola` |
| 3 | `fogo` | Chefão: Fogo da Serra | vencer chefe | fogo | 5 | 500 | 250 | `mirante` | `mutirao`, `guardiao` (Seu Guardião), `guardioes` |
| 4 | `mutirao` | Mutirão na floresta | catar lixo | lixo | 25 | 400 | 200 | `fogo` | — |
| 5 | `gaiola` | Passarinho é no céu | ir a lugar | gaiola | 1 | 120 | 60 | `mirante` | `polinizadores` |
| 6 | `guardioes` | Guardiões da Floresta | Painel Ambiental | ano:2012, toque:queimou | 2 | 300 | 150 | `fogo` | `sem_subir` |
| 7 | `polinizadores` | Quem carrega o pólen | ir a lugar | m_polinizadores | 1 | 140 | 70 | `gaiola` | — |
| 8 | `sem_subir` | Sem para onde subir | ir a lugar | m_topo | 1 | 140 | 70 | `guardioes` | `em_2070` |
| 9 | `em_2070` | O campo em 2070 | Painel Ambiental | toque:cerrado, toque:queimou | 2 | 160 | 80 | `sem_subir` | — |

### Guia da trilha (`guia`) — 12 missões, 2100 moedas, 1040 XP

| # | id | Título | Tipo | Alvo | Total | Moedas | XP | Precisa antes | Libera |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `cachoeira` | Caça à cachoeira | ir a lugar | cachoeira | 1 | 250 | 100 | — | `escorpiao`, `agua_escura` |
| 2 | `escorpiao` | Chefão: Escorpião-rei | vencer chefe | escorpiao | 3 | 200 | 120 | `cachoeira` | `poco_limpo` |
| 3 | `poco_limpo` | Cachoeira sem lixo | catar lixo | lixo | 10 | 180 | 90 | `escorpiao` | — |
| 4 | `agua_escura` | A água é suja? | ir a lugar | poco_escuro | 1 | 120 | 60 | `cachoeira` | `dois_rios` |
| 5 | `tres_biomas` | Três mundos numa trilha | ir a lugar | caatinga, mata, campo_rupestre | 3 | 220 | 110 | `bichos` (Pesquisador) | `sempre_vivas` (Pesquisador), `trilha_bichos` |
| 6 | `ouro` | O ouro de 1,9 bilhão de anos | ir a lugar | garimpo | 1 | 200 | 100 | `povos_da_terra` (Contadora de histórias) | `pedra_antiga` (Pesquisador) |
| 7 | `observadores` | Observadores da Paisagem | Painel Ambiental | ano:2005, ano:2025, toque:virou_cidade | 3 | 250 | 120 | `nascente` (Pesquisador) | — |
| 8 | `dois_rios` | Dois rios, uma bacia | ir a lugar | m_cafundo, m_marinheira | 2 | 160 | 80 | `agua_escura` | `sonhos` |
| 9 | `sonhos` | Rumo aos Sonhos | ir a lugar | m_sonhos | 1 | 140 | 70 | `dois_rios` | `pianco` |
| 10 | `pianco` | O Piancó | ir a lugar | m_pianco | 1 | 140 | 70 | `sonhos` | `rapel` |
| 11 | `rapel` | Aventura com segurança | ir a lugar | cachoeira | 1 | 120 | 60 | `pianco` | — |
| 12 | `trilha_bichos` | Casa de raposa | ir a lugar | m_trilha_bichos | 1 | 120 | 60 | `tres_biomas` | — |

### Vendedora (`vendedora`) — 5 missões, 550 moedas, 270 XP

| # | id | Título | Tipo | Alvo | Total | Moedas | XP | Precisa antes | Libera |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `radio_vila` | Ouvinte da vila | ouvir rádio | comunitaria | 1 | 50 | 30 | — | `carona` |
| 2 | `carona` | Volta na vila | dirigir | qualquer | 30 | 120 | 60 | `radio_vila` | `feira` |
| 3 | `feira` | Feira limpa | catar lixo | lixo | 14 | 160 | 70 | `carona` | `liga` |
| 4 | `liga` | Liga de melhoramentos | ir a lugar | m_liga | 1 | 100 | 50 | `feira` | `estrada` |
| 5 | `estrada` | A estrada da BR | dirigir | qualquer | 40 | 120 | 60 | `liga` | — |

### Vendedor da trilha (`vendedor`) — 5 missões, 550 moedas, 270 XP

| # | id | Título | Tipo | Alvo | Total | Moedas | XP | Precisa antes | Libera |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `compras` | Mochila pronta | comprar | qualquer | 3 | 60 | 30 | `nascente` (Pesquisador) | `estoque` |
| 2 | `estoque` | Mochila de aventureiro | comprar | qualquer | 4 | 80 | 40 | `compras` | `engenho`, `acai` |
| 3 | `engenho` | Rapadura de tropeiro | ir a lugar | engenho | 1 | 150 | 70 | `estoque` | `fazenda` |
| 4 | `fazenda` | Gente de longe | ir a lugar | m_fazenda | 1 | 140 | 70 | `engenho` | — |
| 5 | `acai` | Guia de verdade | ir a lugar | m_acai | 1 | 120 | 60 | `estoque` | — |

### Contadora de histórias (`contadora`) — 13 missões, 1850 moedas, 900 XP

| # | id | Título | Tipo | Alvo | Total | Moedas | XP | Precisa antes | Libera |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `nome_da_vila` | Pedra grande | ir a lugar | igreja | 1 | 100 | 40 | — | `freguesia` |
| 2 | `freguesia` | A vila que não sumiu | ir a lugar | placa_1838, placa_1839, placa_1956, placa_2020 | 4 | 160 | 70 | `nome_da_vila` | `povos_da_terra`, `mapa_memoria` |
| 3 | `povos_da_terra` | Quem chegou primeiro | ir a lugar | ruinas_brejo, timbo, garimpo | 3 | 250 | 120 | `freguesia` | `ouro` (Guia da trilha) |
| 4 | `mapa_memoria` | O Mapa da Memória | ir a lugar | m_memorial | 1 | 120 | 60 | `freguesia` | `vila_1720` |
| 5 | `vila_1720` | Carta do rei | ir a lugar | m_1720 | 1 | 100 | 50 | `mapa_memoria` | `desobriga` |
| 6 | `desobriga` | Padre só na Quaresma | ir a lugar | m_cruzeiro | 1 | 100 | 50 | `vila_1720` | `escola_1832` |
| 7 | `escola_1832` | A primeira escola | ir a lugar | m_escola | 1 | 100 | 50 | `desobriga` | `limites` |
| 8 | `limites` | Do Brejo ao Umbuzeiro | ir a lugar | ruinas_brejo | 1 | 120 | 60 | `escola_1832` | `tres_mil` |
| 9 | `tres_mil` | Três mil e quatrocentos | ir a lugar | m_cemiterio | 1 | 120 | 60 | `limites` | `futurosa` |
| 10 | `futurosa` | A futurosa vila | ouvir rádio | comunitaria | 1 | 60 | 30 | `tres_mil` | `nome_paroquia` |
| 11 | `nome_paroquia` | O nome que ficou | ir a lugar | igreja | 1 | 100 | 50 | `futurosa` | `laudo` |
| 12 | `laudo` | Medir a vila | ir a lugar | m_laudo | 1 | 120 | 60 | `nome_paroquia` | `sao_roque` |
| 13 | `sao_roque` | A festa de agosto | ir a lugar | igreja, m_cruzeiro | 2 | 400 | 200 | `laudo` | — |

### Dona da Palha (`dona_palha`) — 5 missões, 420 moedas, 220 XP

| # | id | Título | Tipo | Alvo | Total | Moedas | XP | Precisa antes | Libera |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `feira_de_segunda` | Feira na praça | comprar | rapadura, beiju, umbu | 3 | 60 | 40 | — | `taboca` |
| 2 | `taboca` | Bambu da terra | ir a lugar | m_taboca | 1 | 120 | 60 | `feira_de_segunda` | `natal` |
| 3 | `natal` | Doce de Natal | comprar | rapadura | 1 | 60 | 30 | `taboca` | `amuva` |
| 4 | `amuva` | O Casarão | ir a lugar | m_casarao | 1 | 120 | 60 | `natal` | `quintal_sementes` |
| 5 | `quintal_sementes` | Quintal das Sementes | comprar | banana | 1 | 60 | 30 | `amuva` | — |

### Mestre das Fitas (`mestre_fitas`) — 5 missões, 500 moedas, 250 XP

| # | id | Título | Tipo | Alvo | Total | Moedas | XP | Precisa antes | Libera |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `danca_de_fitas` | A união faz a força | ir a lugar | danca | 1 | 100 | 50 | — | `borboletas`, `luz_1956` |
| 2 | `borboletas` | Três borboletinhas | fotografar bicho | Borboleta | 1 | 100 | 50 | `danca_de_fitas` | — |
| 3 | `luz_1956` | O motor de 26 cavalos | ir a lugar | m_motor | 1 | 120 | 60 | `danca_de_fitas` | `conjunto_tupi` |
| 4 | `conjunto_tupi` | Som de festa | ouvir rádio | itaitu | 1 | 60 | 30 | `luz_1956` | `divino` |
| 5 | `divino` | Festa do Divino | ir a lugar | m_divino | 1 | 120 | 60 | `conjunto_tupi` | — |

### Raizeira (`raizeira`) — 6 missões, 740 moedas, 370 XP

| # | id | Título | Tipo | Alvo | Total | Moedas | XP | Precisa antes | Libera |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `raizeira` | O quintal que cura | ir a lugar | erva_1, erva_2, erva_3, erva_4 | 4 | 160 | 80 | — | `povos_da_serra` |
| 2 | `povos_da_serra` | Seis povos | ir a lugar | m_povos | 1 | 120 | 60 | `raizeira` | `solidariedade` |
| 3 | `solidariedade` | Trabalho e amizade | ir a lugar | timbo | 1 | 140 | 70 | `povos_da_serra` | `caruru` |
| 4 | `caruru` | Caruru de sete meninos | ir a lugar | m_caruru | 1 | 120 | 60 | `solidariedade` | `benzedeira` |
| 5 | `benzedeira` | Reza e raminho | ir a lugar | m_rezadeira | 1 | 100 | 50 | `caruru` | `flores_setembro` |
| 6 | `flores_setembro` | A serra floresce | ir a lugar | m_flores | 1 | 100 | 50 | `benzedeira` | — |

### Seu Guardião (`guardiao`) — 7 missões, 1380 moedas, 690 XP

| # | id | Título | Tipo | Alvo | Total | Moedas | XP | Precisa antes | Libera |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `guardiao` | Plantar onde queimou | ir a lugar | queimada_1, queimada_2, queimada_3, queimada_4 | 4 | 400 | 200 | `fogo` (Brigadista) | `recuperacao`, `cinzas` |
| 2 | `recuperacao` | Floresta em Recuperação | Painel Ambiental | ano:1985, ano:2015, toque:voltou | 3 | 300 | 150 | `guardiao` | `nove_mil` |
| 3 | `cinzas` | Fogo que não destrói | ir a lugar | m_clareira | 1 | 120 | 60 | `guardiao` | — |
| 4 | `nove_mil` | Nove mil plantas | ir a lugar | campo_rupestre | 1 | 140 | 70 | `recuperacao` | `jardim_altitude` |
| 5 | `jardim_altitude` | Jardim nas fendas | ir a lugar | m_coroa | 1 | 120 | 60 | `nove_mil` | `sem_parque` |
| 6 | `sem_parque` | Nascente sem parque | ir a lugar | m_nascente_mata | 1 | 140 | 70 | `jardim_altitude` | `especulacao` |
| 7 | `especulacao` | A vila que cresce | Painel Ambiental | ano:2025, toque:virou_cidade | 2 | 160 | 80 | `sem_parque` | — |

### Seu Tropeiro (`tropeiro`) — 4 missões, 420 moedas, 210 XP

| # | id | Título | Tipo | Alvo | Total | Moedas | XP | Precisa antes | Libera |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `tropeiro` | A carga do tropeiro | ir a lugar | engenho | 1 | 120 | 60 | — | `cana_3m` |
| 2 | `cana_3m` | Cana de três metros | ir a lugar | m_canavial | 1 | 120 | 60 | `tropeiro` | `roca` |
| 3 | `roca` | Da roça para a mesa | comprar | banana, melaco, beiju | 2 | 60 | 30 | `cana_3m` | `taipa` |
| 4 | `taipa` | Casa de barro | ir a lugar | m_taipa | 1 | 120 | 60 | `roca` | — |

### Torcedora do Botafogo (`torcedora`) — 3 missões, 340 moedas, 170 XP

| # | id | Título | Tipo | Alvo | Total | Moedas | XP | Precisa antes | Libera |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `botafogo` | O time da vila | ir a lugar | m_campo | 1 | 100 | 50 | — | `turismo_96` |
| 2 | `turismo_96` | Quando o turismo chegou | ir a lugar | m_acai | 1 | 120 | 60 | `botafogo` | `parque_2004` |
| 3 | `parque_2004` | Parque das Cachoeiras | ir a lugar | m_parque | 1 | 120 | 60 | `turismo_96` | — |

## Onde ficam os pontos de missão

Pontos diferentes, sem repetir os que várias missões usam. Os de natureza foram espalhados pelas 4 trilhas reais em 26/12 (`guia/espalha_missoes.py`): a primeira missão de cada cadeia fica mais perto da vila.

| Região | Pontos | Quais |
|---|---|---|
| Fora das trilhas | 1 | `nascente` |
| Trilha Arapongas | 3 | `queimada_2`, `garimpo`, `gruta` |
| Trilha Coxinho | 8 | `cachoeira`, `nascente_2`, `nascente_3`, `poco_escuro`, `queimada_1`, `m_clareira`, `m_fonte`, `m_trilha_bichos` |
| Trilha Piancó | 14 | `mirante`, `campo_rupestre`, `sempre_viva_1`, `sempre_viva_2`, `sempre_viva_3`, `sempre_viva_4`, `queimada_3`, `paredao`, `m_pianco`, `m_crista`, `m_craton`, `m_coroa`, `m_polinizadores`, `m_topo` |
| Trilha Véu de Noiva | 13 | `mata`, `m_cafundo`, `m_marinheira`, `m_sonhos`, `m_f_corrego`, `m_f_rio_ouro`, `m_f_cruz`, `m_f_meio`, `m_f_paciencia`, `m_devoniano`, `m_savana`, `m_taboca`, `m_nascente_mata` |
| Vila (até 300 m da praça) | 36 | `igreja`, `placa_1838`, `placa_1839`, `placa_1956`, `placa_2020`, `caatinga`, `gaiola`, `queimada_4`, `engenho`, `danca`, `erva_1`, `erva_2`, `erva_3`, `erva_4`, `ruinas_brejo`, `timbo`, `m_memorial`, `m_1720`, `m_cruzeiro`, `m_escola`, `m_cemiterio`, `m_laudo`, `m_povos`, `m_caruru`, `m_rezadeira`, `m_flores`, `m_canavial`, `m_taipa`, `m_fazenda`, `m_liga`, `m_motor`, `m_divino`, `m_campo`, `m_acai`, `m_parque`, `m_casarao` |

## Problemas e avisos

- O ponto `mirante` não tem placa: é só ponto do mapa (a torre com escada saiu do mapa em 23/12). Agora fica na trilha do Piancó e a linha amarela leva até ele.
- Ligação entre NPCs (não trava): Pesquisador só oferece `sempre_vivas` depois de `tres_biomas` (Guia da trilha); até lá oferece a próxima livre.
- Ligação entre NPCs (não trava): Pesquisador só oferece `pedra_antiga` depois de `ouro` (Guia da trilha); até lá oferece a próxima livre.
- Ligação entre NPCs (não trava): Guia da trilha só oferece `tres_biomas` depois de `bichos` (Pesquisador); até lá oferece a próxima livre.
- Ligação entre NPCs (não trava): Guia da trilha só oferece `ouro` depois de `povos_da_terra` (Contadora de histórias); até lá oferece a próxima livre.
- Ligação entre NPCs (não trava): Guia da trilha só oferece `observadores` depois de `nascente` (Pesquisador); até lá oferece a próxima livre.
- Ligação entre NPCs (não trava): Vendedor da trilha só oferece `compras` depois de `nascente` (Pesquisador); até lá oferece a próxima livre.
- Ligação entre NPCs (não trava): Seu Guardião só oferece `guardiao` depois de `fogo` (Brigadista); até lá oferece a próxima livre.
