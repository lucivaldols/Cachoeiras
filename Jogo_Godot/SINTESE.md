# Síntese do trabalho — Caça às Cachoeiras

Jogo de educação ambiental em Itaitu (Jacobina-BA), feito no Godot 4.7, com visual parecido com o Roblox. Roda no PC e no celular.

## Versões feitas

| Versão | O que entrou |
|---|---|
| 0.4.x | Botões do carro organizados (acelera/freia num lado, direção no outro). Menu único que abre com mochila, álbum, rádio e configurações. Moradores andando na rua. Volume de música, efeitos e ambiente no menu. Ruas com medida padrão, guias e calçada 10 cm acima. |
| 0.4.3 | Paralelepípedo só dentro das guias. Praça corrigida. Rádio continua tocando fora do carro. Golpe em área. Chefe Fogo mais fraco. Cada missão de chefe tem de 3 a 5 chefes nos extremos do mapa. Todos os personagens dividem as mesmas missões. |
| 0.4.4 | As 16 missões terminam ensinando um fato de Itaitu tirado dos dois documentos históricos. |
| 0.5.0 | 18 missões novas do roteiro (34 no total), 5 personagens novos, lugares com placa, rapadura e beiju na loja, muda que nasce onde o fogo queimou, rádio comunitária com voz do Gemini. |

## Os documentos usados

- *História Geoambiental de Itaitu* (Adonai Zanoni): pedras de 2,6 bilhões de anos, ouro, megafauna, três biomas, castelo d'água.
- *Do Riachão a Itaitu* (Valter Oliveira e Verusa Sá): povos indígenas, Riachão, freguesia, festas, saberes, quilombos.
- O roteiro completo, com página de cada fato, está em `ROTEIRO.md`.

## Decisões combinadas

- Nenhuma missão é removida; todos os personagens fazem todas.
- Personagens novos são **inspirados** em pessoas reais da vila, com nomes do jogo (nome real só com autorização da família).
- Capítulos sobre povos indígenas e quilombolas: visita de memória, sem luta. Mostrar o texto às comunidades antes de lançar.
- Testes: rodar só o que a mudança toca (ver `TESTES.md`).
- Voz do rádio: Gemini (voz Aoede, pt-BR), no lugar da voz do Windows, que soava robótica. Script: `guia/radio/fala_gemini.py`.

## Ainda falta (do roteiro)

- Livro da Pedra Grande no Álbum (uma página por capítulo).
- Quiz no rádio ou com um personagem.
- Minijogo da Dança de Fitas e o esqueleto da preguiça gigante na gruta.
- Voz para as falas dos personagens (hoje só o rádio fala).
