# Itaitu Território Vivo: dossiê para o Prêmio MapBiomas

Jogo: **Caça às Cachoeiras** (LSLAB Sistemas), Itaitu, Jacobina, Bahia.
Versão com os dados: **0.7.0** (homologação, código 16). Documento de 21/12/2026.

> **Aviso de uso dos dados.** O jogo usa dados abertos do MapBiomas sob a licença CC BY 4.0. O MapBiomas não fez, não patrocinou e não certificou o jogo.
> Antes de inscrever, confira no regulamento oficial do prêmio a categoria, o prazo e os campos da ficha de inscrição. Este dossiê não substitui o regulamento.

## 1. O produto original

Caça às Cachoeiras é um jogo 3D para Android, feito no Godot 4.7, que se passa na vila de Itaitu e na trilha até a cachoeira.

- **Geografia real:** ruas do OpenStreetMap, casas da Microsoft e relevo real.
- **Conteúdo:** 34 missões sobre a história, a cultura e a natureza do lugar, um álbum de bichos e personagens da comunidade.
- **Estado:** em teste fechado na Play Store desde a 0.6.0, com 51 testadores; a 0.6.2 é a versão atual nesse teste.

## 2. O que a versão 0.7.0 traz de novo

| Novidade | O que a pessoa vê | Arquivos |
|---|---|---|
| Painel Ambiental de Itaitu | Abre pelo Menu ou pelo mapa grande e mostra o território de 1985 a 2025, ano por ano. Tem quatro camadas: cobertura do solo, cicatriz de fogo, curvas de nível, e água e trilha. Mostra as porcentagens de cada ano e, ao tocar no mapa, o que existe naquele ponto | `scripts/ui/painel_ambiental.gd`, `scripts/ui/mapa_ambiental.gd` |
| Dados do território dentro do jogo | 41 anos de cobertura, 25 anos de fogo, frequência de fogo, último ano de fogo e 42 curvas de nível, em 23 KB | `data/territorio.json`, `data/territorio.bin`, `scripts/world/territorio.gd` |
| 5 missões novas | Guardiões da Floresta, Floresta em Recuperação, Observadores da Paisagem, Proteção das Nascentes e Ciência Cidadã. Cada uma se cumpre só olhando e tocando o dado real | `data/missoes.json` (tipo `painel`) |
| Vegetação guiada pelo dado | No mundo 3D nascem mais árvores onde o MapBiomas mostra mata e menos onde mostra pasto | `guia/itaitu.py` |
| Selo de origem | O painel mostra o selo "Dado real · MapBiomas, ano X" e as fontes no rodapé. O que o jogo inventa, como o chefão Fogo da Serra, a fala chama de jogo | painel e falas das missões |

## 3. Fontes de dados

| Dado | Fonte | Como foi obtido |
|---|---|---|
| Cobertura e uso da terra, 1985 a 2025 | Projeto MapBiomas, Coleção 11 de Cobertura e Uso da Terra (30 m) | Plataforma MapBiomas, território "Itaitu" (distrito IBGE 291750815). Exportado em 21/12/2026 |
| Cicatrizes de fogo anuais, 1985 a 2025 | Projeto MapBiomas, Coleção 5.1 do MapBiomas Fogo | Plataforma MapBiomas, mesmo território, em três pedidos, porque a plataforma aceita até 20 anos por pedido |
| Relevo e curvas de nível | Copernicus DEM GLO-30 © DLR e.V. 2010-2014 e © Airbus Defence and Space GmbH 2014-2018, fornecido no âmbito do COPERNICUS pela União Europeia e ESA | Bloco S12 W041, do repositório público da AWS |

Crédito exibido no jogo:

> Projeto MapBiomas – Coleção 11 de Cobertura e Uso da Terra e Coleção 5.1 do MapBiomas Fogo, https://brasil.mapbiomas.org (CC BY 4.0)

O passo a passo do download está em [02_COMO_BAIXAR.md](02_COMO_BAIXAR.md).

## 4. Método

1. **Download:** GeoTIFFs no sistema EPSG 4326, com pixels de cerca de 30 m, um por ano.
2. **Leitura:** `guia/geo/mapbiomas.py` lê os arquivos com um decodificador próprio. Também confere os nomes das classes da Coleção 11 e gera as imagens e os metadados de cada ano em `Jogo_Godot/assets/environment/itaitu/`.
3. **Ajuste ao mapa do jogo:** `guia/geo/territorio.py` leva cada célula do MapBiomas para a grade do jogo, com células de 6 m. Usa a mesma função que já encurta o oeste e o norte do mapa, por isso o painel avisa que as distâncias não são exatas. Nada é suavizado: no painel, cada quadrado continua sendo uma célula de 30 m.
4. **Curvas de nível:** `guia/geo/curvas.py` traça uma curva a cada 10 m e destaca uma a cada 50 m. Comparado ao relevo que o jogo já usava, a diferença média foi de 2,0 m. O GLO-30 é um modelo de superfície, então inclui copas de árvores e telhados.
5. **Fogo:** a frequência e o último ano de fogo são **calculados pelo jogo** a partir das cicatrizes anuais. Não são produtos prontos do MapBiomas, e os metadados dizem isso.
6. **Anos sem cicatriz:** quando a plataforma não tem cicatriz mapeada no distrito num ano, o painel diz "nenhuma cicatriz de fogo mapeada no distrito de Itaitu". Foram 16 anos: 1985, 1988, 1989, 1990, 1995, 1998, 1999, 2006, 2008, 2014 e 2017 a 2022.
7. **Números das falas:** todos foram calculados a partir dos próprios arquivos. As cores do painel são do jogo, não a paleta oficial.

