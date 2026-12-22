# Ficha de testes — Caça às Cachoeiras

Como rodar (na pasta `guia`): `T=<segundos> bash tg/roda.sh <teste>.gd [leve]`. As fotos ficam em `guia/v/g`.
Rode **um teste por vez** (dois juntos travam o Godot).

## Regra: rodar só o que a mudança toca

Não repetir a bateria inteira a cada mudança. Escolha pela tabela abaixo.
A bateria completa fica só para antes de gerar um APK grande (versão nova de número do meio, como 0.5 → 0.6).

| Mudou o quê | Rode |
|---|---|
| Missões, lugares, personagens novos, fatos | `historia.gd` |
| Texto de missão (só o "fim", "oferta") | nenhum; `ficha.gd` se o texto ficou bem maior |
| Luta, chefes, vida, loja, poderes | `luta.gd leve` (T=400) |
| Golpe em área | `area.gd` |
| Carro, rádio, volume | `carro.gd` |
| Botões de toque, menu, moradores na calçada | `botoes.gd` |
| Andar, trilha, guia de missão, salvar | `joga.gd leve` |
| Ruas, calçadas, praça | `rua.gd` e `praca.gd` (fotos) |
| Foto de bicho de longe | `segura.gd` |
| Memória no celular | `mem.gd` |

## O que cada teste confere

| Teste | Confere | Tempo |
|---|---|---|
| `historia.gd` | 34 missões; 5 personagens novos; todo ponto de missão existe; lugar único (igreja); vários pontos (placas) com fato e guia apontando o que falta; placa repetida não conta; compra só da lista (rapadura, beiju, umbu); álbum só dos bichos da lista; muda nasce na área queimada | ~1,5 min |
| `joga.gd` | joga sozinho as primeiras missões, pelo joystick, sem teletransporte | ~3 min |
| `resto.gd` | resto do percurso até a cachoeira e o mirante | ~3 min |
| `fim.gd` | degrau da praça, toque na tela, salvar e continuar | ~1 min |
| `luta.gd` | vida, mana, fôlego, loja, bichos bravos, poderes, os chefes em todos os lugares, desmaio | ~6 min |
| `area.gd` | golpe em área e missões iguais para todos os personagens | ~1 min |
| `carro.gd` | entra, dirige e sai do carro; rádio continua tocando fora do carro | ~2 min |
| `botoes.gd` | botões de toque no carro, menu que abre, moradores andando | ~1 min |
| `segura.gd` | foto de longe sem levar ataque | ~1 min |
| `ficha.gd` | foto da ficha de "missão cumprida" (texto cabe) | ~30 s |
| Ferramentas, não testes | `achar.gd`, `vista.gd` (foto de cima com grade), `lugar.gd`, `espalha.gd`, `foto.gd`, `rua.gd`, `praca.gd`, `bichos.gd` | — |

## Últimos resultados (versão 0.5.0, 09/12/2026)

| Teste | Resultado |
|---|---|
| historia.gd | ERROS 0 |
| joga.gd leve, resto.gd, fim.gd | ERROS 0 |
| botoes.gd, segura.gd, carro.gd, area.gd | ERROS 0 |
| luta.gd leve | não rodou nesta versão (a luta não mudou; passou na 0.4.3) |


## 0.5.1 (vozes, chefe, quadra, vistoria)
| Mudou | Rodar | Último resultado |
|---|---|---|
| Falas (texto de NPC, missão, lugar ou bicho) | `python vozes.py` (gera o que falta) e `tg/voz.gd` | 332 falas, ERROS 0 |
| Chefe (nascer, morrer, mapa) | `tg/chefe.gd` | ERROS 0 |
| Posição de placa, objeto ou pessoa | `python vistoria.py` (0 em cima do caminho) e `tg/historia.gd` | 0 itens; ERROS 0 |
| Ginásio ou vila (itaitu.py) | rodar `itaitu.py` e depois `dados.py`; fotos com `FOTO=x tg/olhar.gd` | conferido nas fotos |

## 0.5.2 (menus novos)
| Mudou | Rodar | Último resultado |
|---|---|---|
| Menus (inicio.gd), garagem ou personagem | `tg/menu.gd` (tira 5 fotos em v/g) | ERROS 0 |
| Volta ao menu durante o jogo | `tg/area.gd`, `tg/fim.gd` | ERROS 0 |
| Arte do menu (logo, ícones) | `python menu_arte.py` | 12 imagens |

## 0.5.3
| Mudou | Rodar | Último resultado |
|---|---|---|
| Rádio ao entrar/sair do carro | `tg/carro.gd` | ERROS 0 |
| Fichas de lugar e voz do fim da missão | `tg/voz.gd`, `tg/historia.gd` | ERROS 0 |

