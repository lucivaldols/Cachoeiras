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
}
foreach ($k in $t.Keys) { $s.SetOutputToWaveFile("$pasta\$k.wav"); $s.Speak($t[$k]) }
$s.SetOutputToNull()
