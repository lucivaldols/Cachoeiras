const fs=require('fs');const J=process.argv[2];
const m=JSON.parse(fs.readFileSync(J+'/data/missoes.json','utf8'));
const npcs=JSON.parse(fs.readFileSync(J+'/data/npcs.json','utf8'));
const L=JSON.parse(fs.readFileSync(J+'/data/historia.json','utf8')).lugares;
const P=JSON.parse(fs.readFileSync(J+'/data/mapa.json','utf8')).pontos;
const byId={};m.forEach(x=>byId[x.id]=x);
const filhos={};m.forEach(x=>{if(x.requer)(filhos[x.requer]=filhos[x.requer]||[]).push(x.id)});
const TIPO={local:'ir a lugar',painel:'Painel Ambiental',compra:'comprar',coleta:'catar lixo',registro:'fotografar bicho',chefe:'vencer chefe',radio:'ouvir rádio',dirigir:'dirigir'};
let o=[];const P2=s=>o.push(s);
let sm=0,sx=0;m.forEach(x=>{sm+=x.moedas;sx+=x.xp});
const prob=[];
// cadeia: profundidade
const prof=id=>{let n=0,c=byId[id];while(c&&c.requer){n++;c=byId[c.requer];if(n>200){prob.push('Ciclo de requer em '+id);break}}return n};
P2('# Missões do Caça às Cachoeiras (mapa novo)\n');
P2('Gerado em '+new Date().toLocaleDateString('pt-BR')+' a partir de `Jogo_Godot/data/missoes.json` (script: `guia/rel_missoes.js`).\n');
P2('## Como funciona\n');
P2('- Cada missão tem um **dono** (o NPC que oferece), um **tipo**, um **alvo**, um **total** a cumprir e o prêmio em **moedas** e **XP**.');
P2('- **Ligação:** o campo `requer` diz qual missão precisa estar concluída antes. O NPC oferece a primeira missão dele que está "nova" e cujo `requer` já foi concluído (`oferta_de` em `scripts/core/jogo.gd`). Por isso a ordem das missões no arquivo importa: dentro do mesmo NPC, a de cima sai primeiro.');
P2('- Estados: nova → ativa (aceitou) → concluida. O que o jogador já fez antes de aceitar conta (fotos, lixo, rádio ligado).');
P2('- Ao concluir: soma as moedas e o XP. Cada **100 XP = 1 nível**; ao subir de nível a vida e a mana enchem.');
P2('- Ganhos fora das missões: fotografar espécie nova +10 moedas e +10 XP; a cada 5 espécies no álbum +25 moedas; catar um lixo +5 moedas.');
P2('- Tipos e como contam:');
P2('  - `local`: chegar perto de cada ponto do alvo (vírgula separa vários). Pontos vêm de `historia.json` (lugares) ou de `mapa.json` (pontos: nascente, cachoeira, mirante, ponte, vila). Raio padrão 4,5 m.');
P2('  - `painel`: tocar no ano ou na camada certa do Painel Ambiental (ex.: `ano:2012`, `toque:queimou`).');
P2('  - `compra`: comprar na loja (alvo vazio = qualquer item).');
P2('  - `coleta`: catar lixo. `registro`: fotografar espécies (alvo vazio = qualquer). `chefe`: vencer o chefe. `radio`: ligar a rádio da estação. `dirigir`: segundos dirigindo.\n');
const tipos={};m.forEach(x=>tipos[x.tipo]=(tipos[x.tipo]||0)+1);
P2('## Números\n');
P2('- **'+m.length+' missões**, '+Object.keys(npcs).length+' NPCs.');
P2('- Por tipo: '+Object.entries(tipos).sort((a,b)=>b[1]-a[1]).map(([k,v])=>TIPO[k]+' '+v).join(', ')+'.');
P2('- Prêmio total: **'+sm.toLocaleString('pt-BR')+' moedas** e **'+sx.toLocaleString('pt-BR')+' XP** (≈ nível '+(Math.floor(sx/100)+1)+' só com missões).');
const raizes=m.filter(x=>!x.requer);
P2('- Missões livres (sem `requer`): '+raizes.length+'. Maior cadeia: '+Math.max(...m.map(x=>prof(x.id)+1))+' missões em sequência.\n');
// por NPC
P2('## Missões por NPC (na ordem em que aparecem)\n');
for(const [k,v] of Object.entries(npcs)){
 const ms=m.filter(x=>x.dono==k);if(!ms.length){P2('### '+v.nome+' (`'+k+'`)\n\nNão oferece missão.\n');continue}
 let a=0,b=0;ms.forEach(x=>{a+=x.moedas;b+=x.xp});
 P2('### '+v.nome+' (`'+k+'`) — '+ms.length+' missões, '+a+' moedas, '+b+' XP\n');
 P2('| # | id | Título | Tipo | Alvo | Total | Moedas | XP | Precisa antes | Libera |');
 P2('|---|---|---|---|---|---|---|---|---|---|');
 ms.forEach((x,i)=>{const r=x.requer?(byId[x.requer]?('`'+x.requer+'`'+(byId[x.requer].dono!=k?' ('+(npcs[byId[x.requer].dono]||{}).nome+')':'')):'**FALTA**'):'—';
  const f=(filhos[x.id]||[]).map(q=>'`'+q+'`'+(byId[q].dono!=k?' ('+(npcs[byId[q].dono]||{}).nome+')':'')).join(', ')||'—';
  const al=String(x.alvo||'qualquer').replace(/,/g,', ');
  P2('| '+(i+1)+' | `'+x.id+'` | '+x.titulo+' | '+TIPO[x.tipo]+' | '+(al.length>60?al.slice(0,57)+'…':al)+' | '+x.total+' | '+x.moedas+' | '+x.xp+' | '+r+' | '+f+' |')});
 P2('');
}
// problemas
const ids=new Set(m.map(x=>x.id));
m.forEach(x=>{if(x.requer&&!ids.has(x.requer))prob.push('`'+x.id+'` pede `'+x.requer+'`, que não existe.');
 if(!npcs[x.dono])prob.push('`'+x.id+'`: dono `'+x.dono+'` não existe em npcs.json.');
 if(x.tipo=='local'){const pts=x.alvo.split(',');pts.forEach(q=>{if(!L[q]&&!P[q])prob.push('`'+x.id+'`: ponto `'+q+'` não existe.')});
   if(pts.length!=x.total)prob.push('`'+x.id+'`: tem '+pts.length+' pontos mas total '+x.total+'.')}
 if(x.tipo=='painel'&&x.alvo.split(',').length!=x.total)prob.push('`'+x.id+'`: painel com '+x.alvo.split(',').length+' toques mas total '+x.total+'.');
 // ordem: requer de mesmo dono aparece depois?
 if(x.requer&&byId[x.requer]&&byId[x.requer].dono==x.dono&&m.indexOf(byId[x.requer])>m.indexOf(x))prob.push('`'+x.id+'` aparece antes da missão que ele pede (`'+x.requer+'`) no mesmo NPC: pode travar a fila do NPC.');
});
// bloqueio de fila: missão do NPC que requer outra de outro NPC bloqueia as seguintes dele
for(const k of Object.keys(npcs)){const ms=m.filter(x=>x.dono==k);ms.forEach((x,i)=>{if(x.requer&&byId[x.requer]&&byId[x.requer].dono!=k&&i<ms.length-1)prob.push('Ligação entre NPCs (não trava): '+npcs[k].nome+' só oferece `'+x.id+'` depois de `'+x.requer+'` ('+npcs[byId[x.requer].dono].nome+'); até lá oferece a próxima livre.')})}
const din=m.filter(x=>x.moedas==0||x.xp==0);din.forEach(x=>prob.push('`'+x.id+'` paga '+x.moedas+' moedas e '+x.xp+' XP.'));
// onde ficam os pontos (26/12: espalhados pelas trilhas com guia/espalha_missoes.py)
try{const T=JSON.parse(fs.readFileSync('C:/Users/Lucivaldo/Desktop/itaitu/Vila_Itaitu_3D/dados/trilhas.json','utf8'));
 const tr=(Array.isArray(T)?T:Object.values(T)).map(t=>({nome:t.nome.replace('Cachoeira ','').replace(/^(do|das|da) /,''),p:t.caminho.map(q=>[q[0],-q[1]])}));
 const pos=k=>L[k]?[L[k].x,L[k].z]:(P[k]?[P[k][0],P[k][2]]:null);
 const dseg=(p,a,b)=>{const dx=b[0]-a[0],dz=b[1]-a[1],l=dx*dx+dz*dz||1;let t=((p[0]-a[0])*dx+(p[1]-a[1])*dz)/l;t=Math.max(0,Math.min(1,t));return Math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dz)};
 const reg={},vistos=new Set();m.filter(x=>x.tipo=='local').forEach(x=>String(x.alvo).split(',').map(s=>s.trim()).filter(Boolean).forEach(k=>{if(vistos.has(k))return;vistos.add(k);const p=pos(k);if(!p)return;
  let r;if(Math.hypot(p[0],p[1])<=300)r='Vila (até 300 m da praça)';else{let best=null,bd=1e9;tr.forEach(t=>{for(let i=0;i<t.p.length-1;i++){const d=dseg(p,t.p[i],t.p[i+1]);if(d<bd){bd=d;best=t.nome}}});r=bd<=20?'Trilha '+best:'Fora das trilhas'}
  (reg[r]=reg[r]||[]).push(k)}));
 P2('## Onde ficam os pontos de missão\n');P2('Pontos diferentes, sem repetir os que várias missões usam. Os de natureza foram espalhados pelas 4 trilhas reais em 26/12 (`guia/espalha_missoes.py`): a primeira missão de cada cadeia fica mais perto da vila.\n');
 P2('| Região | Pontos | Quais |');P2('|---|---|---|');Object.keys(reg).sort().forEach(r=>P2('| '+r+' | '+reg[r].length+' | '+reg[r].map(k=>'`'+k+'`').join(', ')+' |'));P2('');
}catch(e){P2('(não achei dados/trilhas.json: sem a tabela de regiões)\n')}
P2('## Problemas e avisos\n');
P2('- O ponto `mirante` não tem placa: é só ponto do mapa (a torre com escada saiu do mapa em 23/12). Agora fica na trilha do Piancó e a linha amarela leva até ele.');
prob.forEach(s=>P2('- '+s));
if(!prob.length)P2('- Nenhum outro problema de ligação, dono ou ponto.');
fs.writeFileSync(process.argv[3],o.join('\n')+'\n');console.log('ok',prob.length);
