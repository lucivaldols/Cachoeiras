param($pasta)
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SelectVoice("Microsoft Maria Desktop"); $s.Rate = 0
$t = @{
 "b1" = "Bom dia, Itaitu! Aqui é a Rádio Comunitária, a voz da vila. Hoje o céu está aberto na serra e as trilhas estão boas para caminhar. Leve água, protetor e um chapéu. E lembre: o lixo que você leva para a trilha volta com você.";
 "b2" = "Aviso da brigada: em tempo seco, qualquer faísca vira fogo na serra. Não acenda fogueira e não jogue bituca no mato. Viu fumaça? Saia de perto e ligue cento e noventa e três.";
 "b3" = "Dica do pesquisador: as nascentes são o começo dos nossos rios. Não lave nada perto delas e não tire as plantas da beira. Mata em volta da nascente é água limpa para a vila toda.";
 "b4" = "Atenção, aventureiros! Escorpião gosta de entulho, telha velha e lixo no quintal. Sacuda o sapato antes de calçar e mantenha o terreiro limpo. Picou? Procure o posto de saúde na hora.";
 "b5" = "Recado do guia da trilha: na cachoeira, nade só no poço, longe da queda. Pedra molhada escorrega. E nada de som alto na mata: os bichos agradecem o silêncio.";
 "b6" = "Fala, vizinhança! Quem achar lixo pela estrada pode recolher e levar para a coleta da praça. Cada garrafa fora do mato é um bicho a menos em perigo. Rádio Comunitária, sempre com você.";
"b7" = "Boa tarde, Itaitu! Sabia que a nossa vila tem história antiga? Em 1838, o Riachão virou Freguesia do Coração de Jesus. E em 1956 chegou a luz elétrica, bem na época da festa junina. Passe na praça e leia as placas da história!";
"b8" = "Recado da raizeira: aroeira, barbatimão e pitanga moram nos quintais da vila e guardam o saber dos mais velhos. Quer aprender o nome das plantas? Pergunte com respeito e nunca arranque a planta inteira.";
"b9" = "Atenção, caminhantes! A sempre-viva seca e continua bonita, mas arrancar para vender ameaça a planta. No campo de pedra, olhe, fotografe e deixe a flor no lugar. A serra agradece!";
"b10" = "Notícia boa da brigada: cada muda plantada nas áreas queimadas ajuda a mata a voltar. O campo de pedra pode levar décadas para se recuperar depois do fogo. Então já sabe: prevenir é sempre melhor.";
"b11" = "Você sabia? A serra de Itaitu é um castelo d'água. A chuva entra nas rachaduras da pedra e sai filtrada nas nascentes. Cuidar da nascente é cuidar da água de muita gente lá embaixo.";
"b12" = "Fim de tarde na Rádio Comunitária! Antes de voltar da trilha, confira: água na garrafa, lixo na mochila e os amigos todos juntos. Aqui é a voz da vila. Até a próxima, Itaitu!";
}
foreach ($k in $t.Keys) { $s.SetOutputToWaveFile("$pasta\$k.wav"); $s.Speak($t[$k]) }
$s.SetOutputToNull()
