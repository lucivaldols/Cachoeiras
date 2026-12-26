# Caça às Cachoeiras — Roteiro e missões

Roteiro do jogo feito a partir de dois documentos:

- **[GEO]** *História Geoambiental de Itaitu: uma jornada de 4,5 bilhões de anos*, de Adonai Zanoni (biólogo).
- **[HIST]** *Do Riachão a Itaitu: trilhas históricas de um lugar*, de Valter Gomes Santos de Oliveira e Verusa Pinho de Sá. É o texto do projeto da exposição "Itaitu: cultura e memória".

Todo número, data e nome usado nas falas vem desses textos. O número entre colchetes, como [GEO p.16], diz a página para conferir.

---

## 1. A história em uma frase

> Itaitu quer dizer **"pedra grande"**. Você chega à vila, e cada pessoa que você ajuda conta uma página da história do lugar: a água, os bichos, o fogo, a memória da gente da vila e a idade das pedras. No fim, você entende que cuidar de Itaitu é escrever o próximo capítulo.

O fio da história é a pergunta que fecha o texto [GEO p.24]: *"As pedras grandes permanecerão. A questão é: o que mais permanecerá com elas?"*

## 2. Como o roteiro se encaixa no jogo que já existe

- As 16 missões de hoje continuam todas. Nenhuma sai. Só ganham falas melhores (seção 5).
- O roteiro organiza as missões em **6 capítulos**. Cada capítulo termina com uma página do **Livro da Pedra Grande**, que vai para o Álbum (seção 6).
- Todos os personagens fazem todas as missões, com o mesmo progresso.
- As missões novas usam primeiro os **tipos que o jogo já tem**: `local`, `registro`, `coleta`, `compra`, `chefe`, `radio` e `dirigir`. As que precisam de algo novo dizem isso na coluna "Precisa".

### Personagens novos (inspirados nos textos)

Os textos citam pessoas reais da vila, várias já falecidas (Seu Raimundo das Fitas, Seu Tazinho, Dona Aurora). Os personagens do jogo são **inspirados** nelas, com nomes próprios do jogo. Se quiser usar o nome verdadeiro, peça antes autorização às famílias.

| Personagem | Inspirado em | Papel |
|---|---|---|
| **Mestre das Fitas** | Seu Raimundo das Fitas e a Dança de Fitas [HIST p.40] | Conta as festas e brincadeiras e ensina a união |
| **Dona da Palha** | Dona Aurora, artesã de palha de licuri e cipó [HIST p.21] | Artesanato e feira |
| **Seu Guardião** | Seu Tazinho: "não corto árvore, toco fogo, ou caço" [HIST p.46] | Velho que cuida da mata. Fecha o capítulo do fogo |
| **Raizeira** | Raizeiras, rezadeiras e parteiras [HIST p.36-37] | Plantas do quintal e saberes de cura |
| **Contadora de histórias** | Projeto da exposição "Itaitu: cultura e memória" | Entrega as páginas do Livro da Pedra Grande |

Os NPCs de hoje (Pesquisador, Brigadista, Guia, Vendedora, Vendedor) continuam os donos das missões principais.

---

## 3. Os 6 capítulos

| Cap. | Nome | Tema | Missões de hoje | Missões novas |
|---|---|---|---|---|
| 1 | **Chegada ao Riachão** | A vila, o nome e a praça | radio_vila, carona, feira | 3 |
| 2 | **O Castelo d'Água** | Nascentes, cachoeiras, saneamento | nascente, cachoeira, poco_limpo | 3 |
| 3 | **Três biomas** | Caatinga, Mata Atlântica, campo rupestre | bichos, catalogo, javali | 3 |
| 4 | **Fogo na serra** | Queimadas, lixo, turismo predatório | lixo, mirante, fogo, mutirao | 2 |
| 5 | **Memória da vila** | Engenhos, festas, saberes, povos | compras, estoque | 4 |
| 6 | **A Pedra Grande** | 2,6 bilhões de anos, ouro, megafauna | escorpiao | 3 |

Total: 16 de hoje + 18 novas = **34 missões**.

---

## 4. Missões novas

Cada missão traz o texto pronto para `dados.py`: oferta, objetivo, andamento e fim. O **fim** sempre ensina uma coisa verdadeira.

### Capítulo 1 — Chegada ao Riachão

