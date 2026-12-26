# Plano: missões viram RPG de aventura (26/12/2026)

Base: a proposta "Itaitu — Os Guardiões da Serra" (analisou só o relatório `MISSOES.md`), conferida aqui contra o código do jogo.
Regra: atualização aos poucos, sem refazer o sistema; os 93 ids ficam; quem já tem progresso salvo não perde nada.

## O que o jogo já tem (não precisa fazer de novo)
| Pedido da proposta | No código hoje |
|---|---|
| Indicador de destino no minimapa | Já existe: feixe de luz no alvo + alfinete no minimapa (`guia_missao.gd`, `minimapa.gd`) |
| Tela de missões | Existe, mas só lista as ativas (`hud.gd` `abrir_missoes`) |
| Ação que muda o mundo | Já começou: muda nativa nasce onde o jogador plantou (`principal.gd` `_mudas`); lixo catado some |
| Rádio | Existe com boletins (`radio.gd` `_boletins`): dá para anunciar eventos |
| Painel Ambiental com anos e camadas | Existe (`painel_ambiental.gd`, missões `ano:` e `toque:`) |
| Objetivo retroativo | Só 3 tipos contam o que já foi feito ao aceitar (foto, lixo, rádio), de propósito (`jogo.gd` `aceitar`) |

## O que falta (confirmado no código)
- Missão tem 1 etapa só: 1 tipo, 1 alvo, 1 contador (`d.missoes[id] = {estado, n, vistos}`).
- `requer` aceita uma missão só.
- O jogador não escolhe qual missão seguir: o guia escolhe sozinho (`guia_missao.gd` `_escolher`).
- Sem categoria (principal/extra), capítulo, reputação, diálogo com escolha, eventos no mundo.
- 62 de 93 missões (67%) são só "chegar ao lugar".

## Fases
**Fase 1 — motor das missões (1 APK, compatível com o salvo)**
1. `etapas` opcional em `missoes.json`: lista de passos (`falar` com o NPC, `local`, `foto` no lugar, `coleta`, `entregar`...). Missão sem `etapas` funciona como hoje. O salvo ganha `etapa` (índice); salvo antigo continua valendo.
2. `requer` aceita lista (todas concluídas).
3. Campos `categoria` (principal, secundaria, cultural, exploracao, diaria) e `capitulo` (1–6).
4. Campo `conta_antes` (sim/não) no lugar da regra fixa dos 3 tipos.
5. Rastrear: na tela de missões, botão "Seguir esta"; o feixe e o minimapa vão para ela (`d.rastreada`).
6. Diário de missões novo (abas Todas / Principal / Extras, lista de objetivos com ✓, recompensa), pensado para o toque no Android.
7. Converter 6 missões-vitrine em várias etapas, só com ações que o jogo já tem: O mistério da nascente, Trilha limpa, Olho de brigadista, Amigos da serra, O Mapa da Memória, Feira na praça.
8. `audita_missoes.py` passa a conferir etapas, requer em lista e missão que nunca abre.

**Fase 2 — reputação e mundo que muda**
- 5 reputações (Pesquisador, Protetor da floresta, Condutor, Guardião da cultura, Amigo da comunidade), somadas pela categoria das missões concluídas; cada faixa libera item na loja, roupa ou missão especial.
- Mundo: cachoeira com lixo fica limpa depois do mutirão; muda plantada cresce com os dias; barraca da feira aparece depois de ajudar a vendedora.

**Fase 3 — eventos no mundo aberto**
- Sorteio de evento a cada poucos minutos perto do jogador: turista perdido, árvore caída na estrada, lixo na cachoeira, alerta de fogo (simulado), bicho avistado, feira na praça, chuva fecha trilha.
- A rádio anuncia o evento; o feixe mostra onde é.

**Fase 4 — campanha e minijogos**
- 6 capítulos usando as 93 missões (cada missão ganha `capitulo`); tela de capítulo com abertura curta.
- Diálogo com opções de resposta (escolha muda a fala e a reputação).
- Minijogos: dança de fitas (ritmo de toque), separar resíduos, carga do tropeiro (dirigir até a vila sem derrubar), linha do tempo do Mapa da Memória.

## Cuidados
- Testar só o que mudou (regra dele); salvo de jogador antigo carregado no teste da Fase 1.
- Textos de fato histórico ou ambiental novos: conferir com ele antes de publicar.
- Cada fase sai como APK de teste antes da Play Store.
