/* Comparação municipal: somente dados públicos já tratados pelo painel. */
(function(root) {
  'use strict';
  const numero = v => typeof v === 'number' && Number.isFinite(v) ? v : null;
  const campo = (obj, ...keys) => keys.reduce((o, k) => o == null ? undefined : o[k], obj);
  const resultado = (fonte, v, ausente='Sem registro na base') => {
    if (!fonte) return {valor:null, situacao:'Fonte indisponível'};
    const n = numero(v);
    return n === null ? {valor:null,situacao:ausente} : {valor:n,situacao:'Disponível'};
  };
  const csvCell = v => '"' + String(v ?? '').replace(/"/g,'""') + '"';
  const csv = rows => '\uFEFF' + rows.map(r => r.map(csvCell).join(';')).join('\r\n');
  const prov=typeof module!=='undefined'&&module.exports?require('./proveniencia.js'):root?.EGOTProveniencia;
  function indicadores(d, anoPpm, anoPam) {
    const {egot:e,azeite_setor:a,uva_municipio:u,rs_cadastur:c,meta:m} = d;
    const i = e?.anos?.length - 1;
    const ambigua='Sem ocorrência registrada ou não informado (a base não distingue)';
    const pam = (cod,p,k) => resultado(e, campo(e,'series',cod,p,k,i),ambigua);
    const cad = (cod,k) => resultado(c,campo(c,cod,k),ambigua);
    const uva = (cod,k) => {
      const v=campo(u,'kg',cod,u?.ano);
      return resultado(u,k===null && Array.isArray(v) && numero(v[0])!==null && numero(v[1])!==null ? v[0]+v[1] : k===null ? null : campo(v,k),ambigua);
    };
    const fontePAM='IBGE · PAM (tabela 1613)', linkPAM='https://sidra.ibge.gov.br/tabela/1613';
    const fonteCad='Ministério do Turismo · Cadastur', linkCad='https://dados.turismo.gov.br/';
    const cadastro='SEAPI-RS · Cadastro Olivícola', linkCadastro=a?.fontes?.cadastro;
    const sis='SEAPI-RS · Sisdevin', linkSis=a?.fontes?.uva || 'https://www.agricultura.rs.gov.br/dados-uvas-vinhos';
    const cat=prov.catalogo(d);
    const item=(grupo,nome,unidade,fonte,ref,url,ler,key,id)=>{const chave_fonte=key|| (fonte===fontePAM?'pam':fonte===fonteCad?'cad':fonte===cadastro?'cadastro':'uva');const x=cat[chave_fonte];return {id,chave_fonte,grupo,nome,unidade,fonte,ref:ref||'n/d',url:url||x?.url,periodicidade:x?.periodicidade||'Não informada',coletado_em:x?.coletado_em||null,publicado_em:x?.publicado_em||null,monitor_id:x?.monitor_id||null,ultima_execucao_ok:x?.ultima_execucao_ok||null,ler};};
    const items = [
      item('Olivoturismo','Área plantada de olivais','ha',cadastro,'2022',linkCadastro,cod=>resultado(a,campo(a,'cadastro',cod,'ha'),ambigua),'cadastro','oliva_area_plantada'),
      item('Olivoturismo','Produtores de oliva','produtores',cadastro,'2022',linkCadastro,cod=>resultado(a,campo(a,'cadastro',cod,'prod'),ambigua),'cadastro','oliva_produtores'),
      item('Olivoturismo','Área destinada à colheita de azeitona','ha',fontePAM,e?.ate,linkPAM,cod=>pam(cod,'azeitona','area'),'pam','pam_azeitona_area'),
      item('Olivoturismo','Azeitonas colhidas','t',fontePAM,e?.ate,linkPAM,cod=>pam(cod,'azeitona','t'),'pam','pam_azeitona_quantidade'),
      item('Enoturismo','Área destinada à colheita de uva','ha',fontePAM,e?.ate,linkPAM,cod=>pam(cod,'uva','area'),'pam','pam_uva_area'),
      item('Enoturismo','Uvas colhidas','t',fontePAM,e?.ate,linkPAM,cod=>pam(cod,'uva','t'),'pam','pam_uva_quantidade'),
      item('Enoturismo','Uvas processadas pelas vinícolas','kg',sis,u?.ano,linkSis,cod=>uva(cod,null),'uva','sisdevin_uva_total'),
      item('Enoturismo','Uvas viníferas processadas','kg',sis,u?.ano,linkSis,cod=>uva(cod,1),'uva','sisdevin_uva_vinifera'),
      item('Gastronomia e serviços','Restaurantes, cafeterias e bares cadastrados','registros',fonteCad,m?.cadastur_rs,linkCad,cod=>cad(cod,'restaurantes'),'cad','cad_restaurantes'),
      item('Gastronomia e serviços','Meios de hospedagem cadastrados','registros',fonteCad,m?.cadastur_rs,linkCad,cod=>cad(cod,'hospedagem'),'cad','cad_hospedagem'),
      item('Gastronomia e serviços','Leitos informados','leitos',fonteCad,m?.cadastur_rs,linkCad,cod=>cad(cod,'leitos'),'cad','cad_leitos'),
      item('Gastronomia e serviços','Guias de turismo cadastrados','registros',fonteCad,m?.cadastur_rs,linkCad,cod=>cad(cod,'guias'),'cad','cad_guias')
    ];
    // Contrato de indicadores independente da disponibilidade dos arquivos.
    // Os metadados fixos preservam a identidade das fichas quando uma fonte falha.
    const ppm=d.egot_alimentos;
    if('egot_alimentos' in d){
      const ano=ppm?.anos?.includes(anoPpm)?anoPpm:ppm?.ate;
      const j=Array.isArray(ppm?.anos)?ppm.anos.indexOf(ano):-1;
      for(const [prefixo,produto,unidade] of [['leite','Leite','Mil litros'],['mel','Mel de abelha','Quilogramas'],['ovos','Ovos de galinha','Mil dúzias']]){
        for(const [sufixo,medida,u] of [['q','quantidade produzida',unidade],['v','valor da produção','Mil Reais']]){
          const k=prefixo+sufixo, disponivel=j>=0&&ppm?.series&&ppm?.indicadores?.[k]?ppm:null;
          items.push(item('Produção alimentar (PPM)',produto+' — '+medida,u,ppm?.fonte?.nome||cat.ppm.nome,disponivel?ano:null,ppm?.fonte?.url||cat.ppm.url,cod=>{
            const v=campo(disponivel,'series',cod,k,j);
            const situacao=v==='X'?'Dado inibido pelo IBGE':v==='..'?'Não se aplica':v==='...'?'Dado não disponível':'Sem registro na base';
            return resultado(disponivel,v,situacao);
          },'ppm','ppm_'+k));
        }
      }
    }
    const p=d.egot_pam;
    if('egot_pam' in d){
      const ano=p?.anos?.includes(anoPam)?anoPam:p?.ate;
      const j=Array.isArray(p?.anos)?p.anos.indexOf(ano):-1;
      for(const [prefixo,produto,tabela] of [['2697','Cebola',1612],['2708','Mandioca',1612],['2715','Tomate',1612],['2733','Laranja',1613],['2735','Maçã',1613],['2742','Pêssego',1613]]){
        const key='pam'+tabela,fonte=cat[key];
        for(const [sufixo,medida,u] of [['q','quantidade produzida','Toneladas'],['v','valor da produção','Mil Reais']]){
          const k=prefixo+sufixo,disponivel=j>=0&&p?.series&&p?.indicadores?.[k]?p:null;
          items.push(item('Culturas agrícolas (PAM)',produto+' — '+medida,u,fonte.nome,disponivel?ano:null,fonte.url,cod=>{
            const v=campo(disponivel,'series',cod,k,j);
            return resultado(disponivel,v,v==='X'?'Dado inibido pelo IBGE':v==='..'?'Não se aplica':v==='...'?'Dado não disponível':'Célula não retornada pelo SIDRA');
          },key,'pam_'+k));
        }
      }
    }
    const perfil=d.egot_perfil;
    if('egot_perfil' in d)for(const [k,nome,unidade] of [['pop','População residente estimada','Pessoas'],['pib','PIB a preços correntes','Mil Reais']]){
      const x=cat[k],info=perfil?.indicadores?.[k],disponivel=info&&perfil?.series?perfil:null;
      items.push(item('Perfil econômico e demográfico',nome,unidade,x.nome,disponivel?info.referencia:null,x.url,cod=>resultado(disponivel,campo(disponivel,'series',cod,k)),k,'perfil_'+k));
    }
    const norm=s=>String(s??'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]/g,'');
    const reg=(src,cod,key)=>{const base=Array.isArray(src)&&src.length?src:null;const nome=norm(d.rs_municipios?.[cod]);const row=base&&nome?base.find(r=>norm(r.municipio)===nome):null;return resultado(base,row?.[key],'Fora do recorte de 22 municípios ou sem registro')};
    if('regiao_empresas' in d) for(const [k,t] of [['ativas','Estabelecimentos ativos em ACTs'],['mei','MEI em ACTs']]){
      const x=cat.cnpj;items.push(item('Empresas e empregos turísticos (recorte regional)',t,'registros',x.nome,x.ref,x.url,cod=>reg(d.regiao_empresas,cod,k),'cnpj','cnpj_'+k));
    }
    if('regiao_emprego' in d){
      for(const [k,t] of [['admissoes','Admissões em ACTs (acumulado no ano)'],['desligamentos','Desligamentos em ACTs (acumulado no ano)'],['saldo','Saldo de empregos em ACTs (acumulado no ano)']]){
        const x=cat.caged;items.push(item('Empresas e empregos turísticos (recorte regional)',t,'vínculos',x.nome,x.ref,x.url,cod=>reg(d.regiao_emprego,cod,k),'caged','caged_'+k));
      }
      const x=cat.rais;items.push(item('Empresas e empregos turísticos (recorte regional)','Estoque de vínculos em ACTs (RAIS)','vínculos',x.nome,x.ref,x.url,cod=>reg(d.regiao_emprego,cod,'dez'),'rais','rais_estoque'));
    }
    return items;
  }
  function exportar(municipios, codigos, items) {
    const linhas=[['codigo_ibge','municipio','grupo','indicador','unidade','valor','situacao','fonte','referencia','url_fonte','periodicidade_divulgacao','ultima_coleta_ou_consulta','ultima_publicacao_na_origem','ultima_execucao_ok','id_indicador']];
    for(const cod of codigos) for(const item of items) {
      const r=item.ler(cod);
      linhas.push([cod,municipios[cod],item.grupo,item.nome,item.unidade,r.valor,r.situacao,item.fonte,item.ref,item.url,item.periodicidade,item.coletado_em,item.publicado_em,item.ultima_execucao_ok,item.id]);
    }
    return csv(linhas);
  }
  const api={numero,resultado,indicadores,exportar};
  if(typeof module!=='undefined'&&module.exports) module.exports=api;
  if(!root?.document) return;
  const doc=root.document;
  const node=(tag,txt,cls)=>{const n=doc.createElement(tag);if(txt!=null)n.textContent=txt;if(cls)n.className=cls;return n};
  const id=s=>doc.getElementById(s);
  const formato=new Intl.NumberFormat('pt-BR',{maximumFractionDigits:2});
  const carregar=async n=>{try{const r=await fetch('../data/'+n+'.json',{cache:'no-cache'});return r.ok?await r.json():null}catch{return null}};
  function statusFontes(status) {
    const box=id('egot-status');
    if(!status?.fontes) {box.textContent='Monitoramento indisponível no momento. As referências individuais continuam na tabela.';return;}
    const p=node('p',null,'nota');
    const t=new Date(status.verificado_em);
    p.textContent='Última verificação registrada: '+(Number.isNaN(t.getTime())?'n/d':t.toLocaleString('pt-BR',{timeZone:'America/Sao_Paulo'}))+' (Brasília). Uma execução bem-sucedida não significa que a fonte publicou nova informação.';
    const lista=node('ul',null,'egot-fontes');
    for(const [fid,iid] of [['ibge','egot'],['cadastur','cadastur'],['cadastur','leitos'],['sisdevin','vendas'],['egot_ppm','ppm'],['egot_pam','pam_alimentos'],['egot_perfil','pop_rs'],['egot_perfil','pib_rs']]){
      const f=status.fontes.find(x=>x.id===fid),i=f?.indicadores?.find(x=>x.id===iid);
      if(!f||!i) continue;
      const li=node('li');li.append(node('strong',i.nome),node('span',f.nome+' · '+(i.referencia||'n/d')));
      const s=f.resultado_coleta==='success'?'Coleta executada':f.resultado_coleta==='failure'?'Falha na coleta; verificar último dado':'Coleta: '+(f.resultado_coleta||'n/d');
      li.append(node('span',s,'nota'));lista.append(li);
    }
    const nota=node('p','O Cadastro Olivícola e o resumo municipal de uva processada não possuem rotina de atualização neste monitor. Novas bases: a data da coleta não é necessariamente a data da publicação oficial.','nota');
    box.replaceChildren(p,lista,nota);
  }
  async function iniciar() {
    const nomes=['rs_municipios','egot','azeite_setor','uva_municipio','rs_cadastur','meta','status_fontes','egot_alimentos','egot_pam','egot_perfil','regiao_empresas','regiao_emprego'];
    const dados=Object.fromEntries(await Promise.all(nomes.map(async n=>[n,await carregar(n)])));
    statusFontes(dados.status_fontes);
    if(!dados.rs_municipios || !Object.keys(dados.rs_municipios).length) {id('egot-comparacao-aviso').textContent='Não foi possível carregar os municípios. Tente atualizar a página.';const aviso=id('cat-status');if(aviso)aviso.textContent='Catálogo indisponível: lista de municípios não carregou. Tente atualizar a página.';return;}
    const municipios=dados.rs_municipios, codigos=Object.keys(municipios).sort((a,b)=>municipios[a].localeCompare(municipios[b],'pt-BR'));
    const inputs=['egot-mun-a','egot-mun-b','egot-mun-c'].map(id);
    const defaults=['4301602','4304358','4317103'];
    for(let j=0;j<inputs.length;j++) {
      if(j===2) inputs[j].append(new Option('Não comparar',''));
      for(const cod of codigos) inputs[j].append(new Option(municipios[cod],cod));
      inputs[j].value=municipios[defaults[j]]?defaults[j]:codigos[j]||'';
      inputs[j].disabled=false;
    }
    const anoPpm=id('egot-ano-ppm'), ppm=dados.egot_alimentos;
    if(ppm?.anos?.length){[...ppm.anos].reverse().forEach(a=>anoPpm.append(new Option(a,a)));anoPpm.value=ppm.ate;anoPpm.disabled=false;}else{anoPpm.append(new Option('Indisponível',''));}
    const anoPam=id('egot-ano-pam'),pam=dados.egot_pam;
    if(pam?.anos?.length){[...pam.anos].reverse().forEach(a=>anoPam.append(new Option(a,a)));anoPam.value=pam.ate;anoPam.disabled=false;}else anoPam.append(new Option('Indisponível',''));
    let items=indicadores(dados,anoPpm.value,anoPam.value); try{root.EGOTCatalogo?.montar(dados,items)}catch(e){console.error('Catálogo EGOT:',e);const aviso=id("cat-status");if(aviso)aviso.textContent="Catálogo temporariamente indisponível; a comparação continua disponível."} const filtro=id('egot-grupo'), botao=id('egot-exportar');
    const grupos=[...new Set(items.map(x=>x.grupo))];
    grupos.forEach(g=>filtro.append(new Option(g,g)));
    filtro.disabled=false;
    const selecionados=()=>[...new Set(inputs.map(s=>s.value).filter(c=>municipios[c]))];
    const filtrados=()=>items.filter(x=>!filtro.value||x.grupo===filtro.value);
    const gsel=id('egot-grafico-ind');
    function grafico(){
      const it=filtrados(),cs=selecionados(),x=it[Number(gsel.value)];
      const b=id('egot-grafico-barras'), fonte=id('egot-grafico-fonte'), leitura=id('egot-grafico-leitura');
      b.replaceChildren();fonte.replaceChildren();leitura.textContent='';
      if(!x)return;
      const vals=cs.map(c=>({nome:municipios[c],...x.ler(c)})), ns=vals.filter(r=>r.valor!==null), max=Math.max(1,...ns.map(r=>Math.abs(r.valor))), negativo=ns.some(r=>r.valor<0);
      b.setAttribute('aria-label',[x.nome,...vals.map(r=>r.nome+': '+(r.valor===null?r.situacao:formato.format(r.valor)+' '+x.unidade))].join('; '));
      for(const r of vals){
        const linha=node('div',null,'egot-barra-linha'),trilho=node('div',null,'egot-barra-trilho');
        if(r.valor!==null){const bar=node('i',null,r.valor<0?'neg':'');const w=Math.abs(r.valor)/max*(negativo?50:100);bar.style.width=w+'%';bar.style.left=(negativo?(r.valor<0?50-w:50):0)+'%';trilho.append(bar)}
        linha.append(node('span',r.nome),trilho,node('span',r.valor===null?'—':formato.format(r.valor)));b.append(linha);
      }
      const a=node('a',x.fonte);a.href=x.url;fonte.append(a,doc.createTextNode(' · '+x.nome+' ('+x.unidade+') · '+prov.detalhes(x)));
      const ordenado=ns.slice().sort((a,b)=>b.valor-a.valor);
      if(ordenado.length>1){const maior=ordenado[0],menor=ordenado.at(-1);leitura.textContent=maior.valor===menor.valor?'Os valores disponíveis são iguais.':'Maior valor entre os selecionados: '+maior.nome+' ('+formato.format(maior.valor)+'). Diferença entre extremos: '+formato.format(maior.valor-menor.valor)+' '+x.unidade+'. Não constitui ranking de qualidade ou desempenho turístico.'}
      else leitura.textContent='Valores insuficientes para comparar os municípios selecionados.';
    }
    gsel.addEventListener('change',grafico);
    function desenhar() {
      const cs=selecionados(), it=filtrados();
      const head=node('tr');head.append(node('th','Indicador / unidade'));cs.forEach(c=>head.append(node('th',municipios[c])));head.append(node('th','Fonte / referência / atualização'));
      id('egot-cab').replaceChildren(head);
      const rows=[];
      for(const x of it){
        const tr=node('tr');const th=node('th',x.nome+' ('+x.unidade+')');th.scope='row';tr.append(th);
        cs.forEach(c=>{const r=x.ler(c),td=node('td',r.valor===null?'—':formato.format(r.valor));if(r.valor===null)td.append(node('small',r.situacao,'egot-sem'));tr.append(td)});
        const src=node('td');if(x.url){const a=node('a',x.fonte);a.href=x.url;src.append(a)}else src.append(node('span',x.fonte));src.append(node('small',prov.detalhes(x),'egot-sem'));tr.append(src);rows.push(tr);
      }
      id('egot-corpo').replaceChildren(...rows);
      const duplicou=inputs.filter(s=>s.value).length!==cs.length;
      id('egot-comparacao-aviso').textContent=cs.length+' município(s) selecionado(s) · '+it.length+' indicadores. '+(duplicou?'Seleções repetidas foram consolidadas. ':'')+'— indica ausência de valor disponível, não produção zero. Períodos e definições podem variar entre fontes.'+(it.some(x=>cs.some(c=>x.ler(c).situacao==='Fonte indisponível'))?' Há fontes indisponíveis nesta consulta; os indicadores foram preservados.':'');
      botao.disabled=cs.length===0;const anterior=gsel.selectedOptions[0]?.textContent;gsel.replaceChildren(...it.map((x,i)=>new Option(x.nome+' ('+x.unidade+')',String(i))));const ix=it.findIndex(x=>x.nome+' ('+x.unidade+')'===anterior);gsel.value=String(ix>=0?ix:0);gsel.disabled=!it.length;grafico();
    }
    inputs.forEach(s=>s.addEventListener('change',desenhar));filtro.addEventListener('change',desenhar);anoPpm.addEventListener('change',()=>{items=indicadores(dados,anoPpm.value,anoPam.value);desenhar()});anoPam.addEventListener('change',()=>{items=indicadores(dados,anoPpm.value,anoPam.value);desenhar()});
    botao.addEventListener('click',()=>{
      const b=new Blob([exportar(municipios,selecionados(),filtrados())],{type:'text/csv;charset=utf-8'});
      const url=URL.createObjectURL(b);const a=node('a');a.href=url;a.download='egot-comparacao-municipal.csv';doc.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);
    });
    id('egot-imprimir').disabled=false;id('egot-imprimir').addEventListener('click',()=>{doc.body.classList.add('egot-print');root.print();});root.addEventListener('afterprint',()=>doc.body.classList.remove('egot-print'));
    desenhar();
  }
  iniciar().catch(()=>{id('egot-comparacao-aviso').textContent='Não foi possível montar a comparação. Atualize a página.'});
})(typeof window!=='undefined'?window:null);
