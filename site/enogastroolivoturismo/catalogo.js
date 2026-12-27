/* EGOT 3.0 — catálogo auditável dos indicadores da comparação municipal. */
(function(root){
  'use strict';
  // Recorte do painel regional existente; não confundir com região turística oficial.
  const REGIAO=Object.freeze(['4301602','4300034','4309654','4304358','4306601','4311502','4302808','4314506','4317103','4316402','4315305','4318309','4300406','4311759','4301875','4322400','4310603','4318002','4311007','4316972','4314175','4314605']);
  const monitor={pam:'ibge',cad:'cadastur',ppm:'egot_ppm',pam1612:'egot_pam',pam1613:'egot_pam',pop:'egot_perfil',pib:'egot_perfil',cnpj:'cnpj',caged:'caged',rais:'rais'};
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
    for(const x of items){
      const regional=regio.has(x.chave_fonte), escopo=regional?REGIAO:municipios;
      let disponiveis=0,zeros=0;
      const situacoes={};
      for(const cod of escopo){
        const r=x.ler(cod), estado=r.situacao||'Não informado';
        situacoes[estado]=(situacoes[estado]||0)+1;
        if(typeof r.valor==='number'&&Number.isFinite(r.valor)){disponiveis++;if(r.valor===0)zeros++;}
      }
      const m=monitor[x.chave_fonte],f=m?d.status_fontes?.fontes?.find(v=>v.id===m):null;
      rows.push({id:slug(x.nome),nome:x.nome,grupo:x.grupo,unidade:x.unidade,
        fonte:x.fonte,url:x.url,ref:x.ref,periodicidade:x.periodicidade,
        publicado_em:x.publicado_em??null,coletado_em:x.coletado_em??null,
        monitor_id:m??null,resultado_coleta:f?.resultado_coleta??null,ultima_execucao_ok:f?.ultima_execucao_ok??null,
        escopo:regional?'Regional (22 municípios)':'Estadual (RS)',municipios_esperados:escopo.length,
        municipios_disponiveis:disponiveis,municipios_sem_valor:escopo.length-disponiveis,zeros_observados:zeros,
        cobertura_percentual:escopo.length?100*disponiveis/escopo.length:null,
        situacoes,nota_metodologica:notas[x.chave_fonte]||'Consultar metodologia da fonte.'});
    }
    return {versao_esquema:1,recorte_regional_codigos_ibge:[...REGIAO],municipios_rs:municipios.length,
      ultima_verificacao:d.status_fontes?.verificado_em??null,indicadores:rows};
  }
  function filtrar(rows,query,group,gap){
    const q=slug(query);return rows.filter(x=>(!q||slug([x.nome,x.fonte,x.grupo,x.id].join(' ')).includes(q))&&(!group||x.grupo===group)&&
      (!gap||(gap==='publicacao'&&!x.publicado_em)||(gap==='coleta'&&!x.coletado_em)||(gap==='cobertura'&&x.municipios_sem_valor>0)||(gap==='falha'&&x.resultado_coleta==='failure')));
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
      by('cat-status').textContent=visible.length+' de '+rows.length+' indicadores carregados.'+(rows.length<38?' Catálogo parcial: uma ou mais bases não carregaram.':'')+(cat.municipios_rs!==497?' Lista municipal incompleta: cobertura estadual requer revisão.':'');
      const pages=Math.max(1,Math.ceil(visible.length/pageSize));page=Math.min(page,pages-1);
      by('cat-pagina').textContent='Página '+(page+1)+' de '+pages;by('cat-anterior').disabled=page===0;by('cat-proxima').disabled=page>=pages-1;
      list.replaceChildren(...visible.slice(page*pageSize,(page+1)*pageSize).map(x=>{
        const article=node('article',null,'cat-item'),h=node('h3',x.nome), p=node('p',x.grupo+' · '+x.unidade+' · '+x.escopo,'cat-sub');
        const link=node('a',x.fonte);link.href=x.url;
        const src=node('p',null,'cat-source');src.append(link,doc.createTextNode(' · '+root.EGOTProveniencia.detalhes(x)));
        const cov=node('p',x.municipios_disponiveis+'/'+x.municipios_esperados+' municípios com valor numérico ('+(x.cobertura_percentual===null?'n/d':fmt.format(x.cobertura_percentual)+'%')+'). '+x.zeros_observados+' zeros observados; '+x.municipios_sem_valor+' sem valor.','cat-cov');
        const meter=node('progress');meter.max=Math.max(1,x.municipios_esperados);meter.value=x.municipios_disponiveis;meter.setAttribute('aria-label','Cobertura de '+x.nome);
        const st=node('p','Monitor: '+(!x.monitor_id?'sem rotina vinculada':x.resultado_coleta==='success'?'última execução bem-sucedida':x.resultado_coleta==='failure'?'falha na última execução; dado anterior pode estar preservado':'sem resultado registrado')+'.','nota');
        const sit=node('p',Object.entries(x.situacoes).map(([k,v])=>k+': '+v).join(' · '),'nota');
        article.append(h,p,src,cov,meter,st,sit,node('p',x.nota_metodologica,'nota'));return article;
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
