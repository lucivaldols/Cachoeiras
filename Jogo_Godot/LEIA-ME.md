## Novidades da 0.5.3
- O rádio é do carro: ao sair do carro (ou voltar ao menu) ele desliga sozinho.
- Pontos de missão sem curiosidade não mostram mais uma ficha muda: o final da missão, com voz, entra na hora.

## Novidades da 0.5.2
- Menu principal novo: cenário 3D da cachoeira ao fundo, logo de madeira, botões Jogar, Personalizar personagem, Garagem e Configurações.
- Tela Iniciar aventura na vila: Novo jogo (pede confirmação se já existe progresso), Continuar, Escolher personagem e Servidor (em breve).
- Personagem: girar arrastando e ver as animações (andar, correr, pular, acenar).
- Garagem: escolha entre 4 carros; o escolhido fica parado perto da praça.
- Configurações: volume de música, efeitos, ambiente e vozes.

## Novidades da 0.5.1
- Os personagens falam: conversas, missões e finais têm voz (vozes neurais grátis da Microsoft). As curiosidades dos lugares e dos bichos são contadas pelo personagem que você joga. Música e rádio abaixam durante a fala; nova barra "Vozes" no menu.
- Chefe vencido some de vez; 3 s depois o próximo aparece em outro ponto, marcado no mapa.
- Ginásio refeito: fora da rua, piso de quadra com linhas e mureta clara com entradas.
- Vistoria: placas e pessoas saíram do meio da rua e da trilha.

# Caça às Cachoeiras

Versão 0.5.0, feita no Godot 4.7.

Novidades da 0.5.0:
- 18 missões novas do roteiro de Itaitu (34 no total), com 5 personagens novos: Contadora de histórias, Dona da Palha, Mestre das Fitas, Raizeira e Seu Guardião.
- Lugares com placa (igreja, placas da praça, nascentes, garimpo velho, quartzito, gruta dos ossos e outros); cada um ensina um fato ao chegar.
- Rapadura e beiju na loja. Muda nativa nasce onde o fogo queimou.
- Rádio Comunitária com voz nova, mais natural (Gemini).
- Veja `SINTESE.md` e `TESTES.md`.

Novidades da 0.4.4:
- As 16 missões terminam ensinando um fato de Itaitu tirado dos documentos históricos (veja `ROTEIRO.md`).

Novidades da 0.4.3:
- O paralelepípedo fica só entre as guias; a frente das casas é calçada até a parede.
- A praça vai até a guia da rua, com lajes e meio-fio limpos.
- O rádio continua tocando quando você sai do carro.
- O golpe acerta todos os bichos em volta, com uma onda amarela.
- Fogo da Serra mais fraco: menos vida, mais lento e só 2 brasas por golpe.
- Cada missão de chefão tem vários chefões longe da vila: 3 escorpiões, 4 javalis e 5 focos de fogo. Os ajudantes só aparecem quando você chega perto. Os lugares ficam em `guia/geo/chefes_lugares.py`.
- Todos os personagens usam as mesmas missões: dá para trocar de personagem em "Continuar" sem perder nada.

## Como jogar

Dê dois cliques em `Jogar.bat`. Para mexer no jogo, abra `project.godot` no Godot e aperte F5.

| Ação | Teclado |
|---|---|
| Andar | W A S D ou setas |
| Olhar | mouse |
| Correr | Shift |
| Pular, subir na água | Espaço |
| Conversar, recolher, registrar, entrar e sair do carro | E |
| Trocar entre 1ª e 3ª pessoa | V |
| Atacar | clique do mouse ou F |
| Grito (30 de mana) | Q |
| Escudo (40 de mana) | R |
| Comer fruta / beber / usar kit | 1 / 2 / 3 |
| Mochila / Álbum / Mapa / Rádio / Pausa | B / Tab / M / N / Esc |
| Dirigir | W acelera, S freia e dá ré, A e D viram |

No carro: chegue perto de um carro parado e aperte Usar (E). No celular aparecem setas de volante na esquerda e os pedais Acelerar e Freio/Ré na direita; Sair fica acima dos pedais.
Dois carros dão a volta no quarteirão sozinhos e param quando tem gente na frente.

Rádio: botão Rádio, no alto. Rádio Itaitu (forró), Aventura, Natureza, Comunitária (avisos da vila) e Livre.
A Rádio Livre toca as músicas mp3, ogg ou wav que já estão nas pastas Música e Download do aparelho;
no celular, o Android pede permissão na primeira vez. Arquivos acima de 200 MB ficam de fora.

Mochila, Álbum, Rádio e Pausa ficam dentro do botão Menu, embaixo do mapa.
Na Pausa há barras de volume para Música (rádio e paredão), Efeitos e Ambiente.
Moradores andam pelas calçadas (caminhos em `data/carros.json`, "passeios", feitos por `guia/geo/passeios.py`); chegue perto e aperte Usar para cumprimentar.

No celular aparecem um joystick e botões. No computador, dá para ver como fica em Pausa > Botões na tela.

## Onde mudar cada coisa

| Quero mudar | Arquivo |
|---|---|
| Falas das pessoas | `data/npcs.json` |
| Missões e prêmios | `data/missoes.json` |
| Textos dos bichos | `data/animais.json` |
| Preço e força dos itens da loja | `data/loja.json` |
| Chefões: vida, dano e lugar | `data/chefes.json` |
| Ajudantes dos chefões | `AJUDANTES` e `_ajudante()` em `scripts/principal.gd` |
| Bichos e lixo espalhados pela mata | `data/espalhados.json` (gerado por `guia/tg/espalha.gd`) |
| Carros parados e voltas das ruas | `data/carros.json`; modelos em `assets/carros/` (`guia/carros.py`) |
| Velocidade dos carros | começo de `scripts/items/carro.gd` |
| Estações e músicas do rádio | `scripts/core/radio.gd` e `audio/radio/` (músicas feitas por `guia/radio/`) |
| Dano dos bichos bravos | `data/animais.json`, em "perigo" |
| Fôlego de corrida e poderes | começo de `scripts/player/jogador.gd` |
| Sons | `audio/` (mantenha o mesmo nome) |
| Velocidade, pulo, câmera | `scripts/player/jogador.gd` |
| Telas | `scripts/ui/` |
| Mundo | `scripts/world/mundo.gd` |

O progresso é salvo sozinho a cada 10 segundos e ao sair.

## Origem do mapa

Ruas: colaboradores do OpenStreetMap (ODbL). Construções: Microsoft (ODbL). Relevo: Terrain Tiles.
Ruas com medida padrão: principal com leito de 7 m e calçadas de 1,5 m; secundária com leito de 5,5 m e calçadas de 1,2 m;
leito de paralelepípedo 10 cm abaixo da calçada, com guia de concreto (`guia/geo/ruas_padrao.py`). As ruas do OpenStreetMap foram
movidas para o meio das casas; onde não cabia, a casa perdeu o pedaço que entrava na calçada. Depois de refazer o mapa, rode `guia/geo/refaz_carros.py`.
Esses créditos aparecem na tela inicial e precisam continuar lá. Nada foi copiado do Google Maps.
As fotos da vila serviram de referência para as cores e fachadas.

## Aplicativo de Android

O APK fica em `APK/Caca_as_Cachoeiras.apk`. Para gerar outro: Godot > Projeto > Exportar > Android.
Ele é assinado com a chave de testes. Para a Play Store será preciso criar uma chave própria.
