/* Situacao das fontes: le data/status_fontes.json, gravado a cada coleta. Sem o arquivo, o bloco nao aparece. */
(async()=>{
const alvo=document.getElementById('metodo'); if(!alvo) return;
const base=document.body.dataset.base||'';
const s=await fetch(base+'data/status_fontes.json',{cache:'no-cache'}).then(r=>r.ok?r.json():null).catch(()=>null);
if(!s||!Array.isArray(s.fontes)) return;
const M='jan fev mar abr mai jun jul ago set out nov dez'.split(' ');
const dia=t=>t?new Date(t).toLocaleDateString('pt-BR',{timeZone:'America/Sao_Paulo'}):'sem registro';
const per=r=>{r=String(r);let m;
  if(m=r.match(/^(20\d\d)-?(\d\d)$/)) return M[m[2]-1]+'/'+m[1];
  if(m=r.match(/^(20\d\d)-T([1-4])$/)) return m[2]+'º tri/'+m[1];
  return r};
const sit=(f,i)=>{
  if(i.alteracao==='arquivo_invalido_ou_ausente') return 'Dado indisponível';
  if(f.resultado_coleta!=='success') return 'Fonte sem resposta na última coleta; mantido o último dado';
  return {dentro_da_janela:'Dentro do prazo de revisão',revisar_defasagem:'Acima do prazo de revisão',revisar_referencia:'Data em revisão',referencia_nao_interpretada:'Data em revisão',sem_dados:'Dado indisponível',fonte_sem_data_de_referencia:'Fonte não informa a data do dado',sem_limite_definido:'Sem prazo de revisão'}[i.sinal_referencia]||'Em revisão'};
const el=(n,t,c)=>{const e=document.createElement(n);if(t!=null)e.textContent=t;if(c)e.className=c;return e};
const cx=el('div',null,'c');cx.id='fontes';
cx.append(el('h3','Situação das fontes'),el('p','Verificação de '+dia(s.verificado_em)+'. A data do dado é a do período a que ele se refere, não a da consulta. O prazo de revisão é um critério deste painel, não um calendário oficial dos órgãos.','sub'));
const r=el('div',null,'t'),t=Object.assign(el('table',null,'esq'),{style:'min-width:720px'}),h=el('thead'),hr=el('tr'),b=el('tbody');
['Indicador','Fonte','Data do dado','Última coleta com êxito','Situação'].forEach(x=>{const e=el('th',x);e.scope='col';hr.append(e)});
for(const f of s.fontes) for(const i of f.indicadores){const l=el('tr');
  [i.nome.replace(/ \(data d[ao] \w+\)$/,''),f.nome,i.referencia?per(i.referencia):'não informada',dia(f.ultima_execucao_ok),sit(f,i)].forEach(x=>l.append(el('td',x)));b.append(l)}
h.append(hr);t.append(h,b);r.append(t);cx.append(r);(alvo.querySelector('.w')||alvo).append(cx);
})();