**1.1 `nome_da_vila` — "Pedra grande"** · dono: Contadora · tipo: `local` (alvo: igreja da praça) · Precisa: ponto `igreja` no mapa
- **Oferta:** "Sabe o que quer dizer Itaitu? É tupi. Vá até a Igreja Matriz e olhe a serra atrás dela: a resposta está lá."
- **Objetivo:** Vá até a Igreja Matriz.
- **Fim:** "Itaitu quer dizer 'pedra grande'. Mas a vila já teve outros nomes: era o Riachão, virou Serra Azul em 1938 e Itaitu em 1943." [GEO p.2; HIST p.19]

**1.2 `freguesia` — "A vila que não sumiu"** · dono: Contadora · tipo: `registro` (total 4: placas da vila) · Precisa: 4 placas de história na praça, registradas com a câmera
- **Oferta:** "Em 1918 um escritor disse que o Riachão 'prometia desaparecimento'. Ache as 4 placas da praça e descubra se ele acertou."
- **Placas:** (1) 1838: o Riachão vira Freguesia do Coração de Jesus. (2) 1839: vira Distrito de Paz, com juiz eleito para resolver brigas pequenas. (3) 1956: primeira festa junina com luz elétrica. (4) 2020: a lei tomba as fachadas coloniais num raio de 150 m da Igreja Matriz. [HIST p.11-12, 20, 30]
- **Fim:** "Ele errou! A vila não sumiu porque o povo cuidou dela. As casas antigas em volta da igreja são protegidas por lei: são a memória em pedra e cal."

**1.3 `feira_de_segunda` — "Feira na praça"** · dono: Dona da Palha · tipo: `compra` (total 3: rapadura, beiju, cesto) · Precisa: 3 itens novos na loja
- **Oferta:** "A feira era na Praça da Matriz, às segundas. Tinha rapadura, beiju, caçuá e balaio feitos pelas mulheres. Compre 3 coisas da terra."
- **Fim:** "As mulheres de Itaitu sempre tiraram renda do artesanato: vassoura de palha de licuri, cesto de cipó. Comprar da gente da vila deixa o dinheiro aqui." [HIST p.21]
- Os itens novos podem curar (rapadura = fôlego, beiju = vida) para entrar no jogo de verdade.

### Capítulo 2 — O Castelo d'Água

**2.1 `castelo_dagua` — "Água para 1,3 milhão"** · dono: Pesquisador · requer: nascente · tipo: `local` (alvo: 3 nascentes, total 3) · Precisa: mais 2 pontos de nascente
- **Oferta:** "As serras param o vento úmido do mar, e aí brota água. Visite 3 nascentes e veja de onde vem a água de meio estado."
- **Andamento:** "A água da chuva entra nas rachaduras da pedra, é filtrada e volta a sair aqui."
- **Fim:** "As nascentes das Serras de Jacobina abastecem pelo menos 51 municípios e 1,3 milhão de pessoas. Por isso chamam a serra de 'castelo d'água'." [GEO p.16]

**2.2 `agua_escura` — "A água é suja?"** · dono: Guia · requer: cachoeira · tipo: `local` (alvo: poço escuro)
- **Oferta:** "Tem turista que se assusta com o poço marrom e acha que é sujeira. Vá lá ver de perto."
- **Fim:** "Não é sujeira! A cor escura vem da matéria orgânica, das folhas da serra. Sujeira mesmo é lixo e esgoto." [HIST p.43-44]

**2.3 `esgoto` — "Onde vai o esgoto?"** · dono: Pesquisador · requer: castelo_dagua · tipo: `coleta` (lixo perto do córrego, total 8) · Precisa: lixo marcado perto do riacho
- **Oferta:** "A água chega nas casas pelo cano, sem tratamento. E o esgoto das casas vai direto para os córregos. Limpe o córrego da vila."
- **Fim:** "Esgoto no córrego estraga a mesma água que desce para 51 cidades. A solução é tratar o esgoto: fossa certa, biodigestor, bacia de evapotranspiração." [GEO p.18, 20]

### Capítulo 3 — Três biomas

**3.1 `tres_biomas` — "Três mundos numa trilha"** · dono: Guia · requer: bichos · tipo: `local` (total 3: caatinga, mata, campo rupestre) · Precisa: 3 pontos em alturas diferentes da serra
- **Oferta:** "Numa só caminhada dá para sair da caatinga do vale, passar pela mata úmida da encosta e chegar ao campo de pedra no topo. Faça essa caminhada."
- **Fim:** "Poucos lugares do Brasil juntam três ambientes tão diferentes tão perto. A mata da serra é uma 'ilha verde': ficou presa no alto quando o clima esquentou, há uns 10 mil anos." [GEO p.14-15]

