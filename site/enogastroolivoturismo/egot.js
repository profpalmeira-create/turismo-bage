/* Painel do Enogastroolivoturismo: le os JSON de ../data e monta textos, tabelas, mapa e graficos. */
(async()=>{
const id=s=>document.getElementById(s),el=(t,x,c)=>{const e=document.createElement(t);if(x!=null)e.textContent=x;if(c)e.className=c;return e},pega=n=>fetch('../data/'+n+'.json',{cache:'no-cache'}).then(r=>r.ok?r.json():null).catch(()=>null);
const N=['azeite_setor','egot','uva_municipio','vinho_vendas','rs_municipios','rs_mapa','rs_cadastur','meta'],L=await Promise.all(N.map(pega)),[A,E,U,W,NM,MP,CR,M]=L;
if(L.some(x=>!x)){id('lista').append(el('li','Os dados não puderam ser carregados. Atualize a página.'));return;}
const f=(v,d=0)=>v==null?'n/d':nf(v,d),u=E.anos.length-1,cods=Object.keys(NM),ult=a=>a[a.length-1],soma=a=>a.reduce((x,y)=>x+(y||0),0),nome=c=>NM[c],lst=a=>a.length<2?a.join(''):a.slice(0,-1).join(', ')+' e '+ult(a);
const pam=(c,p,v='area',i=u)=>{const s=E.series[c];return s&&s[p]?s[p][v][i]:0},uva=(c,k)=>{const r=U.kg[c]&&U.kg[c][U.ano];return r?(k==null?r[0]+r[1]:r[k]):0},cad=(c,k)=>(CR[c]||{})[k]||0,ca=c=>A.cadastro[c]||{ha:0,prod:0};
document.querySelectorAll('[data-f]').forEach(e=>{e.href=A.fontes[e.dataset.f]});
const li=ult(A.litros),ar=ult(A.area),rs=ult(U.resumo),me=W.meses,am=W.ate.slice(0,4),mm=W.ate.slice(5),MS='jan fev mar abr mai jun jul ago set out nov dez'.split(' '),per=mm==='01'?'janeiro':`jan a ${MS[+mm-1]}`,vend=(a,g)=>soma(me.filter(r=>r.mes.slice(0,4)===a&&r.mes.slice(5)<=mm).map(r=>r[g]))/1e6,an=String(+am-1);
const mil=v=>v>=1e6?nf(v/1e6,v<1e7?2:0)+(v<2e6?' milhão':' milhões'):nf(v),T={az:mil(li[1]),az_ano:li[0],ar:f(ar[1]),ar_ano:ar[0],mu:f(Object.keys(A.cadastro).length),uv:mil(rs[1]+rs[2]),pam:E.ate,ve_per:per,ve_ant:an,ve_ano:am,cad:M.cadastur_rs||'n/d',nm:A.n_marcas};
document.querySelectorAll('[data-t]').forEach(e=>{e.textContent=T[e.dataset.t]??'n/d'});
const rank=(fn,n=1e9)=>cods.map(c=>({c,m:nome(c),v:fn(c)})).filter(r=>r.v>0).sort((a,b)=>b.v-a.v).slice(0,n);
// leituras
const lt=(b,t)=>{const l=el('li');l.append(el('b',b),el('span',t));id('lista').append(l)},rc=rank(c=>ca(c).ha),tc=soma(rc.map(r=>r.v)),cinco=rc.slice(0,5);
{const p=A.litros.slice(0,-1).sort((a,b)=>b[1]-a[1])[0];if(li[1]>p[1])lt(`Safra ${li[0]}: o dobro do recorde anterior`.replace('o dobro do recorde anterior',li[1]/p[1]>=1.95?'o dobro do recorde anterior':'novo recorde'),`Foram ${f(li[1])} litros de azeite, contra ${f(p[1])} em ${p[0]}. Em ${A.litros[A.litros.length-2][0]}, com clima ruim, a produção foi de ${f(A.litros[A.litros.length-2][1])}.`)}
lt(`Cinco municípios têm ${nf(100*soma(cinco.map(r=>r.v))/tc)}% dos olivais`,`${lst(cinco.map(r=>`${r.m} (${f(r.v)} ha)`))}. Dado do Cadastro Olivícola 2022.`);
{const b='4301602',d=ca(b).ha/pam(b,'azeitona');lt(`Em Bagé, uma fonte registra ${nf(d,1)} vezes a outra`,`O Cadastro da Secretaria conta ${f(ca(b).ha)} hectares de olivais em 2022; o IBGE, ${f(pam(b,'azeitona'))} em ${E.ate}. O Cadastro inclui olivais que ainda não produziam.`)}
{const a=vend(an,'espumante'),b=vend(am,'espumante'),x=vend(an,'fino'),y=vend(am,'fino'),v=(p,q)=>`${q>=p?'subiram':'caíram'} ${nf(Math.abs(100*(q-p)/p),1)}%`;lt(`As vendas de espumante ${v(a,b)}`,`De ${per}, foram ${nf(b,1)} milhões de litros em ${am}, contra ${nf(a,1)} em ${an}. As de vinho fino ${v(x,y)}, para ${nf(y,1)} milhões.`)}
{const r=rank(c=>uva(c,1)),p=c=>r.findIndex(x=>x.c===c),a=p('4317103'),b=p('4304358');if(a>=0&&b>=0)lt(`Livramento e Candiota estão entre os ${Math.max(a,b)+1} maiores em uva vinífera`,`Suas vinícolas processaram ${f(r[a].v/1e3)} e ${f(r[b].v/1e3)} toneladas em ${U.ano}. ${r[0].m} lidera, com ${f(r[0].v/1e3)}. Conta o município da vinícola, não o do vinhedo.`)}
{const q=new Set(A.visita.map(v=>v.c)).size;lt(`${A.visita.length} olivais abertos à visitação`,`Ficam em ${q} municípios, segundo a Secretaria da Agricultura. Não há contagem pública de quantas pessoas os visitam.`)}
// estrutura
A.estrutura.forEach(r=>{const t=el('tr');r.forEach(x=>t.append(el('td',x??'n/d')));id('tb-es').append(t)});
{const x=rc.slice(0,10),a=soma(x.map(r=>r.v)),b=soma(x.map(r=>pam(r.c,'azeitona')));id('n-di').textContent=`Nos dez, o Cadastro soma ${f(a)} hectares e o IBGE, ${f(b)}. O Cadastro conta a área plantada; o IBGE, a área destinada à colheita. Para planejar, olhe os dois.`}
// indicadores do mapa
const cd=T.cad,IND=[['Olivais, ha (Cadastro Olivícola 2022)',c=>ca(c).ha,'ha',1],['Produtores de oliva (Cadastro Olivícola 2022)',c=>ca(c).prod,'produtores',0],['Marcas de azeite (Pró-Oliva)',c=>A.marcas[c]||0,'marcas',0],[`Olivais, ha (IBGE, ${E.ate})`,c=>pam(c,'azeitona'),'ha',0],[`Vinhedos, ha (IBGE, ${E.ate})`,c=>pam(c,'uva'),'ha',0],[`Uva processada, mil kg (Sisdevin, ${U.ano})`,c=>uva(c)/1e3,'mil kg',0],[`Uva vinífera processada, mil kg (Sisdevin, ${U.ano})`,c=>uva(c,1)/1e3,'mil kg',0],[`Restaurantes no Cadastur (${cd})`,c=>cad(c,'restaurantes'),'restaurantes',0],[`Leitos no Cadastur (${cd})`,c=>cad(c,'leitos'),'leitos',0]];
IND.forEach((r,i)=>id('ind').append(new Option(r[0],i)));
const SH=MP.map(s=>({m:nome(s.c),p:s.p})),dm=()=>{const [t,fn,un,d]=IND[id('ind').value],r=rank(fn),v=Object.fromEntries(cods.map(c=>[nome(c),fn(c)]));id('t-rank').textContent='15 maiores: '+t;id('n-mapa').textContent=`${f(r.length)} municípios com registro. Quanto mais escuro, maior o valor.`;mapa(id('g-mapa'),SH,v,x=>x?`${nf(x,d)} ${un}`:'sem registro',t);barras(id('g-rank'),r.slice(0,15),'m',[{f:'v',n:un,c:V('c1')}],x=>nf(x,d),t,{pad:62})};
id('ind').onchange=dm;
// ficha
cods.slice().sort((a,b)=>nome(a).localeCompare(nome(b),'pt-BR')).forEach(c=>id('cid').append(new Option(nome(c),c)));
{const q=new URLSearchParams(location.search).get('municipio');id('cid').value=NM[q]?q:'4301602'}
const pos=(fn,c)=>{const v=fn(c);return v>0?rank(fn).filter(r=>r.v>v).length+1:null};
const serie=(k,c,p,cor)=>{const s=E.series[c]&&E.series[c][p];if(!s){id(k).replaceChildren(el('p','O IBGE não registra área neste município no período.','nota'));return}linhas(id(k),E.anos.map((a,i)=>({a,v:s.area[i]})),r=>r.a,[{f:'v',n:'hectares',c:cor}],E.anos.map((a,i)=>({i,t:a})),'Área em hectares',{h:190,area:true})};
const ficha=()=>{const c=id('cid').value,b=id('f-res');b.replaceChildren();const p=pos(x=>ca(x).ha,c),pv=pos(x=>uva(x,1),c);
 [['hectares de olivais, Cadastro 2022'+(p?`, ${p}º do Estado`:''),f(ca(c).ha,1)],['produtores de oliva, Cadastro 2022',f(ca(c).prod)],['marcas de azeite, Pró-Oliva',f(A.marcas[c]||0)],['olivais abertos à visitação, Pró-Oliva',f(A.visita.filter(v=>v.c===c).length)],[`hectares de vinhedos, IBGE ${E.ate}`,f(pam(c,'uva'))],[`toneladas de uva colhidas, IBGE ${E.ate}`,f(pam(c,'uva','t'))],[`mil kg de uva processados, Sisdevin ${U.ano}`,f(uva(c)/1e3)],[`mil kg de vinífera processados, Sisdevin ${U.ano}`+(pv?`, ${pv}º do Estado`:''),f(uva(c,1)/1e3)],[`restaurantes no Cadastur, ${cd}`,f(cad(c,'restaurantes'))],[`meios de hospedagem no Cadastur, ${cd}`,f(cad(c,'hospedagem'))],[`leitos no Cadastur, ${cd}`,f(cad(c,'leitos'))],[`guias de turismo no Cadastur, ${cd}`,f(cad(c,'guias'))]].forEach(([t,v])=>{const d=el('div');d.append(el('dt',t),el('dd',v));b.append(d)});
 serie('f-ol',c,'azeitona',V('e1'));serie('f-vi',c,'uva',V('e3'))};
id('cid').onchange=ficha;
// visita, rota, leis
id('t-vis').textContent=`${A.visita.length} olivais na lista oficial`;A.visita.slice().sort((a,b)=>nome(a.c).localeCompare(nome(b.c),'pt-BR')).forEach(v=>id('l-vis').append(el('li',`${v.nome}, ${nome(v.c)}`)));
A.rota.slice().sort((a,b)=>ca(b).ha-ca(a).ha).forEach(c=>{const t=el('tr');[nome(c),f(ca(c).ha),f(A.marcas[c]||0),f(cad(c,'hospedagem')),f(cad(c,'leitos')),f(cad(c,'restaurantes')),f(cad(c,'guias'))].forEach(x=>t.append(el('td',x)));id('tb-ro').append(t)});
[['Bagé','Lei nº 6.836, de 26 de agosto de 2025: institui a política municipal',['Publicação com o arquivo da lei','https://www.enogastroolivoturismo.com/post/bag%C3%A9-e-o-brasil-avan%C3%A7am-na-valoriza%C3%A7%C3%A3o-do-enogastroolivoturismo']],['Candiota','Lei nº 2.866/2026: institui a política municipal, com turismo rural',['Texto da lei, Leis.org','https://leis.org/municipais/rs/candiota/lei/lei-ordinaria/2026/2866/lei-ordinaria-n-2866-2026-institui-a-politica-municipal-de-fomento-ao-enogastroolivoturismo-e-turismo-rural-no-municipio-de-candiota-e-da-outras']],['Pinheiro Machado','Lei nº 4.778/2026: autoriza o Executivo a instituir a política, com turismo rural',['Ficha da lei, Câmara Municipal','https://www.camarapm.rs.gov.br/proposicoes/Leis-ordinarias-/0/2/0/12488']],['Alegrete','Lei nº 7.039/2026: política municipal, com turismo rural',['Notícia da aprovação do projeto, Alegrete Tudo','https://www.alegretetudo.com.br/camara-aprova-prorrogacao-da-cpi-da-corsan-e-projetos-voltados-ao-desenvolvimento-meio-ambiente-e-turismo/']],['Dom Pedrito','Projeto de Lei do Legislativo nº 020/2026, aprovado em 1º de dezembro de 2026; sanção não confirmada',['Tramitação, Câmara Municipal','https://www.camaradompedrito.rs.gov.br/tramitacoes/6/13318/0']]].forEach(([m,l,h])=>{const t=el('tr'),c=el('td');if(h){const a=el('a',h[0]);a.href=h[1];c.append(a)}else c.textContent='Texto oficial a incluir';t.append(el('td',m),el('td',l),c);id('tb-lei').append(t)});
// graficos
const cr=(a,g=1)=>a.map(([m,v])=>({m,v:v/g})),des=()=>{
 barras(id('g-li'),cr(A.litros,1e3),'m',[{f:'v',n:'mil litros',c:V('e1')}],v=>nf(v,v<10?1:0),'Azeite por safra',{gap:5,pad:52});
 barras(id('g-ar'),cr(A.area),'m',[{f:'v',n:'hectares',c:V('e1')}],v=>nf(v),'Área de oliveiras',{gap:9,pad:52});
 barras(id('g-di'),rc.slice(0,10).map(r=>({m:r.m,a:r.v,b:pam(r.c,'azeitona')})),'m',[{f:'a',n:'Cadastro 2022',c:V('c1')},{f:'b',n:'IBGE '+E.ate,c:V('c0')}],v=>nf(v),'Olivais segundo duas fontes');
 barras(id('g-uv'),U.resumo.map(([m,a,b])=>({m,a:a/1e6,b:b/1e6})),'m',[{f:'a',n:'americanas e híbridas',c:V('c0')},{f:'b',n:'viníferas',c:V('e3')}],v=>nf(v),'Uva processada');
 barras(id('g-pr'),cr(U.produtos),'m',[{f:'v',n:'milhões de litros',c:V('e3')}],v=>nf(v,1),'Produtos elaborados');
 barras(id('g-ve'),[['Vinho de mesa','mesa'],['Suco integral','suco'],['Espumante','espumante'],['Vinho fino','fino']].map(([m,g])=>({m,a:vend(an,g),b:vend(am,g)})),'m',[{f:'a',n:an,c:V('c0')},{f:'b',n:am,c:V('e3')}],v=>nf(v,1),'Vendas por produto');
 barras(id('g-vf'),rank(c=>uva(c,1)/1e3,12),'m',[{f:'v',n:'mil kg',c:V('e3')}],v=>nf(v),'Uva vinífera por município',{pad:58});
 barras(id('g-ma'),rank(c=>A.marcas[c]||0,12),'m',[{f:'v',n:'marcas',c:V('e1')}],v=>nf(v),'Marcas por município');
 dm();ficha()};
des();let w=innerWidth;addEventListener('resize',()=>{if(innerWidth!==w){w=innerWidth;des()}});
})();
