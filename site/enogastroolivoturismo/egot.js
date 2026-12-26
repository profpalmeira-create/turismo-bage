/* Painel do Enogastroolivoturismo: le os JSON de ../data e monta textos, tabelas e graficos. */
(async()=>{
const id=s=>document.getElementById(s),el=(t,x,c)=>{const e=document.createElement(t);if(x!=null)e.textContent=x;if(c)e.className=c;return e};
const pega=n=>fetch('../data/'+n+'.json',{cache:'no-cache'}).then(r=>r.ok?r.json():null).catch(()=>null);
const N=['egot','meta','regiao_cadastur','regiao_empresas','regiao_emprego','regiao_vocacao','rais','valor','mapatur'],L=await Promise.all(N.map(pega)),D=Object.fromEntries(N.map((n,i)=>[n,L[i]])),E=D.egot,M=D.meta||{};
if(!E){id('lista').append(el('li','Os dados não puderam ser carregados. Atualize a página.'));return;}
const NQ=n=>['zero','um','dois','três','quatro','cinco','seis','sete','oito','nove','dez'][n]||n,MU=E.municipios,S=E.series,u=E.anos.length-1,COR=['e1','e2','e3','e4'].map(V),COD={'Bagé':'430160','Candiota':'430435','Pinheiro Machado':'431450','Alegrete':'430040'};
const por=(t,k)=>{const a=k?(D[t]||{})[k]:D[t],o=Object.fromEntries((a||[]).map(r=>[r.municipio,r]));return MU.map(m=>o[m]||null)};
const CA=por('regiao_cadastur'),EM=por('regiao_empresas'),JO=por('regiao_emprego'),VO=por('regiao_vocacao'),VA=por('valor','cidades'),MT=por('mapatur','cidades');
const seg=(i,s)=>EM[i]?EM[i].segmentos[s]??0:null,som=a=>a.some(v=>v==null)?null:a.reduce((x,y)=>x+y,0),f=(v,d=0)=>v==null?'n/d':nf(v,d);
const est=(m,p)=>{const o=D.rais&&D.rais.estoque[COD[m]];return o?Object.entries(o).filter(([c])=>c.startsWith(p)).reduce((s,[,v])=>s+v,0):null};
const ag=(p,v,i=u)=>MU.map(m=>S[m][p][v][i]),lst=a=>a.length<2?a.join(''):a.slice(0,-1).join(', ')+' e '+a[a.length-1];
const ol=som(ag('azeitona','area')),vi=som(ag('uva','area')),re=som(MU.map((m,i)=>seg(i,'Restaurantes'))),le=som(CA.map(r=>r&&r.leitos)),rs=(p,v,i=u)=>S.RS[p][v][i];
const T={lista:lst(MU),pam:E.ate,cnpj:M.cnpj_base_txt||'n/d',cad:M.cadastur_agora||'n/d',rais:M.rais_ano||'n/d',caged:(M.caged_periodo||'')+'/'+(M.caged_ano||''),cant:M.caged_ano_ant,cano:M.caged_ano,ol:f(ol),vi:f(vi),re:f(re),le:f(le)};
document.querySelectorAll('[data-t]').forEach(e=>{e.textContent=T[e.dataset.t]??'n/d'});
// leituras
const li=(b,t)=>{const l=el('li');l.append(el('b',b),el('span',t));id('lista').append(l)},maior=a=>a.indexOf(Math.max(...a.map(v=>v??-1))),oa=ag('azeitona','area'),va=ag('uva','area'),i0=E.anos.length>5?u-5:0;
if(ol!=null&&rs('azeitona','area'))li(`${nf(100*ol/rs('azeitona','area'),1)}% dos olivais do Estado estão aqui`,`São ${nf(ol)} de ${nf(rs('azeitona','area'))} hectares em ${E.ate}. ${MU[maior(oa)]} tem a maior área entre os ${NQ(MU.length)}: ${nf(oa[maior(oa)])} hectares.`);
{const a=som(ag('azeitona','area',i0));if(a&&ol!=null)li(`Em cinco anos, os olivais foram de ${nf(a)} para ${nf(ol)} hectares`,`Comparação entre ${E.anos[i0]} e ${E.ate}. No Estado, a área foi de ${nf(rs('azeitona','area',i0))} para ${nf(rs('azeitona','area'))} hectares.`)}
{const t=som(ag('azeitona','toneladas')),x=E.anos.map((_,i)=>som(ag('azeitona','toneladas',i))),k=x.indexOf(Math.max(...x.map(v=>v??0)));if(t!=null&&k<u)li(`A colheita de azeitona está abaixo do pico de ${E.anos[k]}`,`Foram ${nf(t)} toneladas em ${E.ate}, contra ${nf(x[k])} em ${E.anos[k]}. Mais área não tem significado mais produção todos os anos.`)}
if(vi!=null)li(`${MU[maior(va)]} tem a maior área de vinhedos dos ${NQ(MU.length)}`,`São ${nf(va[maior(va)])} de ${nf(vi)} hectares em ${E.ate}. O conjunto responde por ${nf(100*vi/rs('uva','area'),1)}% da área de uva do Estado.`);
{const h=som(CA.map(r=>r&&r.restaurantes));if(h!=null&&re)li(`${nf(h)} restaurantes no Cadastur, para ${nf(re)} ativos no CNPJ`,'O cadastro é opcional para restaurantes, mas é ele que torna o negócio visível nas bases do turismo.')}
{const k=maior(CA.map(r=>r&&r.leitos)),z=MU.filter((m,i)=>CA[i]&&CA[i].leitos===0);if(le)li(`${MU[k]} reúne ${nf(100*CA[k].leitos/le)}% dos leitos cadastrados`,`São ${nf(CA[k].leitos)} de ${nf(le)}.${z.length?` ${lst(z)} não ${z.length>1?'têm':'tem'} leito no Cadastur, o que não quer dizer que não ${z.length>1?'tenham':'tenha'} hospedagem.`:''}`)}
// quadro
{const h=el('tr');['Indicador',...MU,'Soma','Fonte e data'].forEach(x=>{const t=el('th',x);t.scope='col';h.append(t)});id('q-h').append(h);
const lin=(n,v,fo,s=true,d=0)=>{const t=el('tr');[n,...v.map(x=>typeof x==='string'?x:f(x,d)),s?f(som(v),d):'',fo].forEach(x=>t.append(el('td',x)));id('q-b').append(t)};
const ib='IBGE, PAM '+E.ate,rf='Receita Federal, '+T.cnpj,cd='Cadastur, '+T.cad,dee='DEE-RS, '+(M.valor_ano||'n/d');
lin('População',VO.map(r=>r&&r.populacao),'IBGE, '+(M.pop_ano||'n/d'));lin('Olivais, ha',oa,ib);lin('Azeitona, t',ag('azeitona','toneladas'),ib);lin('Valor da azeitona, R$ mil',ag('azeitona','valor'),ib);
lin('Vinhedos, ha',va,ib);lin('Uva, t',ag('uva','toneladas'),ib);lin('Valor da uva, R$ mil',ag('uva','valor'),ib);
lin('Restaurantes ativos',MU.map((m,i)=>seg(i,'Restaurantes')),rf);lin('Meios de hospedagem ativos',MU.map((m,i)=>seg(i,'Hospedagem')),rf);lin('Leitos cadastrados',CA.map(r=>r&&r.leitos),cd);lin('Guias de turismo',CA.map(r=>r&&r.guias),cd);
lin('Empregos em todo o turismo',JO.map(r=>r&&r.dez),'RAIS, dez/'+T.rais);lin('Valor adicionado do turismo, R$ milhões',VA.map(r=>r&&r.va/1e6),dee,true,1);lin('Peso do turismo na economia, %',VA.map(r=>r&&r.peso),dee,false,1);
lin('Está no Mapa do Turismo',MT.map(r=>r?(r.no_mapa?'Sim':'Não'):'n/d'),'MTur, '+(M.mapatur_data||'n/d'),false);}
// notas calculadas
const parados=p=>MU.filter(m=>{const a=S[m][p].area.slice(-4);return a[0]>0&&a.every(v=>v===a[0])});
[['n-ol','azeitona','Área'],['n-vi','uva','Área']].forEach(([k,p])=>{const z=parados(p);id(k).textContent=z.length?`Em ${lst(z)}, a área aparece igual nos últimos quatro anos. Pode ser estimativa mantida pelo levantamento; convém conferir com os produtores antes de usar em decisão.`:''});
{const z=MU.filter((m,i)=>MT[i]&&!MT[i].no_mapa);id('n-le').textContent=z.length?`${lst(z)}: sem declaração, porque não ${z.length>1?'estavam':'estava'} no Mapa em ${M.mapatur_data}.`:''}
// leis: numeros informados pelo autor; fonte publica quando localizada
const LEI={'Bagé':['Lei nº 6.836, de 26 de agosto de 2025',['Publicação com o arquivo da lei','https://www.enogastroolivoturismo.com/post/bag%C3%A9-e-o-brasil-avan%C3%A7am-na-valoriza%C3%A7%C3%A3o-do-enogastroolivoturismo']],'Candiota':['Lei nº 2.866/2026',['Notícia do projeto, Tribuna do Pampa','https://www.tribunadopampa.com.br/papo-de-redacao-13-mar-2026/']],'Pinheiro Machado':['Lei nº 4.778/2026',null],'Alegrete':['Lei nº 7.039/2026',['Notícia da aprovação do projeto, Alegrete Tudo','https://www.alegretetudo.com.br/camara-aprova-prorrogacao-da-cpi-da-corsan-e-projetos-voltados-ao-desenvolvimento-meio-ambiente-e-turismo/']]};
MU.forEach(m=>{const t=el('tr'),l=LEI[m]||['n/d',null],c=el('td');if(l[1]){const a=el('a',l[1][0]);a.href=l[1][1];c.append(a)}else c.textContent='Texto oficial a incluir';t.append(el('td',m),el('td',l[0]),c);id('tb-lei').append(t)});
document.querySelectorAll('[data-leg]').forEach(e=>MU.forEach((m,i)=>{const s=el('span'),k=el('i');k.style.background=COR[i];s.append(k,m);e.append(s)}));
// graficos
const tk=E.anos.map((a,i)=>({i,t:a})),ser=MU.map((m,i)=>({f:m,n:m,c:COR[i]})),lh=(p,v)=>E.anos.map((a,i)=>({a,...Object.fromEntries(MU.map(m=>[m,S[m][p][v][i]]))})),b=(r,o={})=>MU.map((m,i)=>({m,...r(i,m)}));
const I=[v=>nf(v)],des=()=>{
 [['g-oa','azeitona','area','Área de olivais por município'],['g-ot','azeitona','toneladas','Azeitona colhida por município'],['g-va','uva','area','Área de vinhedos por município'],['g-vt','uva','toneladas','Uva colhida por município']].forEach(([k,p,v,t])=>linhas(id(k),lh(p,v),r=>r.a,ser,tk,t));
 barras(id('g-al'),b(i=>({r:seg(i,'Restaurantes'),b:seg(i,'Bares e bebidas'),l:seg(i,'Lanchonetes e ambulantes')})),'m',[{f:'r',n:'restaurantes',c:V('c1')},{f:'b',n:'bares e bebidas',c:V('c2')},{f:'l',n:'lanchonetes e ambulantes',c:V('c0')}],I[0],'Empresas de alimentação por município');
 barras(id('g-rc'),b(i=>({a:seg(i,'Restaurantes'),c:CA[i]&&CA[i].restaurantes})),'m',[{f:'a',n:'ativos no CNPJ',c:V('c0')},{f:'c',n:'no Cadastur',c:V('c1')}],I[0],'Restaurantes ativos e no Cadastur');
 barras(id('g-hc'),b(i=>({a:seg(i,'Hospedagem'),c:CA[i]&&CA[i].hospedagem})),'m',[{f:'a',n:'ativos no CNPJ',c:V('c0')},{f:'c',n:'no Cadastur',c:V('c1')}],I[0],'Meios de hospedagem ativos e no Cadastur');
 barras(id('g-le'),b(i=>({a:MT[i]&&MT[i].no_mapa?MT[i].leitos:null,c:CA[i]&&CA[i].leitos})),'m',[{f:'a',n:'declarados',c:V('c0')},{f:'c',n:'no Cadastur',c:V('c1')}],I[0],'Leitos declarados e cadastrados');
 barras(id('g-em'),b((i,m)=>({a:est(m,'56'),h:est(m,'55')})),'m',[{f:'a',n:'alimentação',c:V('c1')},{f:'h',n:'hospedagem',c:V('c2')}],I[0],'Vínculos em alimentação e hospedagem');
 barras(id('g-sa'),b(i=>({a:JO[i]&&JO[i].saldo_ant,h:JO[i]&&JO[i].saldo})),'m',[{f:'a',n:T.cant,c:V('c0')},{f:'h',n:T.cano,c:V('c1')}],v=>v?sg(v):'0','Saldo de vagas no turismo');};
des();let w=innerWidth;addEventListener('resize',()=>{if(innerWidth!==w){w=innerWidth;des()}});
})();