**3.2 `sempre_vivas` — "Jardim de pedra"** · dono: Pesquisador · requer: tres_biomas · tipo: `registro` (plantas do campo rupestre, total 4) · Precisa: plantas sempre-viva, canela-de-ema e coroa-de-frade com foto
- **Oferta:** "No topo da serra tem planta que só existe ali, numa pedra só. Fotografe 4 delas. Só foto: não arranque nada!"
- **Fim:** "O campo rupestre ocupa menos de 1% do Brasil e tem quase um terço das plantas do país. Arrancar sempre-viva para vender ameaça a planta." [GEO p.15, 19]

**3.3 `tatu_bola` — "Bichos da caatinga"** · dono: Pesquisador · requer: catalogo · tipo: `registro` (Tatu, Veado-catingueiro, Raposa, mocó; total 4) · Precisa: o mocó como bicho novo
- **Oferta:** "A caatinga não é deserto. Fotografe 4 bichos dela, e ache o mocó, um roedor que só existe na caatinga."
- **Fim:** "A caatinga tem 178 tipos de mamíferos e 591 de aves. Tem 125 bichos ameaçados, como o tatu-bola. Caçar e prender bicho é crime." [GEO p.15-16]

### Capítulo 4 — Fogo na serra

**4.1 `gaiola` — "Passarinho é no céu"** · dono: Brigadista · requer: mirante · tipo: `local` (alvo: gaiola no quintal) · Precisa: o ponto de uma gaiola e um passarinho que voa quando você interage
- **Oferta:** "Ainda tem gente que prende passarinho na gaiola. Converse com o morador e solte o sabiá."
- **Fim:** "Pegar passarinho do mato ajuda o tráfico de animais e deixa faltar macho para os ninhos. Passarinho bonito é passarinho solto." [HIST p.45]
- Cuidado no jogo: mostre como **conversa**, nunca como briga com o morador.

**4.2 `guardiao` — "O doido que cuidava"** · dono: Seu Guardião · requer: fogo · tipo: `coleta` (mudas para plantar, total 6) · Precisa: o item `muda` e um lugar queimado onde plantar
- **Oferta:** "Me chamavam de doido porque eu não cortava árvore, não tocava fogo, não caçava. Não é por mim, é pelas outras gerações. Me ajuda a plantar onde queimou?"
- **Fim:** "O campo de pedra não nasceu para o fogo como o cerrado. Depois de queimado, pode levar décadas ou séculos para voltar. Plantar nativa com semente daqui ajuda." [HIST p.46; GEO p.18-19, 21]

### Capítulo 5 — Memória da vila

**5.1 `engenho` — "Rapadura de tropeiro"** · dono: Vendedor · requer: estoque · tipo: `dirigir` (levar a rapadura até a saída da vila) ou `local` (engenho) · Precisa: um engenho e uma casa de farinha no mapa
- **Oferta:** "Itaitu tinha dezenas de engenhos. A rapadura ia no lombo do burro até Mairi, Baixa Grande, Capim Grosso. Leve a carga!"
- **Fim:** "Engenho, casa de farinha e olaria eram lugar de trabalho e de encontro. Os mutirões, chamados adjutórios, vêm dos povos indígenas e africanos." [HIST p.35-36]

**5.2 `danca_de_fitas` — "A união faz a força"** · dono: Mestre das Fitas · tipo: `local` (praça, no horário da festa) · Precisa: um minijogo de trançar as fitas, ou só a cena
- **Oferta:** "Junte a criançada na praça! Cada um segura uma fita e a gente trança cantando, com sanfona, pandeiro e triângulo."
- **Fim:** "A Dança de Fitas ensina união: quando cada um faz a sua parte, a fita fica bonita. Se ninguém ensinar, a brincadeira some." [HIST p.40-41]

**5.3 `raizeira` — "O quintal que cura"** · dono: Raizeira · tipo: `registro` (plantas do quintal, total 4: aroeira, barbatimão, pitanga, sucupira) · Precisa: 4 plantas com foto
- **Oferta:** "Cada planta do meu quintal tem um nome e um uso que aprendi com os mais velhos. Fotografe 4 e eu te conto."
- **Fim:** "Raizeiras e rezadeiras guardam um saber que veio dos povos indígenas e africanos. É patrimônio da vila. **Nunca use planta como remédio sem orientação.**" [HIST p.36-37]

**5.4 `povos_da_terra` — "Quem chegou primeiro"** · dono: Contadora · requer: freguesia · tipo: `local` (total 3: ruínas do Brejo, Timbó e o garimpo velho das Arapongas) · Precisa: 3 pontos novos
- **Oferta:** "Antes da vila, esta terra era dos Payayá e de outros povos. Depois vieram garimpeiros e gente escravizada da África. Visite 3 lugares dessa história."
- **Fim:** "Hoje Itaitu tem 4 comunidades quilombolas certificadas: Lázaro do Timbó, Lagoa do Timbó, Campestre e Coreia. A história da vila é feita de indígenas, africanos e europeus." [HIST p.4-5, 9, 34]
- Trate esse tema com respeito. Sem combate e sem caricatura: é uma visita de memória. O ideal é mostrar o texto às comunidades antes de lançar.