## 0.6.0 (vídeo com recompensa na loja, AdMob, AAB da Play Store)
| Mudou | Rodar | Último resultado |
|---|---|---|
| Botão de vídeo na loja (só aparece no Android com AdMob), autoload Anuncios, Jogo.ganhar_moedas | `tg/luta.gd leve` | Loja: todos ok. 3 falhas antigas do próprio teste, não da mudança: "cansou depois de 531 m" (limite 530), "escorpião: 1 cópia" e erro em `ajudantes` de chefe já liberado (o teste ainda espera o chefe da 0.4.3; na 0.5.3 o chefe passou a morrer). Atualizar luta.gd quando mexer em chefes. |

## 0.6.1 (loja não fechava no celular)
| Mudou | Rodar | Último resultado |
|---|---|---|
| Linha de baixo da loja: vídeo e "Voltar ao jogo" lado a lado (com o vídeo embaixo, o "Voltar" ficava fora da tela, em y=715 de 720) | `tg/loja_video.gd` (liga o botão do vídeo no PC e confere que o "Voltar" cabe na tela e fecha a loja, antes e depois do vídeo) | ERROS 0 |

## Correção: placas das áreas queimadas fora do mapa (20/12/2026)
| Mudou | Rodar | Último resultado |
|---|---|---|
| Placas `queimada_2` e `queimada_4` trazidas para dentro da parede da borda (testador não chegava) | `tg/historia.gd` (agora confere se todo ponto de missão fica dentro da parede) e `python vistoria.py` | ERROS 0; 75 itens, 0 em cima do caminho |

## 0.7.0 em preparo (Itaitu Território Vivo: dados reais do MapBiomas)
| Mudou | Rodar | Último resultado (21/12/2026) |
|---|---|---|
| Dados reais (`data/territorio.json` e `.bin`, `scripts/world/territorio.gd`), Painel Ambiental (`scripts/ui/painel_ambiental.gd`, `mapa_ambiental.gd`), botão no Menu e no mapa grande | `tg/painel.gd`: dados, anos, fogo, selo "Dado real", cabe na tela em 720 e 600, troca de ano, toque no mapa, fecha. Tira 6 fotos | ERROS 0 |
| Menu do HUD (entrou "Painel ambiental") | `tg/botoes.gd` | Tudo ok. O teste contava 3 barras de volume, mas desde a 0.5.1 são 4 (Vozes). Corrigido para usar `Som.CANAIS.size()` |
| Refazer os dados | `py -X utf8 -I guia/geo/mapbiomas.py <cobertura> <fogo> --fogo-anos 1985-2025`, depois `guia/geo/curvas.py` e `guia/geo/territorio.py` | 41 anos de cobertura, 25 de fogo, 42 curvas; 23 KB no pacote |
| 5 missões novas do tipo `painel` (guardioes, recuperacao, observadores, nascentes, ciencia), `Jogo.painel()`, ações do painel (`ano:`, `toque:`) | `tg/painel.gd` (cumpre as 5 só com o dado real e confere as moedas; ano repetido conta uma vez), `tg/historia.gd` (39 missões), `python vozes.py` + `tg/voz.gd` (15 falas novas), `tg/ficha.gd` (agora também tira foto de nascentes e ciencia, os textos de fim mais longos) | painel ERROS 0; historia ERROS 0; voz ERROS 0; ficha: o texto cabe (conferido na foto) |
| Vegetação guiada pelo dado real: `guia/itaitu.py` multiplica a chance de árvore, cacto e samambaia pela classe de 2025 (mata 1,6; cerrado 0,82; pasto 0,35). Só `plantas` mudou no `mapa.json` (12.157 → 11.921). `espalha.gd` refeito (mesmos 14 bichos e 55 lixos, posições novas longe dos troncos) | `tg/area.gd`, `tg/historia.gd`, `tg/joga.gd`, `tg/resto.gd` + fotos antes/depois em mata, cerrado e pasto | ERROS 0 nos quatro; árvores por 100 células: mata 32, cerrado 24, pasto 11 (antes 28 nas três) |
| `guia/dados.py` estava desatualizado: a correção 0.6.2 (placas queimada_2 e queimada_4) só estava no JSON, e rodar o `dados.py` a desfazia. Corrigido no gerador, que também passou a ter as 5 missões do painel | rodar `itaitu.py` e `dados.py`: o `historia.json` sai igual e o `missoes.json` com o mesmo conteúdo | conferido |
| `tg/roda.sh` mostrava só 90 linhas e escondia o "ERROS" do `historia.gd` (92 linhas) | agora 300 | — |
| 0.7.0 homologação: versão 0.7.0, código 16; `assets/environment/.gdignore` (fontes fora do pacote); salvar e carregar no meio de missão do painel | `tg/painel.gd` (salvo e carregado) + `bash aab.sh` | ERROS 0; AAB 132 MB assinado ("jar verified"), com `data/territorio.*` e sem `assets/environment`. Neste PC o Gradle precisa de `JAVA_TOOL_OPTIONS=-Djdk.net.unixdomain.tmpdir=C:/Users/Lucivaldo` (a pasta Temp recusa o socket local do Java) |
