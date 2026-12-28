/* Procedencia junto de cada grafico, tabela e grupo de indicadores do painel de Bage: fonte com link, periodo do dado, ritmo de publicacao
   e ultima execucao da rotina de coleta com exito (nao e a data de publicacao). O periodo e a coleta vem de data/status_fontes.json; o ritmo e o do README. O que nao se sabe nao e escrito. */
(async()=>{
const pega=n=>fetch('data/'+n+'.json',{cache:'no-cache'}).then(r=>r.ok?r.json():null).catch(()=>null),[st,cs]=await Promise.all([pega('status_fontes'),pega('cadastur_serie')]);
const MTE='https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/acoes-e-programas/programas-projetos-acoes-obras-e-atividades/estatisticas-trabalho/';
// chave: [nome, link, ritmo, fonte e indicador no status, 'consulta' quando a origem nao data o dado]
const F={cnpj:['Receita Federal, CNPJ','https://dados.gov.br/dados/conjuntos-dados/cadastro-nacional-da-pessoa-juridica---cnpj','mensal','cnpj','cnpj'],caged:['Ministério do Trabalho, Novo Caged',MTE+'novo-caged','mensal','caged','caged'],rais:['Ministério do Trabalho, RAIS',MTE+'rais','anual','rais','rais'],
cadastur:['Ministério do Turismo, Cadastur','https://dados.turismo.gov.br','trimestral','cadastur','cadastur'],mapatur:['Ministério do Turismo, Mapa do Turismo Brasileiro','https://www.mapa.turismo.gov.br/mapa/init.html#/home','contínua','mapatur','mapatur'],fungetur:['Ministério do Turismo, Fungetur','https://dados.turismo.gov.br','periódica, sem calendário fixo','fungetur','fungetur'],
antt:['ANTT, licenças de fretamento','https://dados.antt.gov.br/dataset/sisaut-nacional-internacional','mensal','antt','antt'],valor:['DEE-RS, valor adicionado do turismo','https://turismo.dee.rs.gov.br/','anual','valor','valor'],iatur:['IBGE, Pesquisa Mensal de Serviços','https://sidra.ibge.gov.br/tabela/8694','mensal','iatur','iatur'],
anac:['Anac, dados estatísticos do transporte aéreo','https://sistemas.anac.gov.br/dadosabertos/Voos%20e%20opera%C3%A7%C3%B5es%20a%C3%A9reas/Dados%20Estat%C3%ADsticos%20do%20Transporte%20A%C3%A9reo/','mensal','fronteira','anac'],pam:['IBGE, Produção Agrícola Municipal','https://sidra.ibge.gov.br/tabela/1613','anual','ibge','agro']};
const USO={'k-mei':['cnpj'],'g-mes':['cnpj'],'g-saldo':['cnpj'],'g-coorte':['cnpj'],'g-bai':['cnpj'],'tb-lac':['cnpj'],'g-acum':['caged'],'g-heat':['caged'],'g-eseg':['caged'],'g-comp':['cnpj','caged','rais'],'g-terr':['caged','rais'],'tb-cnae':['caged','rais'],'tb-ocu':['caged'],'g-sal':['caged'],'g-perfil':['caged','rais'],
'tb-cad':['cadastur'],'g-cats':['cadastur'],'g-tipos':['cadastur'],'g-leis':['cadastur'],'tb-rede':['cadastur'],'mt-cat':['mapatur','fungetur'],'g-notas':['mapatur'],'tb-pos':['mapatur'],'tb-dec':['mapatur','cadastur'],'fre-t':['antt'],'g-fre':['antt'],'tb-fre':['antt'],'g-forg':['antt'],'va-t':['valor','iatur'],'g-va':['valor'],'g-vas':['valor'],'g-iat':['iatur'],'tb-aer':['anac'],'g-bvoc':['pam']};
const emp=document.querySelector('#emprego .k b');if(emp){emp.id=emp.id||'k-adm';USO[emp.id]=['caged','rais'];}
const M='jan fev mar abr mai jun jul ago set out nov dez'.split(' '),dia=t=>new Date(t).toLocaleDateString('pt-BR',{timeZone:'America/Sao_Paulo'}),iso=d=>d.split('-').reverse().join('/');
const per=r=>{r=String(r);let m;if(m=r.match(/^(20\d\d)-?(\d\d)$/))return M[m[2]-1]+'/'+m[1];if(m=r.match(/^(20\d\d)-T([1-4])$/))return m[2]+'º tri/'+m[1];return r;};
const partes=k=>{const [,,ritmo,fid,iid]=F[k],f=(st?.fontes||[]).find(x=>x.id===fid),i=(f?.indicadores||[]).find(x=>x.id===iid),t=[];
  if(k==='mapatur'){if(i?.referencia||i?.consultado_em)t.push('consulta em '+per(i.referencia||i.consultado_em));}else if(i?.referencia)t.push(({fungetur:'arquivo de ',cnpj:'base de '}[k]||'dado de ')+per(i.referencia));
  t.push('publicação '+ritmo);
  if(k==='cadastur'&&cs?.publicado_em)t.push('arquivo publicado em '+iso(cs.publicado_em));
  if(f&&f.resultado_coleta!=='success')t.push('sem resposta na última tentativa, mantido o dado anterior');
  if(k!=='mapatur'&&f?.ultima_execucao_ok)t.push('rotina de coleta em '+dia(f.ultima_execucao_ok));
  return t.join(' · ');};
for(const [alvo,ks] of Object.entries(USO)){const e=document.getElementById(alvo);if(!e)continue;const g=e.closest('.k'),cx=g||e.closest('.c');if(!cx)continue;
  const p=document.createElement('p');p.className='fonte';ks.forEach((k,n)=>{const l=document.createElement('span'),a=document.createElement('a');a.href=F[k][1];a.textContent=F[k][0];l.append(n?'':ks.length>1?'Fontes: ':'Fonte: ',a,' · '+partes(k));p.append(l);});
  g?g.after(p):cx.append(p);}
})();