### Capítulo 6 — A Pedra Grande

**6.1 `ouro` — "O ouro de 1,9 bilhão de anos"** · dono: Guia · requer: povos_da_terra · tipo: `local` (garimpo velho da Jaqueira/Arapongas)
- **Oferta:** "Dizem que os primeiros a chegar foram garimpeiros, perto da Cachoeira das Arapongas, que se chamava Jaqueira. Vá ver o que sobrou do garimpo."
- **Fim:** "Esse ouro ficou junto na pedra há uns 1,9 bilhão de anos. O garimpo tirou em décadas o que a Terra levou eras para fazer, e deixou rio assoreado e mercúrio na água." [GEO p.3, 17]

**6.2 `pedra_antiga` — "Mais velha que o oxigênio"** · dono: Pesquisador · requer: ouro · tipo: `local` (paredão de quartzito no alto da serra)
- **Oferta:** "Essas pedras viram nascer o oxigênio do ar. Suba até o paredão e encoste a mão numa pedra de mais de 2,6 bilhões de anos."
- **Fim:** "A serra começou como fundo de um mar antigo, entre dois pedaços de continente que bateram. O quartzito é a pedra mais dura: por isso ficou de pé, formando os paredões." [GEO p.3-4]

**6.3 `megafauna` — "A preguiça do tamanho de um elefante"** · dono: Pesquisador · requer: pedra_antiga · tipo: `local` (uma gruta) · Precisa: uma gruta e um esqueleto de preguiça gigante
- **Oferta:** "Há 20 mil anos tinha preguiça gigante, tatu de 200 quilos e tigre-dente-de-sabre por aqui. Ache a gruta dos ossos."
- **Fim:** "Na Toca das Onças, em Jacobina, acharam a preguiça Eremotherium: até 6 m de comprimento e 4 a 5 toneladas, maior que um elefante. Esses bichos sumiram há uns 10 mil anos." [GEO p.12-13]
- Esta missão fecha o jogo. A Contadora entrega a última página do Livro e diz a pergunta final: *"As pedras grandes permanecerão. O que mais permanecerá com elas?"*

---

## 5. Melhorias nas 16 missões de hoje

As missões continuam iguais (mesmo `id`, tipo e alvo). Muda só o **fim**, que passa a ensinar um fato dos documentos.

| Missão | Novo fim (o que ensina) | Fonte |
|---|---|---|
| nascente | A água da chuva entra nas rachaduras do quartzito, é filtrada e sai na nascente. "Cada nascente é a geologia e a ecologia trabalhando juntas." | GEO p.16 |
| bichos | Itaitu fica entre a caatinga e a mata atlântica; por isso tem bicho dos dois. | GEO p.15 |
| lixo | Garrafa boiando no poço e bituca entre as pedras começaram com o turismo sem regra. Leve seu lixo de volta. | GEO p.18 |
| cachoeira | Itaitu tem mais de 30 cachoeiras catalogadas. A Véu de Noiva tem pouco mais de 60 m. Cada cachoeira marca onde a pedra dura encontra a pedra mole. | HIST p.44; GEO p.16 |
| mirante | Do alto se vê a vila, que já foi Riachão e Serra Azul. As serras de Jacobina têm uns 200 km. | HIST p.19, 42 |
| compras | Hoje a vila tem pousada, camping e comida caseira. Comprar daqui deixa o dinheiro com a gente da vila. | HIST p.28 |
| escorpiao | Lixo e entulho atraem escorpião. Coleta seletiva e quintal limpo protegem a vila. | GEO p.18, 20 |
| javali | Bicho de fora (javali, capim africano, gato que vira bravo) toma o lugar dos nativos. | GEO p.19 |
| fogo | Os focos ficam longe porque o fogo corre pela serra inteira. Na vida real: saia de perto e ligue 193. A cultura de queimar o pasto ainda existe e é perigosa. | HIST p.45; GEO p.18 |
| radio_vila | Desde 1937 a vila acompanhava as notícias do mundo pelo jornal O Lidador. O sertão nunca foi tão isolado. | HIST p.17 |
| carona | A estrada para Tapiranga foi inaugurada em 1955. Antes, as reclamações eram da estrada abandonada. | HIST p.16, 20 |
| feira | A feira de segunda na Praça da Matriz vendia rapadura, beiju, caçuá e balaio. | HIST p.21 |
| estoque | Guia com curso conhece a trilha e protege o visitante. Itaitu tem associação de guias (ACAGI). | HIST p.30, 47 |
| poco_limpo | A água do poço vai para 51 municípios. Garrafa aqui é garrafa na torneira de alguém. | GEO p.16 |
| catalogo | Ciência cidadã: qualquer um pode registrar bicho em apps como iNaturalist e eBird e ajudar a pesquisa. | GEO p.21 |
| mutirao | Mutirão é tradição da vila: o adjutório, herança indígena e africana. | HIST p.36 |

