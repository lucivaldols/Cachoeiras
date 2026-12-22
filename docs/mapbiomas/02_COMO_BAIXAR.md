# Como baixar os mapas do MapBiomas para o jogo

Plataforma: https://plataforma.brasil.mapbiomas.org

Os nomes dos botões podem mudar um pouco de uma versão para outra da plataforma. Se algum não bater, me mande um print que eu ajusto o passo.

## Onde salvar
Crie esta pasta e salve tudo nela:
`C:\Users\Lucivaldo\Downloads\mapbiomas_itaitu\`

Não precisa renomear. Só confira se o ano aparece no nome do arquivo (por exemplo `..._2024.tif`). Se não aparecer, renomeie colocando o ano.

## Área
Escolha o território **município de Jacobina (BA)**. A vila fica dentro dele, e eu recorto Itaitu depois.
Se a plataforma deixar desenhar um retângulo, use estes limites, que já têm uma margem de 300 m:
- Norte: −11,330
- Sul: −11,345
- Oeste: −40,500
- Leste: −40,481

## 1. Cobertura e uso da terra (Coleção 11)
Menu **Cobertura** → território Jacobina → baixar o mapa (GeoTIFF) de cada ano:

| Ano | Para quê |
|---|---|
| 1985 | primeiro ano da série |
| 1995 | |
| 2005 | |
| 2015 | |
| 2024 | ano mais recente |

Se der para baixar todos os anos de 1985 a 2024, melhor ainda: o painel do jogo fica com a série completa.

## 2. Fogo (MapBiomas Fogo, a coleção mais recente)
Menu **Fogo** → território Jacobina → baixar em GeoTIFF:
- **Frequência de fogo** do período inteiro (1985 até o último ano). Ponha `frequencia` no nome do arquivo.
- **Ano da última ocorrência de fogo**. Ponha `ultimo` no nome.
- Se der: as cicatrizes anuais dos mesmos anos da cobertura. Ponha `fogo` e o ano no nome.

## Depois de baixar
É só me avisar. Eu rodo `guia/geo/mapbiomas.py`, que:
1. lê cada arquivo e confere a área e a projeção;
2. recorta Itaitu e encaixa no mapa do jogo, com o mesmo encurtamento do oeste e do norte;
3. grava as máscaras pequenas em `Jogo_Godot/assets/environment/itaitu/`;
4. grava a ficha de cada camada (fonte, coleção, ano, resolução, licença CC BY 4.0, data do download).

Os arquivos originais ficam em Downloads e não entram no jogo.

## Crédito obrigatório (CC BY 4.0)
No jogo e na documentação, este crédito precisa aparecer:
"Projeto MapBiomas – Coleção 11 da Série Anual de Mapas de Cobertura e Uso da Terra do Brasil" e "MapBiomas Fogo", com o link https://brasil.mapbiomas.org.

## Atualização de 21/12/2026: o que foi baixado e como

- **Cobertura:** Coleção 11, 30 m, todos os anos de **1985 a 2025** (41 mapas), num pedido só, para o distrito de Itaitu (IBGE 291750815).
- **Fogo:** MapBiomas Fogo Coleção 5.1, camada "Anual", de 1985 a 2025. A plataforma aceita **no máximo 20 anos por pedido**, por isso foram 3 pedidos. Em 16 anos ela informa "sem dado", ou seja, **nenhuma cicatriz de fogo mapeada no distrito**. Esses anos ficam em `metadata/indice.json`, no campo `fogo_anos_sem_cicatriz`.
- A **frequência** e o **último ano de fogo** são calculados pelo `mapbiomas.py` a partir dos mapas anuais. A ficha de cada um avisa que é um cálculo do jogo, não um produto pronto do MapBiomas.
- Na tela: Downloads → "Gerar mapa personalizado (GeoTiff)" → Território "Itaitu" → Tema → Ano → Revisão → Finalizar. Para baixar, use "Opções da análise" → "Baixar (.TIFF)". Vem um ZIP com os `.tif`.
- **Processar:** `py -X utf8 -I guia/geo/mapbiomas.py <pasta da cobertura> <pasta do fogo> --fogo-anos 1985-2025`

## Curvas de nível

- **Fonte:** Copernicus DEM GLO-30 (ESA). É livre e não pede cadastro. Bloco `Copernicus_DSM_COG_10_S12_00_W041_00_DEM.tif` (42 MB), em https://copernicus-dem-30m.s3.amazonaws.com/
- **Processar:** `py -X utf8 -I guia/geo/curvas.py [arquivo.tif] [equidistância]`. Grava curvas de 10 m, com mestras a cada 50 m, em `Jogo_Godot/assets/environment/itaitu/terrain/`.
- É um modelo de **superfície**: a cota inclui a altura das copas e dos telhados. Ficou em média 2 m acima do relevo que o jogo já usa (`dem.npz`).
