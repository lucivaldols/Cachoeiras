# 0.10.0-vila3d: controles, menu, loja e configurações (23/12/2026)

Branch `feature/jogo-mobile-hud` (a partir do `feature/mapa-vila-3d`). Cópia dos scripts de antes em `guia/copias/antes_mobile_23-12/`.
Nada commitado. APK de teste: `APK_teste/Cachoeiras_Vila3D_0.10.0_teste.apk` (versionCode 20, pacote `org.itaitu.cacaascachoeiras.vila3d`).

## Auditoria: o que já existia e foi mantido
O jogo já tinha joystick 360° multitoque, andar e olhar ao mesmo tempo, correr, pular, nadar, subir escada, primeira e terceira pessoa,
HUD com vida, mana (energia), fôlego, nível, moedas e minimapa, loja com moeda virtual, mochila, equipar, álbum de fotos dos bichos,
93 missões educativas, salvamento offline em `user://progresso.json`, lojas dentro da vila (moradores com "Ver a loja").
Não criei cenas novas com os nomes sugeridos (MobileHUD.tscn etc.) para não duplicar o que já faz isso: `scripts/ui/toque.gd` (joystick e botões),
`scripts/ui/hud.gd` (HUD, menu, loja, mochila, minimapa), `scripts/core/jogo.gd` (economia, mochila e salvar).

## O que mudou
| Arquivo | Mudança |
|---|---|
| `scripts/core/jogo.gd` | Configurações salvas no progresso (`config`: sensibilidade, tamanho, opacidade, joystick flutuante), conferidas ao carregar; `cfg()` e `ajustar()`; novo jogo guarda a configuração; prêmio "Guardião da biodiversidade" (+25 moedas a cada 5 espécies no álbum) |
| `scripts/player/jogador.gd` | Sensibilidade da câmera ajustável; joystick analógico: pouco empurrão anda devagar, todo empurrão anda normal |
| `scripts/ui/toque.gd` | Joystick flutuante (nasce onde o polegar toca, na metade esquerda); tamanho e opacidade dos botões ajustáveis |
| `scripts/ui/hud.gd` | Menu principal novo (Continuar, Mapa, Missões, Mochila, Loja, Álbum, Personalizar, Configurações, Salvar, Voltar para a praça); tela de Configurações; tela de Missões; loja e mochila com abas Alimentação, Equipamentos e Roupas |
| `export_presets.cfg`, `project.godot` | Versão 0.10.0-vila3d, versionCode 20 |
| `guia/tg/mobile.gd` (novo) | Teste das novidades (26 conferências) |
| `guia/tg/botoes.gd` | Volumes agora ficam em Configurações |

## Testes
- `tg/mobile.gd`: ERROS 0 (joystick flutuante, andar e olhar com dois dedos, analógico, sensibilidade, tamanho, menu, configurações, missões, abas da loja, saldo, compra, equipar, salvar e restaurar, prêmio do álbum).
- `tg/botoes.gd`: ERROS 0.

## Ainda não feito
- Itens de acessórios e veículos à venda: a loja tem só comida, bebida, kit, cajado, lanterna, cantil, bota e perneira. Os carros continuam na garagem do início.
- Mover cada botão para outro lugar da tela (hoje dá para mudar tamanho e opacidade).
- AAB: `bash guia/aab.sh` com a chave de envio; o pacote `.vila3d` é diferente do app da Play, então este AAB não substitui o jogo publicado.
