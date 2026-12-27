/* EGOT 3.0 — catálogo auditável dos indicadores da comparação municipal. */
(function(root){
  'use strict';
  // Recorte do painel regional existente; não confundir com região turística oficial.
  const REGIAO=Object.freeze(['4301602','4300034','4309654','4304358','4306601','4311502','4302808','4314506','4317103','4316402','4315305','4318309','4300406','4311759','4301875','4322400','4310603','4318002','4311007','4316972','4314175','4314605']);
  const bases={cadastro:'azeite_setor',pam:'egot',uva:'uva_municipio',cad:'rs_cadastur',ppm:'egot_alimentos',pam1612:'egot_pam',pam1613:'egot_pam',pop:'egot_perfil',pib:'egot_perfil',cnpj:'regiao_empresas',caged:'regiao_emprego',rais:'regiao_emprego'};
  const esparsas=new Set(['cadastro','pam','uva','cad']);
  const nomesBases={rs_municipios:'Lista de municípios',egot:'PAM — olivais e vinhedos',azeite_setor:'Cadastro Olivícola',uva_municipio:'Sisdevin — processamento de uva',rs_cadastur:'Cadastur estadual',egot_alimentos:'PPM',egot_pam:'PAM — culturas agrícolas',egot_perfil:'Perfil municipal',regiao_empresas:'Empresas regionais',regiao_emprego:'Emprego regional',meta:'Referências das bases',status_fontes:'Monitoramento das fontes'};
  // Definições editoriais do catálogo, baseadas nos indicadores coletados.
  // Não são transcrições de manuais das fontes nem estimativas do impacto turístico.
  const definicoes={
    oliva_area_plantada:'Área plantada com oliveiras, incluindo plantas jovens.',
    oliva_produtores:'Produtores identificados no Cadastro Olivícola.',
    pam_azeitona_area:'Área destinada à colheita de azeitonas.',
    pam_azeitona_quantidade:'Quantidade de azeitonas colhidas.',
    pam_uva_area:'Área destinada à colheita de uva.',
    pam_uva_quantidade:'Quantidade de uvas colhidas.',
    sisdevin_uva_total:'Uvas americanas, híbridas e viníferas processadas pelas vinícolas.',
    sisdevin_uva_vinifera:'Uvas viníferas processadas; subconjunto do total, não somar.',
    cad_restaurantes:'Registros de restaurantes, cafeterias e bares na base Cadastur.',
    cad_hospedagem:'Registros de meios de hospedagem na base Cadastur.',
    cad_leitos:'Leitos informados na base Cadastur; não é contagem de estabelecimentos nem capacidade total do município.',
    cad_guias:'Registros de guias de turismo.',
    ppm_leiteq:'Volume de leite produzido no município no ano de referência, expresso em milhares de litros (1 corresponde a 1.000 litros). Não mede venda de leite nem produção de derivados.',
    ppm_leitev:'Valor monetário nominal atribuído à produção de leite do município no ano de referência, em milhares de reais. Não é lucro nem faturamento de laticínios.',
    ppm_melq:'Quantidade de mel de abelha produzida no município no ano de referência, em quilogramas. Não mede número de colmeias nem volume comercializado.',
    ppm_melv:'Valor monetário nominal atribuído à produção de mel de abelha do município no ano de referência, em milhares de reais. Não é lucro nem receita de experiências turísticas.',
    ppm_ovosq:'Quantidade de ovos de galinha produzida no município no ano de referência, em milhares de dúzias (1 corresponde a 12.000 ovos). Não é o número de galinhas.',
    ppm_ovosv:'Valor monetário nominal atribuído à produção de ovos de galinha do município no ano de referência, em milhares de reais. Não é o valor das vendas do comércio varejista.',
    pam_2697q:'Quantidade de cebola produzida no município no ano de referência, em toneladas (lavoura temporária). Não representa área colhida nem consumo local.',
    pam_2697v:'Valor monetário nominal atribuído à produção municipal de cebola no ano de referência, em milhares de reais. Não é faturamento do comércio de cebola.',
    pam_2708q:'Quantidade de mandioca produzida no município no ano de referência, em toneladas (lavoura temporária). Não mede a produção de farinha ou outros derivados.',
    pam_2708v:'Valor monetário nominal atribuído à produção municipal de mandioca no ano de referência, em milhares de reais. Não inclui uma estimativa do faturamento de derivados.',
    pam_2715q:'Quantidade de tomate produzida no município no ano de referência, em toneladas (lavoura temporária). Não mede produtos industrializados de tomate.',
    pam_2715v:'Valor monetário nominal atribuído à produção municipal de tomate no ano de referência, em milhares de reais. Não é receita do processamento ou varejo.',
    pam_2733q:'Quantidade de laranja produzida no município no ano de referência, em toneladas (lavoura permanente). Não mede litros de suco produzidos.',
    pam_2733v:'Valor monetário nominal atribuído à produção municipal de laranja no ano de referência, em milhares de reais. Não é receita de sucos ou outros derivados.',
    pam_2735q:'Quantidade de maçã produzida no município no ano de referência, em toneladas (lavoura permanente). Não mede a área dos pomares nem o volume comercializado.',
    pam_2735v:'Valor monetário nominal atribuído à produção municipal de maçã no ano de referência, em milhares de reais. Não é receita de vendas no varejo.',
    pam_2742q:'Quantidade de pêssego produzida no município no ano de referência, em toneladas (lavoura permanente). Não mede produção de conservas ou doces.',
    pam_2742v:'Valor monetário nominal atribuído à produção municipal de pêssego no ano de referência, em milhares de reais. Não é faturamento da indústria de conservas.',
    perfil_pop:'Estimativa do número de pessoas residentes no município na referência publicada pelo IBGE. Não corresponde ao fluxo de turistas ou à população temporariamente presente.',
    perfil_pib:'Valor da produção econômica final no município no ano de referência, a preços correntes, expresso em milhares de reais. Abrange a economia municipal, não somente o turismo; não é PIB por habitante.',
    cnpj_ativas:'Estabelecimentos ativos classificados em ACTs.',
    cnpj_mei:'Microempreendedores individuais em ACTs; subconjunto dos ativos, não somar.',
    caged_admissoes:'Admissões acumuladas no ano até o período indicado.',
    caged_desligamentos:'Desligamentos acumulados no ano até o período indicado.',
    caged_saldo:'Admissões menos desligamentos acumulados no ano até o período indicado.',
    rais_estoque:'Estoque de vínculos formais na referência anual da RAIS.'
  };
  const regio=new Set(['cnpj','caged','rais']);
  const slug=s=>String(s??'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
  const notas={
    cadastro:'Levantamento cadastral, não série anual. Área plantada inclui olivais jovens.',
    pam:'Produção agrícola municipal; área destinada à colheita não é área total plantada. Não mede visitação.',
    uva:'Vínculo ao município da vinícola que processa a uva, não necessariamente ao produtor ou ao vinhedo.',
    cad:'Registros no Cadastur, não o universo de estabelecimentos ou visitantes. A obrigação de cadastro varia por atividade.',
    ppm:'Produção pecuária municipal. Valores monetários nominais da produção, não receita turística.',
    pam1612:'Culturas temporárias. Quantidade e valor nominal da produção agrícola, não faturamento turístico.',
    pam1613:'Culturas permanentes. Quantidade e valor nominal da produção agrícola, não faturamento turístico.',
    pop:'Estimativa anual de população residente; referência própria.',
    pib:'PIB municipal a preços correntes, em mil reais. Não é renda domiciliar nem crescimento real.',
    cnpj:'Estabelecimentos em atividades características do turismo (ACTs), recorte regional. Não comprova oferta turística efetiva.',
    caged:'Movimentação de vínculos formais em ACTs. Saldo é admissões menos desligamentos; não é estoque de empregos.',
    rais:'Estoque de vínculos formais em ACTs, no recorte regional. Não mede empregos informais nem visitantes.'
  };
  function construir(d,items){
    const municipios=Object.keys(d.rs_municipios||{}), rows=[];
    const indisponiveis=Object.keys(nomesBases).filter(k=>!d[k]||(k==='status_fontes'&&!Array.isArray(d[k].fontes)));
    for(const x of items){
      const regional=regio.has(x.chave_fonte), escopo=regional?REGIAO:municipios;
      let disponiveis=0,zeros=0;
      const situacoes={};
      for(const cod of escopo){
        const r=x.ler(cod), estado=r.situacao||'Não informado';
        situacoes[estado]=(situacoes[estado]||0)+1;
        if(typeof r.valor==='number'&&Number.isFinite(r.valor)){disponiveis++;if(r.valor===0)zeros++;}
      }
      const m=x.monitor_id,f=m?d.status_fontes?.fontes?.find(v=>v.id===m):null;
      const baseIndisponivel=!d[bases[x.chave_fonte]]||!!situacoes['Fonte indisponível'];
      if(baseIndisponivel&&!indisponiveis.includes(bases[x.chave_fonte]))indisponiveis.push(bases[x.chave_fonte]);
      const modo=baseIndisponivel?'indisponivel':esparsas.has(x.chave_fonte)?'registros_sem_cobertura':(!regional&&municipios.length!==497)?'recorte_incompleto':'cobertura_numerica';
      rows.push({id:x.id,nome:x.nome,grupo:x.grupo,unidade:x.unidade,
        fonte:x.fonte,url:x.url,ref:x.ref,periodicidade:x.periodicidade,
        publicado_em:x.publicado_em??null,coletado_em:x.coletado_em??null,
        monitor_id:m??null,resultado_coleta:f?.resultado_coleta??null,ultima_execucao_ok:f?.ultima_execucao_ok??null,
        escopo:regional?'Regional (22 municípios)':'Estadual (RS)',municipios_esperados:regional?REGIAO.length:497,municipios_consultados:escopo.length,
        modo_disponibilidade:modo,base_indisponivel:baseIndisponivel,monitor_disponivel:Array.isArray(d.status_fontes?.fontes),
        municipios_disponiveis:baseIndisponivel?null:disponiveis,municipios_sem_valor:baseIndisponivel||modo==='registros_sem_cobertura'?null:escopo.length-disponiveis,zeros_observados:baseIndisponivel?null:zeros,
        cobertura_percentual:modo==='cobertura_numerica'&&escopo.length?100*disponiveis/escopo.length:null,
        situacoes,definicao:definicoes[x.id]||'Definição ainda não documentada.',nota_metodologica:notas[x.chave_fonte]||'Consultar metodologia da fonte.'});
    }
    return {versao_esquema:2,gerado_em:new Date().toISOString(),autoria:'Eduardo Mauch Palmeira — Observatório EGOT',condicoes_uso:'https://github.com/profpalmeira-create/turismo-bage/blob/main/LICENSE',bases_indisponiveis:indisponiveis,monitor_disponivel:Array.isArray(d.status_fontes?.fontes),recorte_regional_codigos_ibge:[...REGIAO],municipios_rs:municipios.length,
      ultima_verificacao:d.status_fontes?.verificado_em??null,indicadores:rows};
  }
  function filtrar(rows,query,group,gap){
    const q=slug(query).split('-').filter(Boolean);return rows.filter(x=>q.every(t=>slug([x.nome,x.fonte,x.grupo,x.id].join(' ')).includes(t.replace(/s$/,'')))&&(!group||x.grupo===group)&&
      (!gap||(gap==='publicacao'&&!x.publicado_em)||(gap==='coleta'&&!x.coletado_em)||(gap==='cobertura'&&x.modo_disponibilidade==='cobertura_numerica'&&x.municipios_sem_valor>0)||(gap==='indisponivel'&&x.base_indisponivel)||(gap==='falha'&&x.resultado_coleta==='failure')));
  }
  const api={construir,filtrar,REGIAO};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;
  if(!root?.document)return;
  root.EGOTCatalogo=api;
  api.montar=function(d,items){
    const doc=root.document, by=id=>doc.getElementById(id), box=by('catalogo');
    if(!box)return;
    const node=(tag,txt,cls)=>{const e=doc.createElement(tag);if(txt!=null)e.textContent=txt;if(cls)e.className=cls;return e;};
    const cat=construir(d,items), rows=cat.indicadores, fmt=new Intl.NumberFormat('pt-BR',{maximumFractionDigits:1});
    const group=by('cat-grupo'), search=by('cat-busca'), gap=by('cat-lacuna'), list=by('cat-lista');
    group.replaceChildren(new Option('Todos os grupos',''),...[...new Set(rows.map(x=>x.grupo))].map(g=>new Option(g,g)));
    by('cat-total').textContent=rows.length;
    by('cat-escopo').textContent=rows.filter(x=>x.escopo.startsWith('Estadual')).length+' / '+rows.filter(x=>x.escopo.startsWith('Regional')).length;
    by('cat-sem-publicacao').textContent=rows.filter(x=>!x.publicado_em).length;
    by('cat-sem-coleta').textContent=rows.filter(x=>!x.coletado_em).length;
    by('cat-verificado').textContent='Última verificação do monitor: '+root.EGOTProveniencia.data(cat.ultima_verificacao)+'. O catálogo usa o período mais recente de cada base, não o ano escolhido na comparação.';
    let page=0; const pageSize=9;
    function render(){
      const visible=filtrar(rows,search.value,group.value,gap.value);
      by('cat-status').textContent=visible.length+' de '+rows.length+' fichas apresentadas.'+(cat.bases_indisponiveis.length?' Dados de fontes indisponíveis (fichas preservadas): '+cat.bases_indisponiveis.map(k=>nomesBases[k]).join(', ')+'.':'')+(cat.municipios_rs!==497?' Lista municipal incompleta: cobertura estadual requer revisão.':'')+(!cat.monitor_disponivel?' Monitoramento indisponível; não é possível verificar falhas de coleta.':'');
      const pages=Math.max(1,Math.ceil(visible.length/pageSize));page=Math.min(page,pages-1);
      by('cat-pagina').textContent='Página '+(page+1)+' de '+pages;by('cat-anterior').disabled=page===0;by('cat-proxima').disabled=page>=pages-1;
      list.replaceChildren(...visible.slice(page*pageSize,(page+1)*pageSize).map(x=>{
        const article=node('article',null,'cat-item'),h=node('h3',x.nome), p=node('p',x.grupo+' · '+x.unidade+' · '+x.escopo,'cat-sub');
        const link=node('a',x.fonte);link.href=x.url;
        const src=node('p',null,'cat-source');src.append(link,doc.createTextNode(' · '+root.EGOTProveniencia.detalhes(x)));
        const cov=node('p',x.base_indisponivel?'Base indisponível nesta consulta. Cobertura não calculada.':
          x.modo_disponibilidade==='registros_sem_cobertura'?x.municipios_disponiveis+' municípios com valor registrado de '+x.municipios_esperados+'. '+x.zeros_observados+' zeros observados. A base não distingue ausência de ocorrência de ausência de informação; cobertura não calculável.':
          x.modo_disponibilidade==='recorte_incompleto'?'Lista municipal incompleta; cobertura não calculada.':x.municipios_disponiveis+'/'+x.municipios_esperados+' municípios com valor numérico ('+(x.cobertura_percentual===null?'n/d':fmt.format(x.cobertura_percentual)+'%')+'). '+x.zeros_observados+' zeros observados; '+x.municipios_sem_valor+' sem valor.','cat-cov');
        const meter=node('progress');meter.max=Math.max(1,x.municipios_esperados);meter.value=x.municipios_disponiveis;meter.setAttribute('aria-label','Cobertura de '+x.nome);
        const estados={success:'última execução bem-sucedida (não comprova novo download)',failure:'falha na última execução; dado anterior pode estar preservado',skipped:'execução ignorada',cancelled:'execução cancelada'};
        const st=node('p','Monitor: '+(!x.monitor_id?'sem rotina vinculada':!x.monitor_disponivel?'indisponível nesta consulta':estados[x.resultado_coleta]||'sem resultado registrado')+'.','nota');
        const sit=node('p',Object.entries(x.situacoes).map(([k,v])=>k+': '+v).join(' · '),'nota');
        article.append(h,p,node('p',x.definicao,'nota'),src,cov);if(x.cobertura_percentual!==null)article.append(meter);article.append(st,sit,node('p',x.nota_metodologica,'nota'));return article;
      }));
      if(!visible.length)list.append(node('p','Nenhum indicador corresponde aos filtros.'));
    }
    const reset=()=>{page=0;render()};search.addEventListener('input',reset);group.addEventListener('change',reset);gap.addEventListener('change',reset);
    by('cat-anterior').addEventListener('click',()=>{if(page>0){page--;render()}});by('cat-proxima').addEventListener('click',()=>{page++;render()});
    by('cat-exportar').addEventListener('click',()=>{
      const blob=new Blob([JSON.stringify(cat,null,2)],{type:'application/json;charset=utf-8'});
      const url=URL.createObjectURL(blob), a=node('a');a.href=url;a.download='egot-catalogo-indicadores.json';doc.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);
    });
    [search,group,gap,by('cat-exportar')].forEach(e=>e.disabled=false);render();
  };
})(typeof window!=='undefined'?window:null);
