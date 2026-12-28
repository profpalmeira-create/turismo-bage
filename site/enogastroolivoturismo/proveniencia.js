/* Catálogo de procedência. Referência, publicação na origem e coleta são eventos distintos. */
(function(root){
  'use strict';
  const data=(x)=>{if(!x)return 'Não informada';if(/^\d{4}-\d{2}-\d{2}$/.test(String(x)))return String(x).split('-').reverse().join('/');if(/^\d{2}\/\d{2}\/\d{4}$/.test(String(x)))return String(x);const d=new Date(x);return Number.isNaN(d.getTime())?String(x):d.toLocaleDateString('pt-BR',{timeZone:'America/Sao_Paulo'});};
  // A Secretaria da Agricultura grava a data e a hora do envio no endereço do arquivo: /arquivos/AAAAMM/DDhhmmss-nome.
  const dataArquivo=u=>{const m=String(u||'').match(/agricultura\.rs\.gov\.br\/upload\/arquivos\/(20\d{2})(0[1-9]|1[0-2])\/(0[1-9]|[12]\d|3[01])([01]\d|2[0-3])[0-5]\d[0-5]\d-/);return m?m[1]+'-'+m[2]+'-'+m[3]:null;};
  function catalogo(d){
    const m=d.meta||{},a=d.azeite_setor||{},u=d.uva_municipio||{},w=d.vinho_vendas||{},ppm=d.egot_alimentos||{},pam=d.egot_pam||{},perfil=d.egot_perfil||{};
    const execucao=id=>d.status_fontes?.fontes?.find(f=>f.id===id)?.ultima_execucao_ok;
    const vinculo={pam:'ibge',vendas:'sisdevin',cad:'cadastur',ppm:'egot_ppm',pam1612:'egot_pam',pam1613:'egot_pam',pop:'egot_perfil',pib:'egot_perfil',cnpj:'cnpj',caged:'caged',rais:'rais'};
    const f=a.fontes||{};
    const src=(nome,url,ref,periodicidade,coletado,publicado)=>({nome,url,ref:ref??'Não informada',periodicidade,coletado_em:coletado??null,publicado_em:publicado??dataArquivo(url)});
    const fontes={
      cadastro:src('SEAPI-RS · Cadastro Olivícola',f.cadastro||'https://www.agricultura.rs.gov.br/pro-oliva','2022','Sem calendário de divulgação informado',null),
      prooliva:src('SEAPI-RS · Pró-Oliva',f.pagina||'https://www.agricultura.rs.gov.br/pro-oliva','Lista sem referência datada','Sem calendário de divulgação informado','25/12/2026'),
      safras:src('SEAPI-RS · Pró-Oliva / safras',f.safras||'https://www.agricultura.rs.gov.br/pro-oliva',a.litros?.slice(0,-1).at(-1)?.[0]??'2025','Por safra; calendário de divulgação não informado',null),
      evolucao:src('SEAPI-RS · Série de azeites',f.evolucao||'https://www.agricultura.rs.gov.br/pro-oliva','2010 a 2024','Divulgação em publicações setoriais, sem calendário fixo informado',null),
      rag:src('SEAPI-RS · Radiografia da Agropecuária Gaúcha',f.rag||'https://www.agricultura.rs.gov.br/','2026','Anual (edição)',null),
      ibraoliva:src('Ibraoliva · levantamento setorial',f.ibraoliva||'https://www.ibraoliva.com.br/','2026','Por safra; calendário de divulgação não informado',null),
      pam:src('IBGE · PAM (tabela 1613)','https://sidra.ibge.gov.br/tabela/1613',d.egot?.ate,'Anual',null),
      uva:src('SEAPI-RS · Sisdevin, processamento de uva',f.uva||'https://www.agricultura.rs.gov.br/dados-uvas-vinhos',u.ano,'Anual (safra)',null),
      resumo:src('SEAPI-RS · Resumo da safra',f.resumo||'https://www.agricultura.rs.gov.br/dados-uvas-vinhos',u.ano,'Anual (safra)',null),
      vendas:src('SEAPI-RS · Sisdevin, vendas','https://www.agricultura.rs.gov.br/dados-uvas-vinhos',w.ate||m.sisdevin_ate,'Mensal',null),
      cad:src('Ministério do Turismo · Cadastur','https://dados.turismo.gov.br/',m.cadastur_rs,'Trimestral (arquivos utilizados)',null),
      ppm:src('IBGE · PPM (tabela 74)','https://sidra.ibge.gov.br/tabela/74',ppm.ate,'Anual',ppm.coletado_em),
      pam1612:src('IBGE · PAM (tabela 1612)','https://sidra.ibge.gov.br/tabela/1612',pam.ate,'Anual',pam.coletado_em),
      pam1613:src('IBGE · PAM (tabela 1613)','https://sidra.ibge.gov.br/tabela/1613',pam.ate,'Anual',pam.coletado_em),
      pop:src('IBGE · Estimativas da população (tabela 6579)','https://sidra.ibge.gov.br/tabela/6579',perfil.indicadores?.pop?.referencia,'Anual',perfil.coletado_em),
      pib:src('IBGE · PIB dos municípios (tabela 5938)','https://sidra.ibge.gov.br/tabela/5938',perfil.indicadores?.pib?.referencia,'Anual',perfil.coletado_em),
      cnpj:src('Receita Federal · Dados Abertos CNPJ','https://dados.gov.br/dados/conjuntos-dados/cadastro-nacional-da-pessoa-juridica---cnpj',m.cnpj_base,'Mensal',null),
      caged:src('MTE · Novo Caged','https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/acoes-e-programas/programas-projetos-acoes-obras-e-atividades/estatisticas-trabalho/novo-caged',m.caged_periodo&&m.caged_ano?m.caged_periodo+'/'+m.caged_ano:m.caged_ate,'Mensal',null),
      rais:src('MTE · RAIS anual','https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/acoes-e-programas/programas-projetos-acoes-obras-e-atividades/estatisticas-trabalho/rais',m.rais_ano,'Anual',null),
      leis:src('Legislação municipal · links individuais na tabela','https://www.enogastroolivoturismo.com/','Leis e projetos com datas próprias','Conforme publicação oficial','25/12/2026')
    };
    for(const [k,x] of Object.entries(fontes)){x.monitor_id=vinculo[k]??null;x.ultima_execucao_ok=x.monitor_id?execucao(x.monitor_id)??null:null;}
    return fontes;
  }
  function detalhes(x){return 'Referência: '+(x.ref??'Não informada')+' · Divulgação: '+(x.periodicidade||'Não informada')+' · Última publicação na origem: '+data(x.publicado_em)+' · Última coleta/consulta registrada: '+data(x.coletado_em)+(x.monitor_id?' · Última execução bem-sucedida da rotina: '+data(x.ultima_execucao_ok):'');}
  // Nos números do topo só entra o que se conhece; a ficha completa, com o que a fonte não informa, fica junto de cada gráfico.
  function resumo(x){const t=['Dado de '+(x.ref??'período não informado')];if(x.publicado_em)t.push('arquivo publicado em '+data(x.publicado_em));if(x.coletado_em)t.push('coleta em '+data(x.coletado_em));t.push('divulgação: '+String(x.periodicidade||'não informada').replace(/^./,c=>c.toLowerCase()).replace(/; calendário de divulgação não informado$/,''));return t.join(' · ');}
  const api={catalogo,detalhes,resumo,data,dataArquivo};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;
  if(!root?.document)return;
  root.EGOTProveniencia=api;
  const doc=root.document, get=id=>doc.getElementById(id);
  const carregar=async n=>{try{const r=await fetch('../data/'+n+'.json',{cache:'no-cache'});return r.ok?await r.json():null}catch{return null}};
  const nomes=['meta','status_fontes','azeite_setor','uva_municipio','vinho_vendas','egot','egot_alimentos','egot_pam','egot_perfil'];
  Promise.all(nomes.map(async n=>[n,await carregar(n)])).then(pares=>{
    const cat=catalogo(Object.fromEntries(pares));
    const m={
      'g-li':['evolucao','safras','ibraoliva'],'g-ar':['evolucao','rag'],'tb-es':['cadastro','rag','ibraoliva'],'g-di':['cadastro','pam'],
      'f-res':['cadastro','pam','uva','prooliva','cad'],'f-ol':['pam'],'f-vi':['pam'],'g-uv':['resumo'],'g-pr':['rag'],'g-ve':['vendas'],'g-vf':['uva'],
      'l-vis':['prooliva'],'g-ma':['prooliva'],'tb-ro':['cadastro','prooliva','cad'],'tb-lei':['leis'],'lista':['cadastro','pam','uva','safras','ibraoliva','vendas','prooliva']
    };
    function mostra(id,keys){
      const el=get(id);if(!el)return;
      const base=el.tagName==='TBODY'?el.closest('.t')||el.closest('table'):el;
      let note=get('prov-'+id);
      if(!note){note=doc.createElement('div');note.id='prov-'+id;note.className='egot-proveniencia nota';base.insertAdjacentElement('afterend',note);}
      note.replaceChildren();
      for(const k of keys){
        const x=cat[k];if(!x)continue;
        const line=doc.createElement('div'),link=doc.createElement('a');link.href=x.url;link.textContent=x.nome;line.append(link,doc.createTextNode(' · '+detalhes(x)));note.append(line);
      }
    }
    for(const [id,keys] of Object.entries(m))mostra(id,keys);
    const sel=get('ind'),mapKeys=['cadastro','cadastro','prooliva','pam','pam','uva','uva','cad','cad'];
    if(sel){
      const atualiza=()=>{const k=mapKeys[Number(sel.value)]||'cadastro';mostra('g-mapa',[k]);mostra('g-rank',[k]);};
      sel.addEventListener('change',atualiza);new MutationObserver(atualiza).observe(sel,{childList:true});atualiza();
    }
    const dt=Array.from(doc.querySelectorAll('.kp dt'));
    [['safras','ibraoliva'],['evolucao','rag'],['cadastro'],['resumo']].forEach((ks,i)=>{
      if(!dt[i])return;
      const note=doc.createElement('small');note.className='egot-kp-fonte';
      for(const k of ks){const x=cat[k];const link=doc.createElement('a');link.href=x.url;link.textContent=x.nome;const linha=doc.createElement('span');linha.style.display='block';linha.append(link,doc.createTextNode(' · '+resumo(x)));note.append(linha);}
      dt[i].append(note);
    });
  });
})(typeof window!=='undefined'?window:null);