Para refazer tudo: `py -X utf8 -I guia/geo/mapbiomas.py <pasta cobertura> <pasta fogo> --fogo-anos 1985-2025`, depois `guia/geo/curvas.py`, `guia/geo/territorio.py`, `guia/itaitu.py` e `guia/dados.py`.

## 5. O que os dados mostram (área do mapa do jogo)

| Ano | Vegetação nativa | Pasto | Área urbana |
|---|---|---|---|
| 1985 | 42,9% | 52,9% | 0% |
| 2005 | 79,4% | 11,1% | 9,5% |
| 2015 | 89,9% | 0,3% | 9,8% |
| 2025 | 81,8% | 2,8% | 15,4% |

- A vegetação voltou em 47,6% do mapa: lugares que eram pasto ou uso em 1985 e eram vegetação nativa em 2015.
- O distrito teve cicatriz de fogo em 25 dos 41 anos. Na área do mapa do jogo, só em 2012, em 0,7% da área.
- **Ponto a conferir com a comunidade:** em 1985 o dado não mostra a vila como área urbana. É preciso ouvir os moradores antes de usar essa informação em sala de aula.

## 6. Capturas

| Arquivo | O que mostra |
|---|---|
| `capturas/01_painel_2025.png` | Painel em 2025, com cobertura, curvas, trilha e números |
| `capturas/02_painel_2012_fogo.png` | 2012, o ano com cicatriz de fogo na área do jogo |
| `capturas/03_painel_1985.png` | 1985, com pasto em mais da metade da área |
| `capturas/04_missao_floresta_em_recuperacao.png` | Missão em andamento, em 2015 |
| `capturas/05_vegetacao_antes_depois.jpg` | Mundo 3D antes e depois da vegetação guiada pelo dado |
| `capturas/06_dados_processados.png` | Os dados processados lado a lado |

**Vídeo:** ainda não feito. Sugestão: 60 a 90 s de gameplay abrindo o painel, mudando o ano e cumprindo uma missão, com os créditos na tela.

## 7. Testes

Seguimos a regra do projeto: só se testa o que mudou. O registro completo está em `Jogo_Godot/TESTES.md`.

- **`tg/painel.gd`:**
  - os dados carregam;
  - o painel cabe na tela em 720 e em 600 de altura;
  - a troca de ano e o toque no mapa funcionam;
  - as 5 missões se cumprem só com o dado e pagam as moedas certas;
  - um ano repetido não conta duas vezes;
  - salvar e carregar no meio da missão mantém o andamento.
- **`tg/historia.gd`:** confere as 39 missões.
- **`tg/voz.gd`:** confere que toda fala tem áudio, inclusive as 15 falas novas.
- **`tg/ficha.gd`:** confere que os textos novos cabem no cartão.
- **`tg/botoes.gd`, `tg/area.gd`, `tg/joga.gd` e `tg/resto.gd`:** passaram depois das mudanças no menu e no mundo.
- **Resultado:** nenhum erro em todos.
- **Falta:** medir o desempenho num celular de verdade. Isso será feito pelos testadores na faixa de teste fechado.

## 8. Uso em educação ambiental

- **Ler mapa e escala:** o que é uma célula de 30 m, curvas de nível e altitude.
- **Mudança no tempo:** comparar 1985, 2005 e 2025 e conversar com os mais velhos sobre o que mudou.
- **Fogo:** a diferença entre o fogo do jogo e o fogo real, e por que ligar 193.
- **Nascentes:** a relação entre mata, encosta e água.
- **Ciência cidadã:** os mapas são abertos, e qualquer pessoa pode abrir Itaitu na plataforma MapBiomas e conferir.

Sugestão de aula de 50 minutos: 10 minutos de jogo livre, 20 minutos com as missões do painel em duplas e 20 minutos de roda de conversa com um morador.

## 9. Como replicar em outro território

1. Na plataforma MapBiomas, escolha o território (município, distrito ou área) e exporte a cobertura (Coleção 11) e o fogo anual (Coleção 5.1), até 20 anos por pedido de fogo.
2. Baixe o bloco do Copernicus GLO-30 que cobre a área.
3. Troque em `guia/geo/geo.py` a origem (latitude e longitude) e o tamanho do mapa.
4. Rode os scripts da seção 4. O painel e as missões leem os arquivos gerados, sem precisar mudar o código.
5. Reescreva as falas das missões só com números conferidos nos novos dados.

## 10. Cuidados

- Nunca dizer que o MapBiomas fez, apoiou ou certificou o jogo.
- Dado real e simulação ficam separados: o selo "Dado real" aparece só no painel.
- Conteúdo sobre povos indígenas e quilombolas passa pela comunidade antes de publicar.
- A resolução é grossa para uma área de cerca de 1,4 km × 1,0 km. O painel mostra quadrados, sem fingir detalhe.
