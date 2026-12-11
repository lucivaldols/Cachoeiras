# Caça às Cachoeiras: Itaitu

**Explore, descubra e preserve.** Um jogo 3D de aventura e educação ambiental passado em Itaitu, distrito de Jacobina, na Bahia, a "terra das cachoeiras". Você anda pela vila, conversa com os moradores, cumpre missões e aprende a história e a natureza do lugar.

Feito no **Godot 4.7**, roda no **PC (Windows)** e no **celular (Android)**.

![Menu principal](docs/menu_01_principal.jpg)

| Personagem | Garagem |
|---|---|
| ![Personalizar personagem](docs/menu_03_personagem.jpg) | ![Garagem](docs/menu_04_garagem.jpg) |

## Jogar

- **Android:** o jogo está em teste fechado na Google Play. Para entrar, cadastre-se em <https://cachoeiras.lslabsistema.com.br> e depois abra <https://play.google.com/apps/testing/org.itaitu.cacaascachoeiras> com a mesma conta Google.
- **PC:** baixe o projeto e dê dois cliques em `Jogo_Godot/Jogar.bat`, ou abra no Godot (veja abaixo).

## O que tem no jogo

- **A vila de Itaitu em 3D**, montada a partir do mapa real: ruas, praça, igreja, casas, trilhas, nascentes e cachoeiras.
- **34 missões** que terminam ensinando um fato de Itaitu, tirado de dois livros sobre a história da vila.
- **Moradores que falam**, com voz, missões e curiosidades. Os personagens são inspirados em pessoas da vila, com nomes do jogo.
- **Lugares com placa**: ao chegar, cada um ensina algo (garimpo velho, quartzito, gruta dos ossos, nascentes e outros).
- **Bichos da região** para registrar no Álbum, e chefes para enfrentar: escorpiões, javalis e focos de fogo na serra.
- **Carros para dirigir**, com garagem de 4 modelos e **rádio** (forró, aventura, natureza, rádio comunitária da vila e as suas músicas).
- **Loja** com frutas, rapadura, beiju e kits. No celular, um vídeo opcional na loja dá 60 moedas.
- **Personalização** do personagem e controles por toque no celular.

Controles e o que muda em cada arquivo: [`Jogo_Godot/LEIA-ME.md`](Jogo_Godot/LEIA-ME.md).

## Abrir e rodar o projeto

1. Instale o [Godot 4.7](https://godotengine.org/) (versão padrão, sem .NET).
2. No Godot, importe `Jogo_Godot/project.godot` e aperte **F5**.

A primeira importação demora alguns minutos, porque o Godot recria a pasta `.godot`.

### Gerar o APK ou o AAB (Android)

Os scripts ficam em `guia/` e rodam no Git Bash. Eles precisam dos modelos de exportação do Godot 4.7.2 e do Android SDK.

```bash
cd guia
bash apk.sh       # APK de teste, assinado com a chave de depuração
bash aab.sh v/CacaAsCachoeiras.aab   # AAB da Play Store, assinado com a chave de upload
```

A chave de upload e a senha **não ficam no repositório**: o `aab.sh` lê os dois de uma pasta fora do projeto. Sem essa pasta, gere só o APK de teste.

## Como o projeto está organizado

| Pasta | O que tem |
|---|---|
| `Jogo_Godot/scenes`, `scripts` | Cenas e código do jogo (GDScript) |
| `Jogo_Godot/data` | Falas, missões, bichos, loja e caminhos em JSON, fáceis de editar |
| `Jogo_Godot/assets`, `audio`, `textures` | Modelos 3D, vozes, músicas e texturas |
| `Jogo_Godot/addons/admob` | Plugin de anúncios Poing Godot AdMob |
| `guia/` | Scripts em Python que geram o mapa, a vila, os modelos, as missões e o rádio |
| `guia/tg` | Testes do jogo |
| `docs/` | Imagens deste README |

Documentos do projeto:
- [`ROTEIRO.md`](Jogo_Godot/ROTEIRO.md): as missões e a página do livro de onde vem cada fato.
- [`SINTESE.md`](Jogo_Godot/SINTESE.md): resumo das versões e das decisões combinadas.
- [`TESTES.md`](Jogo_Godot/TESTES.md): o que foi testado em cada versão.

## Testes

Cada teste abre o jogo, faz uma ação, confere o resultado e tira fotos em `guia/v/g`:

```bash
cd guia
T=120 bash tg/roda.sh loja_video.gd
```

O teste termina com `ERROS 0` quando tudo passa. Rode só os testes da parte que você mudou.

## Fontes e créditos

- *História Geoambiental de Itaitu*, de Adonai Zanoni.
- *Do Riachão a Itaitu*, de Valter Oliveira e Verusa Sá.
- Ruas: © colaboradores do [OpenStreetMap](https://www.openstreetmap.org/copyright) (ODbL). Construções: Microsoft (ODbL). Relevo: Terrain Tiles.

Feito por **LSLab Sistemas**: <https://cachoeiras.lslabsistema.com.br>