---

## 6. Livro da Pedra Grande (recompensa de cada capítulo)

Ao fim de cada capítulo, uma página nova aparece no Álbum. É uma linha do tempo que vai do mais antigo ao mais novo.

| Página | Quando | O que conta | Fonte |
|---|---|---|---|
| 1 | 2,7 a 2,6 bilhões de anos | Mar entre os blocos Gavião e Serrinha; nasce a serra | GEO p.3 |
| 2 | 1,9 bilhão de anos | O ouro se junta nas rachaduras da pedra | GEO p.3 |
| 3 | 2,48 bilhões de anos | Bactérias enchem o ar de oxigênio | GEO p.7 |
| 4 | 850 milhões de anos | A Terra bola de neve: gelo na serra | GEO p.5 |
| 5 | 1,8 milhão a 10 mil anos | Preguiça gigante, tatu gigante, dente-de-sabre | GEO p.12-13 |
| 6 | Últimos 10 mil anos | Caatinga, mata e campo de pedra como são hoje | GEO p.14 |
| 7 | Antes de 1677 | Payayá e outros povos no Sertão das Jacobinas | HIST p.4 |
| 8 | Séc. XVIII | Sítio do Riachão, que abastecia as minas de ouro | HIST p.7 |
| 9 | 1838-1839 | Freguesia e Distrito de Paz | HIST p.11-12 |
| 10 | 1938-1943 | Riachão vira Serra Azul e depois Itaitu | HIST p.19 |
| 11 | 1990 até hoje | Turismo das cachoeiras e os desafios | HIST p.26; GEO p.18 |
| 12 | Agora | "O próximo capítulo é você que escreve" | GEO p.24 |

---

## 7. Perguntas de quiz (para o rádio ou para um NPC)

Servem para um tipo novo de missão `quiz`, ou para o locutor da rádio comunitária perguntar e dar moedas.

1. O que quer dizer Itaitu? → **Pedra grande** (tupi)
2. Qual era o nome antigo da vila? → **Riachão**
3. Quantas pessoas bebem água que nasce nas Serras de Jacobina? → **1,3 milhão**, em 51 municípios
4. A água escura do poço é sujeira? → **Não**, é matéria orgânica
5. Quantas comunidades quilombolas certificadas tem Itaitu? → **4**
6. Qual santo ficou padroeiro depois da epidemia? → **São Roque**
7. O campo rupestre aguenta fogo como o cerrado? → **Não**, demora décadas para voltar
8. Qual era o bicho maior que um elefante achado em Jacobina? → **A preguiça gigante** (*Eremotherium*)
9. Qual a altura da Véu de Noiva? → **Pouco mais de 60 m**
10. Quantas cachoeiras Itaitu tem catalogadas? → **Mais de 30**

---

## 8. Ordem para colocar no jogo

1. **Feito na 0.4.4:** o "fim" das 16 missões foi trocado (seção 5).
2. **Feito na 0.5.0:** as 18 missões novas e os 5 personagens. Antes era: **Missões com tipos que já existem:** 1.1, 2.1, 2.2, 2.3, 3.1, 3.2, 3.3, 5.1, 6.1, 6.2. Precisam só de pontos novos no mapa e das plantas e bichos que faltam.
3. **NPCs novos:** Contadora, Mestre das Fitas, Dona da Palha, Seu Guardião e Raizeira.
4. **Mecânicas novas:** Livro da Pedra Grande no Álbum, quiz, plantar mudas, Dança de Fitas e a gruta da megafauna.
5. **Revisão da comunidade:** mostrar os textos dos capítulos 5 e 6 à Casa de Cultura (ASPAFF), à AMUVA e às comunidades quilombolas antes de lançar.

## Segundo arco

O arco "O Mapa da Memória" (54 missões novas) está em [ROTEIRO-MAPA-DA-MEMORIA.md](ROTEIRO-MAPA-DA-MEMORIA.md).
