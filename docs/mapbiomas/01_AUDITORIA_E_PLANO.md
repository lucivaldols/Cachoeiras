# Itaitu Território Vivo: auditoria e plano

Projeto: Caça às Cachoeiras (LSLAB Sistemas). Branch: `feature/mapbiomas-itaitu`, criado a partir do `main` (0aa5949, versão 0.6.2).
A versão em teste na Play Store (0.6.2, código 15) não é alterada por este trabalho.
Data da auditoria: 21/12/2026.

## 1. Auditoria do projeto atual

| Item | O que existe |
|---|---|
| Motor | Godot 4.7, renderizador GL Compatibility (bom para Android fraco) |
| Versão | 0.6.2, código de versão 15, pacote `org.itaitu.cacaascachoeiras` |
| Cena principal | `scenes/main.tscn` → `scripts/principal.gd` |
| Mundo | `scripts/world/mundo.gd` (794 linhas). Terreno em grade de 441 × 381 pontos, passo de 2 m (`data/terreno.bin`), pintura do chão (`pintura.bin`, `textures/pintura.png`), blocos de 40 m que carregam e descarregam com a distância, três níveis de detalhe para árvore (detalhada, simples, só copa), capim por bloco, modo `Jogo.leve` para celular fraco |
| Vegetação | Lista de plantas por modelo em `data/mapa.json` (`plantas`) e `espalhados.json`, geradas em Python (`guia/itaitu.py`, `guia/mapa.py`) |
| Água | Riacho, nascente, poços e cachoeira em `mapa.json`; shaders `agua`, `cascata` |
| Geografia | **Já é real.** `guia/geo/geo.py` liga o jogo ao mapa: origem em −11,3395 / −40,4880, x = leste, z = sul, em metros. Ruas do OpenStreetMap, casas da Microsoft, relevo do Terrain Tiles (`dem.npz`). O oeste e o norte são encurtados pela função `dobra()` para a cachoeira ficar perto da vila |
| Área real coberta | De −11,3332 a −11,3421 de latitude e de −40,4971 a −40,4843 de longitude: cerca de 1,4 km × 1,0 km |
| Missões | 34 em `data/missoes.json` (local, registro, coleta, compra, chefe, rádio, dirigir). Já existem: Chefão Fogo da Serra, Plantar onde queimou, Mutirão na floresta, Catálogo da serra, O mistério da nascente, Três mundos numa trilha |
| Personagens | Jogador, NPCs (`npcs.json`), passantes, bichos e chefões (`animais.json`, `chefes.json`), carros |
| Progresso | `user://progresso.json`, salvo a cada 10 s e ao sair (`scripts/core/jogo.gd`). Os testes usam outro arquivo |
| Anúncios | AdMob com recompensa (`scripts/core/anuncios.gd`), ainda com IDs de teste |
| Tamanho | APK de 229 MB. `assets/` 52 MB, `audio/` 37 MB |
| Testes | `TESTES.md` e scripts `guia/t_*.py` |

### O que isso muda no plano

1. Não é preciso georreferenciar o jogo: dá para levar qualquer ponto do jogo para latitude/longitude (`desdobra()` + `m2`) e ler o dado do MapBiomas ali.
2. A área é pequena para a resolução do MapBiomas: 30 m por célula dá **cerca de 47 × 33 células** em todo o mapa. Serve como máscara grossa (onde é mata, onde é pasto, onde queimou), nunca para decidir árvore por árvore. O plano respeita isso.
3. Como o oeste é encurtado, cada célula real do MapBiomas vira um retângulo menor no jogo. A máscara é gerada já deformada pela mesma função, para casar com o terreno.
4. Os dados cabem folgados: 40 anos × 47 × 33 células ≈ 62 mil bytes. O impacto no APK é desprezível.

## 2. Dados: o que existe e de onde vem

| Camada | Fonte | Período | Resolução | Licença | Situação |
|---|---|---|---|---|---|
| Cobertura e uso da terra | MapBiomas Brasil, Coleção 10 (Landsat) | 1985 a 2024 | 30 m | CC BY 4.0 | Disponível no Earth Engine (`projects/mapbiomas-public/assets/brazil/lulc/v1`) e para baixar em GeoTIFF na plataforma |
| Cicatrizes de fogo, frequência, ano do último fogo | MapBiomas Fogo, Coleção 5 | 1985 a 2025 | 30 m | CC BY 4.0 | Disponível no toolkit, no Earth Engine e para baixar |
| Relevo | Terrain Tiles (já usado). Alternativa: TOPODATA/INPE (30 m) | — | ~30 m | Livre | Já está no jogo |
| Ruas, trilhas, construções | OpenStreetMap (ODbL) e Microsoft (ODbL) | atual | vetor | ODbL | Já está no jogo |
| Rios e nascentes | OpenStreetMap + levantamento local; ANA (base hidrográfica) para conferir | — | vetor | Livre | Em parte no jogo; nascentes e cachoeiras precisam de conferência em campo |

Toda camada usada terá ficha em `Jogo_Godot/assets/environment/itaitu/metadata/` com fonte, coleção, ano, resolução, licença e data em que foi baixada.

**Lacuna principal:** os arquivos do MapBiomas precisam ser baixados por uma conta. Há dois caminhos:
- **A. Plataforma MapBiomas** (mais simples): desenhar o retângulo da área e exportar o GeoTIFF de cada ano. Pode pedir login.
- **B. Google Earth Engine**: um script recorta os 40 anos de uma vez. Exige uma conta do Earth Engine cadastrada (gratuita para uso não comercial e educativo).

