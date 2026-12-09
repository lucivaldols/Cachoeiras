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
