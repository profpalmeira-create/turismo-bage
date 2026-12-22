const NOMES=['meta','empresas_resumo','empresas_seg','empresas_mes','bairros','cadastur','leitos','municipio','emprego_resumo','emprego_seg','emprego_mes'];
const $=(s)=>document.querySelectorAll(s),C1='var(--c1)',C2='var(--c2)',MM='jan fev mar abr mai jun jul ago set out nov dez'.split(' ');
const anos=(d,k,p)=>d.map((r,i)=>({i,t:r[k].slice(0,4),p:r[k].slice(5)})).filter(t=>t.p===p);
Promise.all(NOMES.map(n=>fetch('data/'+n+'.json',{cache:'no-cache'}).then(r=>r.ok?r.json():null).catch(()=>null))).then(L=>{
  const D=Object.fromEntries(NOMES.map((n,i)=>[n,L[i]])),M=D.meta||{};
  $('[data-m]').forEach(e=>{e.textContent=M[e.dataset.m]||'';});
  $('[data-v]').forEach(e=>{const [t,c]=e.dataset.v.split('.'),r=D[t]&&D[t][t==='leitos'?D[t].length-1:0];e.textContent=!r||r[c]==null?'n/d':'r' in e.dataset?r[c]:'s' in e.dataset?sg(r[c]):nf(r[c],1);});
  $('[data-t]').forEach(b=>{const [t,cs]=b.dataset.t.split(':');b.replaceChildren(...(D[t]||[]).map(r=>{const tr=document.createElement('tr');cs.split(',').forEach((c,i)=>{const td=document.createElement(i?'td':'td'),s=c[0]==='+',v=r[s?c.slice(1):c];td.textContent=i===0?v:v==null?'n/d':s?sg(v):nf(v);tr.append(td);});return tr;}));});
  if(D.emprego_resumo){document.getElementById('emp-nao').hidden=true;document.getElementById('emp-sim').hidden=false;}
  const sel=document.getElementById('seg');sel.append(new Option('Todos os segmentos','Todos'),...(D.empresas_seg||[]).map(r=>new Option(r.segmento)));
  const g=(id,d,f)=>{const el=document.getElementById(id);if(d&&d.length)f(el,d);else el.textContent='Dados indisponíveis no momento.';};
  const des=()=>{
    g('g-mes',D.empresas_mes&&D.empresas_mes.filter(r=>r.segmento===sel.value),(e,d)=>lines(e,d,a=>MM[+a.mes.slice(5)-1]+'/'+a.mes.slice(0,4),[{f:'aberturas',n:'aberturas',c:C1},{f:'baixas',n:'baixas',c:C2}],anos(d,'mes','01'),'Aberturas e baixas por mês'));
    g('g-bai',D.bairros,(e,d)=>hbars(e,d,'bairro',[{f:'ativas',n:'ativas',c:()=>C1}],v=>nf(v),'Estabelecimentos ativos por bairro'));
    g('g-lei',D.leitos,(e,d)=>lines(e,d,a=>a.periodo.slice(6)+'º tri/'+a.periodo.slice(0,4),[{f:'leitos',n:'leitos',c:C1}],anos(d,'periodo','T1'),'Leitos cadastrados por trimestre'));
    if(D.emprego_mes)g('g-emp',D.emprego_mes,(e,d)=>lines(e,d,a=>MM[+a.mes.slice(5)-1]+'/'+a.mes.slice(0,4),[{f:'admissoes',n:'admissões',c:C1},{f:'desligamentos',n:'desligamentos',c:C2}],anos(d,'mes','01'),'Admissões e desligamentos por mês'));
  };
  sel.onchange=des;des();let w=innerWidth;addEventListener('resize',()=>{if(innerWidth!==w){w=innerWidth;des();}});
});