Criar conta e aceitar termos é decisão do Lucivaldo. Eu preparo o script e o passo a passo.

## 3. Plano por fases

### Fase 1: auditoria e segurança (este documento)
- Branch próprio, versão estável preservada.
- Nenhum arquivo do jogo alterado nesta fase.

### Fase 2: dados reais de Itaitu
- `guia/geo/mapbiomas.py`: recorta os GeoTIFFs pelo retângulo da área (com margem de 300 m), reprojeta para as coordenadas do jogo com a mesma `dobra()` e grava:
  - `land_cover/cobertura_AAAA.png`: uma imagem pequena por ano, com o código da classe em cada célula.
  - `fire_history/fogo_frequencia.png` e `fogo_ultimo_ano.png`.
  - `metadata/*.json`: fichas das camadas, legenda das classes e anos disponíveis.
- Validação automática: confere tamanho, anos, códigos de classe válidos e se o centro da vila cai em área urbana.
- Agrupamento de classes para o jogo: formação florestal, savânica (caatinga arbórea), campestre/campo rupestre, afloramento rochoso, pastagem e agricultura, área urbana, água.

### Fase 3: integração no Godot
- `scripts/world/territorio.gd`: carrega as máscaras e responde "qual classe aqui, neste ano" e "quantas vezes queimou aqui".
- Vegetação guiada por dados: o gerador de plantas (`guia/itaitu.py`) passa a pesar cada espécie pela máscara (mata densa onde é floresta, arbusto onde é savana, capim e sempre-viva onde é campo, quase nada onde é pasto). A posição exata de cada árvore continua sorteada dentro da célula, porque 30 m não diz onde fica cada árvore.
- **Painel Ambiental de Itaitu** (nova tela, no estilo das telas atuais):
  - mapa da área com camadas que ligam e desligam: cobertura, fogo, água, trilhas;
  - legenda;
  - seletor de anos reais (por exemplo 1985, 1995, 2005, 2015, 2024), só com anos que existem nos dados;
  - números da área: % de vegetação nativa, área queimada ao menos uma vez.
- **Modo histórico no mundo 3D:** ao escolher um ano, o chão e a densidade das plantas mudam conforme a máscara daquele ano. Começa só no painel e no minimapa; no 3D, entra se o desempenho no Android aguentar.
- **Separar dado de simulação:** tudo que vier do MapBiomas aparece com o selo "Dado real · MapBiomas, ano X". O que for jogo (o chefão Fogo da Serra, o plantio da missão) aparece como "Simulação educativa".
- **Missões:** as 34 atuais ficam. Entram cinco novas, ligadas às que já existem:
  1. Guardiões da Floresta: estende "Chefão: Fogo da Serra" com o mapa real de fogo.
  2. Floresta em Recuperação: estende "Plantar onde queimou" com uma área que o dado mostra voltando a ser vegetação.
  3. Observadores da Paisagem: comparar dois anos no painel e achar a mudança.
  4. Proteção das Nascentes: estende "O mistério da nascente" com vegetação e relevo em volta da água.
  5. Ciência Cidadã: estende "Catálogo da serra" e "Amigos da serra".
- Os textos das missões só usam números conferidos nos dados.

### Fase 4: testes, versão de homologação e prêmio
- Testes só do que mudou, como já combinamos: mundo (carregamento, plantas, colisão), painel, missões novas, salvamento com os campos novos e desempenho antes e depois num celular Android.
- Versão de homologação 0.7.0 na faixa de teste fechado da Play Console; a 0.6.2 continua até a 0.7.0 ser aprovada pelos testadores.
- Documentação para o Prêmio MapBiomas (`docs/mapbiomas/`): produto original, histórico, o que é novo, fontes, método, capturas, vídeo, testes, uso em educação ambiental e como replicar em outro território. Sem dizer que o jogo foi feito ou certificado pelo MapBiomas.

## 4. Riscos e cuidados

- **Resolução:** 47 × 33 células é pouco; o painel deve mostrar as células como quadrados, sem fingir mais detalhe.
- **Área encurtada:** o mapa do jogo não é proporcional no oeste e no norte; o painel avisa isso.
- **Desempenho:** trocar a vegetação do mundo 3D por ano pode pesar no celular; por isso o 3D histórico vem por último e é opcional.
- **Conteúdo cultural:** missões que tocam povos indígenas e quilombolas continuam passando pela comunidade antes de publicar.
- **APK:** já está em 229 MB; os dados novos somam menos de 1 MB.

## Fontes consultadas
- [MapBiomas Land Use and Land Cover - Brazil (Earth Engine)](https://developers.google.com/earth-engine/datasets/catalog/projects_mapbiomas-public_assets_brazil_lulc_v1)
- [Como baixar mapas na plataforma MapBiomas](https://brasil.mapbiomas.org/wp-content/uploads/sites/4/2025/10/how_to_download_maps_MapBiomas_platform_PT_EN_v4.pdf)
- [MapBiomas Fogo](https://brasil.mapbiomas.org/en/mapbiomas-fogo/)
- [Código de legenda Fogo, Coleção 5](https://brasil.mapbiomas.org/wp-content/uploads/sites/4/2026/05/CODIGO-DE-LEGENDA-FOGO-COLECAO-5.pdf)
- [ATBD MapBiomas Fogo, Coleção 4](https://brasil.mapbiomas.org/wp-content/uploads/sites/4/2025/06/ATBD-MapBiomas-Fogo-Colecao-4.pdf)
