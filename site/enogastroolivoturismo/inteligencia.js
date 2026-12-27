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
  function indicadores(d, anoPpm) {
    const {egot:e,azeite_setor:a,uva_municipio:u,rs_cadastur:c,meta:m} = d;
    const i = e?.anos?.length - 1;
    const pam = (cod,p,k) => resultado(e, campo(e,'series',cod,p,k,i),'Não disponível na série');
    const cad = (cod,k) => resultado(c,campo(c,cod,k));
    const uva = (cod,k) => {
      const v=campo(u,'kg',cod,u?.ano);
      return resultado(u,k===null && Array.isArray(v) && numero(v[0])!==null && numero(v[1])!==null ? v[0]+v[1] : k===null ? null : campo(v,k));
    };
    const fontePAM='IBGE · PAM (tabela 1613)', linkPAM='https://sidra.ibge.gov.br/tabela/1613';
    const fonteCad='Ministério do Turismo · Cadastur', linkCad='https://dados.turismo.gov.br/';
    const cadastro='SEAPI-RS · Cadastro Olivícola', linkCadastro=a?.fontes?.cadastro;
    const sis='SEAPI-RS · Sisdevin', linkSis=a?.fontes?.uva || 'https://www.agricultura.rs.gov.br/dados-uvas-vinhos';
    const item=(grupo,nome,unidade,fonte,ref,url,ler)=>({grupo,nome,unidade,fonte,ref:ref||'n/d',url,ler});
    const items = [
      item('Olivoturismo','Área plantada de olivais','ha',cadastro,'2022',linkCadastro,cod=>resultado(a,campo(a,'cadastro',cod,'ha'))),
      item('Olivoturismo','Produtores de oliva','produtores',cadastro,'2022',linkCadastro,cod=>resultado(a,campo(a,'cadastro',cod,'prod'))),
      item('Olivoturismo','Área destinada à colheita de azeitona','ha',fontePAM,e?.ate,linkPAM,cod=>pam(cod,'azeitona','area')),
      item('Olivoturismo','Azeitonas colhidas','t',fontePAM,e?.ate,linkPAM,cod=>pam(cod,'azeitona','t')),
      item('Enoturismo','Área destinada à colheita de uva','ha',fontePAM,e?.ate,linkPAM,cod=>pam(cod,'uva','area')),
      item('Enoturismo','Uvas colhidas','t',fontePAM,e?.ate,linkPAM,cod=>pam(cod,'uva','t')),
      item('Enoturismo','Uvas processadas pelas vinícolas','kg',sis,u?.ano,linkSis,cod=>uva(cod,null)),
      item('Enoturismo','Uvas viníferas processadas','kg',sis,u?.ano,linkSis,cod=>uva(cod,1)),
      item('Gastronomia e serviços','Restaurantes, cafeterias e bares cadastrados','registros',fonteCad,m?.cadastur_rs,linkCad,cod=>cad(cod,'restaurantes')),
      item('Gastronomia e serviços','Meios de hospedagem cadastrados','registros',fonteCad,m?.cadastur_rs,linkCad,cod=>cad(cod,'hospedagem')),
      item('Gastronomia e serviços','Leitos informados','leitos',fonteCad,m?.cadastur_rs,linkCad,cod=>cad(cod,'leitos')),
      item('Gastronomia e serviços','Guias de turismo cadastrados','registros',fonteCad,m?.cadastur_rs,linkCad,cod=>cad(cod,'guias'))
    ];
    const ppm=d.egot_alimentos;
    if(ppm?.indicadores && Array.isArray(ppm.anos)){
      const ano=ppm.anos.includes(anoPpm)?anoPpm:ppm.ate, j=ppm.anos.indexOf(ano);
      for(const [k, info] of Object.entries(ppm.indicadores)){
        items.push(item('Produção alimentar (PPM)',info.nome,info.unidade,ppm.fonte.nome,ano,ppm.fonte.url,cod=>{
          const v=campo(ppm,'series',cod,k,j);
          const situacao=v==='X'?'Dado inibido pelo IBGE':v==='..'?'Não se aplica':v==='...'?'Dado não disponível':'Sem registro na base';
          return resultado(ppm,v,situacao);
        }));
      }
    }
    return items;
  }
  function exportar(municipios, codigos, items) {
    const linhas=[['codigo_ibge','municipio','grupo','indicador','unidade','valor','situacao','fonte','referencia','url_fonte']];
    for(const cod of codigos) for(const item of items) {
      const r=item.ler(cod);
      linhas.push([cod,municipios[cod],item.grupo,item.nome,item.unidade,r.valor,r.situacao,item.fonte,item.ref,item.url]);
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
    for(const [fid,iid] of [['ibge','egot'],['cadastur','cadastur'],['cadastur','leitos'],['sisdevin','vendas']]){
      const f=status.fontes.find(x=>x.id===fid),i=f?.indicadores?.find(x=>x.id===iid);
      if(!f||!i) continue;
      const li=node('li');li.append(node('strong',i.nome),node('span',f.nome+' · '+(i.referencia||'n/d')));
      const s=f.resultado_coleta==='success'?'Coleta executada':f.resultado_coleta==='failure'?'Falha na coleta; verificar último dado':'Coleta: '+(f.resultado_coleta||'n/d');
      li.append(node('span',s,'nota'));lista.append(li);
    }
    const nota=node('p','O Cadastro Olivícola 2022, o resumo municipal de uva processada e a nova série PPM experimental não são atualizados por este monitor: consulte as referências exibidas em cada indicador.','nota');
    box.replaceChildren(p,lista,nota);
  }
  async function iniciar() {
    const nomes=['rs_municipios','egot','azeite_setor','uva_municipio','rs_cadastur','meta','status_fontes','egot_alimentos'];
    const dados=Object.fromEntries(await Promise.all(nomes.map(async n=>[n,await carregar(n)])));
    statusFontes(dados.status_fontes);
    if(!dados.rs_municipios) {id('egot-comparacao-aviso').textContent='Não foi possível carregar os municípios. Tente atualizar a página.';return;}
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
    let items=indicadores(dados,anoPpm.value); const filtro=id('egot-grupo'), botao=id('egot-exportar');
    const grupos=[...new Set(items.map(x=>x.grupo))];
    grupos.forEach(g=>filtro.append(new Option(g,g)));
    filtro.disabled=false;
    const selecionados=()=>[...new Set(inputs.map(s=>s.value).filter(c=>municipios[c]))];
    const filtrados=()=>items.filter(x=>!filtro.value||x.grupo===filtro.value);
    function desenhar() {
      const cs=selecionados(), it=filtrados();
      const head=node('tr');head.append(node('th','Indicador / unidade'));cs.forEach(c=>head.append(node('th',municipios[c])));head.append(node('th','Fonte / referência'));
      id('egot-cab').replaceChildren(head);
      const rows=[];
      for(const x of it){
        const tr=node('tr');const th=node('th',x.nome+' ('+x.unidade+')');th.scope='row';tr.append(th);
        cs.forEach(c=>{const r=x.ler(c),td=node('td',r.valor===null?'—':formato.format(r.valor));if(r.valor===null)td.append(node('small',r.situacao,'egot-sem'));tr.append(td)});
        const src=node('td');if(x.url){const a=node('a',x.fonte);a.href=x.url;src.append(a)}else src.append(node('span',x.fonte));src.append(node('small',x.ref,'egot-sem'));tr.append(src);rows.push(tr);
      }
      id('egot-corpo').replaceChildren(...rows);
      const duplicou=inputs.filter(s=>s.value).length!==cs.length;
      id('egot-comparacao-aviso').textContent=cs.length+' município(s) selecionado(s) · '+it.length+' indicadores. '+(duplicou?'Seleções repetidas foram consolidadas. ':'')+'— indica ausência de valor disponível, não produção zero. Períodos e definições podem variar entre fontes.';
      botao.disabled=cs.length===0;
    }
    inputs.forEach(s=>s.addEventListener('change',desenhar));filtro.addEventListener('change',desenhar);anoPpm.addEventListener('change',()=>{items=indicadores(dados,anoPpm.value);desenhar()});
    botao.addEventListener('click',()=>{
      const b=new Blob([exportar(municipios,selecionados(),filtrados())],{type:'text/csv;charset=utf-8'});
      const url=URL.createObjectURL(b);const a=node('a');a.href=url;a.download='egot-comparacao-municipal.csv';doc.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);
    });
    desenhar();
  }
  iniciar().catch(()=>{id('egot-comparacao-aviso').textContent='Não foi possível montar a comparação. Atualize a página.'});
})(typeof window!=='undefined'?window:null);
