/* Oferta formalizada de Bage: serie do Cadastur por categoria e matriz hoteleira. Le data/cadastur_serie.json, gravado por coleta/cadastur_serie.py. */
(async()=>{
const S=await fetch('data/cadastur_serie.json',{cache:'no-cache'}).then(r=>r.ok?r.json():null).catch(()=>null),$i=k=>document.getElementById(k);
if(!S||!Array.isArray(S.periodos)){['g-cats','g-tipos','g-leis'].forEach(k=>{if($i(k))$i(k).textContent='Dados ainda não coletados.';});return;}
const P=S.periodos,tri=p=>p.slice(6)+'º tri/'+p.slice(0,4),tk=P.map((p,i)=>({i,t:p.slice(0,4),q:p.slice(5)})).filter(t=>t.q==='T1'),TODAS='Todas as categorias',C=S.categorias;
const lista=a=>a.length<2?a.join(''):a.slice(0,-1).join(', ')+' e '+a[a.length-1];
// o total so existe quando nenhuma categoria com cadastro em Bage esta sem arquivo no trimestre
const serie=c=>c===TODAS?P.map((_,i)=>{const v=Object.values(C).map(x=>x[i]);return v.includes(null)?null:v.reduce((a,b)=>a+b,0);}):C[c];
const sel=$i('cat-serie');[TODAS,...Object.keys(C).sort((a,b)=>(C[b].at(-1)??0)-(C[a].at(-1)??0))].forEach(c=>sel.append(new Option(c)));
const NOME={'Albergue/Hostel':'Hostel'},H=S.hospedagem,tipos=[...new Set(H.flatMap(h=>Object.keys(h.tipos||{})))].sort((a,b)=>(a==='Outros')-(b==='Outros')||(H.at(-1).tipos?.[b]??0)-(H.at(-1).tipos?.[a]??0)||a.localeCompare(b));
const CR=['c1','c2','suave','c0'],SR=tipos.map((t,i)=>({f:t,n:NOME[t]||t,c:V(CR[Math.min(i,3)])}));
SR.forEach(s=>{const x=document.createElement('span'),q=document.createElement('i');q.style.background=s.c;x.append(q,s.n);$i('leg-tipos').append(x);});
const des=()=>{const c=sel.value,v=serie(c),r=P.map((p,i)=>({p,n:v[i]}));
  linhas($i('g-cats'),r,a=>tri(a.p),[{f:'n',n:'cadastros',c:V('c1')}],tk,'Cadastros por trimestre, '+c,{area:1,furos:1,h:260});
  const falta=c===TODAS?P.filter((_,i)=>v[i]==null):S.ausentes[c]||[],rep=c===TODAS?[]:S.repetidos[c]||[],t=[];
  if(falta.length)t.push(`Sem ${c===TODAS?'total':'arquivo do Ministério'} em ${lista(falta.map(tri))}${c===TODAS?', porque falta o arquivo de uma das categorias':''}.`);
  if(rep.length)t.push(`O arquivo de ${lista(rep.map(tri))} é idêntico ao do trimestre anterior na origem.`);
  if(c===TODAS&&v.at(-1)!=null)t.push(`São ${nf(v.at(-1))} cadastros em ${tri(P.at(-1))}, contra ${nf(v[0])} em ${tri(P[0])}.`);
  $i('nota-cats').textContent=t.join(' ');
  colunas($i('g-tipos'),H.map(h=>({p:h.periodo,...Object.fromEntries(tipos.map(k=>[k,h.tipos?.[k]??0]))})),a=>tri(a.p),SR,tk,'Meios de hospedagem por tipo e trimestre');
  linhas($i('g-leis'),H,a=>tri(a.periodo),[{f:'leitos',n:'leitos',c:V('c1')}],tk,'Leitos cadastrados por trimestre',{area:1,furos:1,h:270});};
sel.onchange=des;des();let w=innerWidth;addEventListener('resize',()=>{if(innerWidth!==w){w=innerWidth;des();}});
const cel=(tr,t,x)=>{const e=document.createElement(t);if(t==='th')e.scope='col';e.textContent=x==null?'n/d':x;tr.append(e);};
['Trimestre',...SR.map(s=>s.n),'Total','Unidades','Leitos'].forEach(x=>cel($i('th-rede'),'th',x));
const q=P.at(-1).slice(5);H.filter(h=>h.periodo.slice(5)===q).reverse().forEach(h=>{const tr=document.createElement('tr');[tri(h.periodo),...tipos.map(k=>h.tipos?nf(h.tipos[k]??0):null),...['meios','unidades','leitos'].map(k=>h[k]==null?null:nf(h[k]))].forEach(x=>cel(tr,'td',x));$i('tb-rede').append(tr);});
const k=S.capacidade;$i('nota-rede').textContent=(k?`Em ${tri(P.at(-1))}: `+k.map(r=>`${r.tipo.toLowerCase()}, ${nf(r.meios)} com ${nf(r.unidades)} unidades e ${nf(r.leitos)} leitos`).join('; ')+'. ':'')+'Capacidade declarada pelo próprio estabelecimento.';
})();
