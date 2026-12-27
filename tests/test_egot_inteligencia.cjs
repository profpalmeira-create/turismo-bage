const test=require('node:test');
const assert=require('node:assert/strict');
const path=require('node:path');
const fs=require('node:fs');
const egot=require('../site/enogastroolivoturismo/inteligencia.js');
const ler=n=>JSON.parse(fs.readFileSync(path.join(__dirname,'../site/data',n+'.json'),'utf8'));
const dados=Object.fromEntries(['rs_municipios','egot','azeite_setor','uva_municipio','rs_cadastur','meta'].map(n=>[n,ler(n)]));
test('zero observado, ausência e falha são estados diferentes',()=>{
 assert.deepEqual(egot.resultado({},0),{valor:0,situacao:'Disponível'});
 assert.deepEqual(egot.resultado({},null),{valor:null,situacao:'Sem registro na base'});
 assert.deepEqual(egot.resultado(null,0),{valor:null,situacao:'Fonte indisponível'});
});
test('12 indicadores têm unidade, fonte e período',()=>{
 const items=egot.indicadores(dados);
 assert.equal(items.length,12);
 for(const x of items) {assert.ok(x.unidade&&x.fonte&&x.ref&&x.url);assert.equal(typeof x.ler,'function')}
});
test('compara todos os municípios sem lançar exceções',()=>{
 const municipios=Object.keys(dados.rs_municipios);
 assert.equal(municipios.length,497);
 for(const cod of municipios) for(const x of egot.indicadores(dados)){
  const r=x.ler(cod); assert.ok(r.valor===null || Number.isFinite(r.valor));assert.ok(r.situacao);
 }
});
test('comparação usa valores originais e mantém ausências',()=>{
 const items=egot.indicadores(dados);
 const b='4301602'; const i=dados.egot.anos.length-1;
 assert.equal(items[4].ler(b).valor,dados.egot.series[b].uva.area[i]);
 assert.equal(items[8].ler(b).valor,dados.rs_cadastur[b].restaurantes);
 assert.equal(items[8].ler('9999999').valor,null);
 assert.equal(egot.indicadores({...dados,egot:null})[4].ler(b).situacao,'Fonte indisponível');
});
test('exportação CSV contém fonte, referência, unidade e estado da ausência',()=>{
 const items=egot.indicadores(dados);
 const out=egot.exportar(dados.rs_municipios,['4301602','4304358'],items);
 assert.equal(out.split('\r\n').length,25);
 assert.ok(out.startsWith('\uFEFF"codigo_ibge"'));
 assert.ok(out.includes('"referencia"'));assert.ok(out.includes('"situacao"'));
 assert.ok(out.includes('Bagé'));assert.ok(out.includes('Candiota'));
});
test('PPM acrescenta seis indicadores, seleção anual e fonte',()=>{
 const ppm=ler('egot_alimentos');
 const items=egot.indicadores({...dados,egot_alimentos:ppm},'2021');
 assert.equal(items.length,18);
 const q=items.find(x=>x.nome==='Mel de abelha — quantidade produzida');
 assert.equal(q.ref,'2021');assert.equal(q.unidade,'Quilogramas');
 assert.equal(q.ler('4301602').valor,ppm.series['4301602'].melq[0]);
 assert.equal(q.ler('9999999').valor,null);
 const out=egot.exportar(dados.rs_municipios,['4301602'],items);
 assert.equal(out.split('\r\n').length,19);
 assert.ok(out.includes('Pesquisa da Pecuária Municipal (PPM)'));
});
test('PPM mantém estados de ausência sem produzir zeros falsos',()=>{
 const p=ler('egot_alimentos');
 p.series['4301602'].melq[0]='X';
 let q=egot.indicadores({...dados,egot_alimentos:p},p.anos[0]).find(x=>x.nome==='Mel de abelha — quantidade produzida');
 assert.deepEqual(q.ler('4301602'),{valor:null,situacao:'Dado inibido pelo IBGE'});
 p.series['4301602'].melq[0]='..';assert.equal(q.ler('4301602').situacao,'Não se aplica');
 p.series['4301602'].melq[0]='...';assert.equal(q.ler('4301602').situacao,'Dado não disponível');
 p.series['4301602'].melq[0]=0;assert.deepEqual(q.ler('4301602'),{valor:0,situacao:'Disponível'});
});
test('ampliação cobre 38 indicadores, frequência e referência explícitas',()=>{
 const full={...dados,egot_alimentos:ler('egot_alimentos'),egot_pam:ler('egot_pam'),egot_perfil:ler('egot_perfil'),regiao_empresas:ler('regiao_empresas'),regiao_emprego:ler('regiao_emprego'),status_fontes:ler('status_fontes')};
 const items=egot.indicadores(full,'2021','2022');
 assert.equal(items.length,38);
 assert.ok(items.every(i=>i.url&&i.periodicidade&&i.ref));
 const pam=items.find(i=>i.nome==='Cebola — quantidade produzida');
 assert.equal(pam.ref,'2022'); assert.equal(pam.ler('4301602').valor,full.egot_pam.series['4301602']['2697q'][1]);
 const emp=items.find(i=>i.nome==='Estabelecimentos ativos em ACTs');assert.equal(emp.ler('4301602').valor,full.regiao_empresas.find(r=>r.municipio==='Bagé').ativas);assert.equal(emp.ler('4300109').valor,null);assert.equal(emp.periodicidade,'Mensal');
 const pop=items.find(i=>i.nome==='População residente estimada');assert.equal(pop.ref,full.egot_perfil.indicadores.pop.referencia);
 const out=egot.exportar(full.rs_municipios,['4301602'],items);assert.ok(out.includes('periodicidade_divulgacao'));assert.ok(out.includes('ultima_publicacao_na_origem'));assert.ok(out.includes('ultima_coleta_ou_consulta'));
});
test('metadados não inventam publicação de origem',()=>{
 const p=require('../site/enogastroolivoturismo/proveniencia.js');
 const c=p.catalogo({...dados,status_fontes:ler('status_fontes'),egot_alimentos:ler('egot_alimentos')});
 assert.equal(c.ppm.periodicidade,'Anual');assert.ok(c.ppm.coletado_em);assert.equal(c.ppm.publicado_em,null);
 assert.ok(p.detalhes(c.ppm).includes('Última publicação na origem: Não informada'));
 assert.equal(c.cad.periodicidade,'Trimestral (arquivos utilizados)');
});
const catalogo=require('../site/enogastroolivoturismo/catalogo.js');
const completo=()=>({...dados,egot_alimentos:ler('egot_alimentos'),egot_pam:ler('egot_pam'),egot_perfil:ler('egot_perfil'),regiao_empresas:ler('regiao_empresas'),regiao_emprego:ler('regiao_emprego'),status_fontes:ler('status_fontes')});
test('catálogo auditável: 38 identificadores únicos e recortes corretos',()=>{
 const d=completo(),c=catalogo.construir(d,egot.indicadores(d));
 assert.equal(c.indicadores.length,38);assert.equal(new Set(c.indicadores.map(i=>i.id)).size,38);
 assert.equal(c.municipios_rs,497);assert.equal(c.recorte_regional_codigos_ibge.length,22);
 for(const x of c.indicadores){
   assert.equal(x.municipios_esperados,x.escopo.startsWith('Regional')?22:497);
   if(x.modo_disponibilidade==='registros_sem_cobertura'){assert.equal(x.cobertura_percentual,null);assert.equal(x.municipios_sem_valor,null);}else assert.equal(x.municipios_disponiveis+x.municipios_sem_valor,x.municipios_esperados);
   assert.ok(x.zeros_observados<=x.municipios_disponiveis);assert.ok(x.url&&x.ref&&x.periodicidade&&x.nota_metodologica);
   assert.equal(Object.values(x.situacoes).reduce((a,b)=>a+b,0),x.municipios_esperados);
 }
 assert.equal(c.indicadores.filter(x=>x.escopo.startsWith('Regional')).length,6);
 assert.equal(c.indicadores.find(x=>x.id==='perfil_pop').municipios_disponiveis,497);
});
test('cobertura distingue ausência de zero e não inventa data',()=>{
 const d=completo(); const p=d.egot_alimentos;
 p.series['4301602'].melq[4]=0;p.series['4304358'].melq[4]='X';p.series['4317103'].melq[4]=null;
 const c=catalogo.construir(d,egot.indicadores(d));const m=c.indicadores.find(i=>i.id==='ppm_melq');
 assert.ok(m.zeros_observados>=1);assert.ok(m.situacoes['Dado inibido pelo IBGE']>=1);assert.ok(m.municipios_sem_valor>=2);
 assert.equal(m.publicado_em,null);assert.equal(m.coletado_em,p.coletado_em);
 assert.equal(catalogo.filtrar(c.indicadores,'mel','','').length,2);
 assert.ok(catalogo.filtrar(c.indicadores,'','','publicacao').includes(m));
});
test('falha de fonte rastreável sem apagar valores preservados',()=>{
 const d=completo();const f=d.status_fontes.fontes.find(x=>x.id==='cnpj');f.resultado_coleta='failure';
 const c=catalogo.construir(d,egot.indicadores(d));const r=catalogo.filtrar(c.indicadores,'','','falha');
 assert.equal(r.length,2);assert.ok(r.every(x=>x.municipios_disponiveis===22));
});
test('datas civis não retrocedem por fuso horário',()=>{
 const p=require('../site/enogastroolivoturismo/proveniencia.js');
 assert.equal(p.data('2026-12-27'),'27/12/2026');assert.equal(p.data('25/12/2026'),'25/12/2026');assert.equal(p.data(null),'Não informada');
});
test('B1: 12 bases esparsas não geram falsa cobertura nem zero inventado',()=>{
 const d=completo(),items=egot.indicadores(d),c=catalogo.construir(d,items);
 const sparse=c.indicadores.filter(i=>i.modo_disponibilidade==='registros_sem_cobertura');
 assert.equal(sparse.length,12);
 for(const r of sparse){assert.equal(r.cobertura_percentual,null);assert.equal(r.municipios_sem_valor,null);}
 const x=items.find(i=>i.id==='pam_azeitona_area');
 const cod=Object.keys(d.rs_municipios).find(c=>!(c in d.egot.series));
 assert.equal(x.ler(cod).valor,null);assert.match(x.ler(cod).situacao,/base não distingue/);
 assert.equal(catalogo.filtrar(c.indicadores,'uva processada','','').length>=1,true);
});
test('B2: execução bem-sucedida não vira data de coleta',()=>{
 const d=completo();const c=catalogo.construir(d,egot.indicadores(d));
 assert.equal(c.indicadores.filter(i=>!i.coletado_em).length,18);
 const x=c.indicadores.find(i=>i.id==='cnpj_ativas');assert.equal(x.coletado_em,null);assert.ok(x.ultima_execucao_ok);
 const p=require('../site/enogastroolivoturismo/proveniencia.js');assert.match(p.detalhes(x),/Última execução bem-sucedida da rotina/);
 const noDate=completo();delete noDate.egot_alimentos.coletado_em;
 const y=catalogo.construir(noDate,egot.indicadores(noDate)).indicadores.find(i=>i.id==='ppm_melq');assert.equal(y.coletado_em,null);
});
test('B3: base e monitor indisponíveis não são cobertura zero',()=>{
 const d=completo();d.rs_cadastur=null;d.status_fontes=null;
 const c=catalogo.construir(d,egot.indicadores(d));assert.deepEqual(c.bases_indisponiveis,['rs_cadastur','status_fontes']);
 assert.equal(c.monitor_disponivel,false);
 const missing=catalogo.filtrar(c.indicadores,'','','indisponivel');assert.equal(missing.length,4);
 for(const i of missing){assert.equal(i.cobertura_percentual,null);assert.equal(i.municipios_disponiveis,null);assert.equal(i.municipios_sem_valor,null);assert.equal(i.zeros_observados,null);assert.equal(i.resultado_coleta,null);assert.equal(i.situacoes['Fonte indisponível'],497);}
 assert.equal(catalogo.filtrar(c.indicadores,'','','cobertura').some(i=>i.base_indisponivel),false);
});
test('identificadores explícitos não dependem do título e recorte concorda com coletor',()=>{
 const d=completo(),items=egot.indicadores(d);items[0].nome='Título revisado';
 assert.equal(catalogo.construir(d,items).indicadores[0].id,'oliva_area_plantada');
 const {execFileSync}=require('node:child_process');const expected=JSON.parse(execFileSync('python3',['-c','import json,sys;sys.path.insert(0,"coleta");import regiao;print(json.dumps([x[0] for x in regiao.M]))'],{cwd:path.join(__dirname,'..'),encoding:'utf8'}));assert.deepEqual(catalogo.REGIAO,expected);
});
test('R1: falha de qualquer base opcional preserva os 38 IDs e anula métricas',()=>{
 const d=completo(), ids=egot.indicadores(d).map(x=>x.id);
 for(const [base,quantidade] of [['egot_alimentos',6],['egot_pam',12],['egot_perfil',2],['regiao_empresas',2],['regiao_emprego',4]]){
  const falha={...d,[base]:null},items=egot.indicadores(falha);
  assert.deepEqual(items.map(x=>x.id),ids);
  const c=catalogo.construir(falha,items);
  assert.ok(c.bases_indisponiveis.includes(base));
  const ausentes=catalogo.filtrar(c.indicadores,'','','indisponivel');
  assert.equal(ausentes.length,quantidade);
  for(const x of ausentes){
   assert.equal(x.cobertura_percentual,null);
   assert.equal(x.municipios_disponiveis,null);
   assert.equal(x.municipios_sem_valor,null);
   assert.equal(x.zeros_observados,null);
   assert.equal(x.coletado_em,null);
   assert.equal(x.situacoes['Fonte indisponível'],x.municipios_esperados);
   assert.equal(items.find(i=>i.id===x.id).ler('4301602').situacao,'Fonte indisponível');
  }
 }
 const bases=['egot_alimentos','egot_pam','egot_perfil','regiao_empresas','regiao_emprego'];
 const todas={...d,...Object.fromEntries(bases.map(k=>[k,null]))};
 const c=catalogo.construir(todas,egot.indicadores(todas));
 assert.equal(c.indicadores.length,38);
 assert.equal(catalogo.filtrar(c.indicadores,'','','indisponivel').length,26);
});
test('R1: esquema fixo preserva indicador mesmo se metadado individual desaparecer',()=>{
 const d=completo();delete d.egot_alimentos.indicadores.melq;
 const c=catalogo.construir(d,egot.indicadores(d));
 assert.equal(c.indicadores.length,38);
 assert.equal(c.indicadores.find(x=>x.id==='ppm_melq').base_indisponivel,true);
 assert.ok(c.bases_indisponiveis.includes('egot_alimentos'));
});
test('R2: zero explícito de base esparsa é contado sem calcular cobertura',()=>{
 const d=completo();d.rs_cadastur['4301602'].restaurantes=0;
 const r=catalogo.construir(d,egot.indicadores(d)).indicadores.find(x=>x.id==='cad_restaurantes');
 assert.ok(r.zeros_observados>=1);
 assert.equal(r.cobertura_percentual,null);
});
test('O1: nomes, unidades e IDs fixos concordam com os metadados das bases PPM, PAM e perfil',()=>{
 const d=completo(),items=egot.indicadores(d);
 for(const [base,prefixo,quantidade] of [['egot_alimentos','ppm_',6],['egot_pam','pam_',12],['egot_perfil','perfil_',2]]){
  const esperado=Object.entries(d[base].indicadores).map(([k,x])=>[prefixo+k,x.nome,x.unidade]);
  assert.equal(esperado.length,quantidade,base);
  const grupo=base==='egot_alimentos'?'Produção alimentar (PPM)':base==='egot_pam'?'Culturas agrícolas (PAM)':'Perfil econômico e demográfico';
  const atual=items.filter(x=>x.grupo===grupo).map(x=>[x.id,x.nome,x.unidade]);
  assert.deepEqual(atual.sort((a,b)=>a[0].localeCompare(b[0])),esperado.sort((a,b)=>a[0].localeCompare(b[0])),base);
 }
});
test('O2: listas regionais vazias preservam IDs, mas são bases indisponíveis, não cobertura zero',()=>{
 const d=completo(),ids=egot.indicadores(d).map(x=>x.id);
 for(const [bases,total] of [[['regiao_empresas'],2],[['regiao_emprego'],4],[['regiao_empresas','regiao_emprego'],6]]){
  const falha={...d,...Object.fromEntries(bases.map(k=>[k,[]]))};
  const items=egot.indicadores(falha), c=catalogo.construir(falha,items);
  assert.deepEqual(items.map(x=>x.id),ids);
  assert.deepEqual(c.bases_indisponiveis,bases);
  const ausentes=catalogo.filtrar(c.indicadores,'','','indisponivel');
  assert.equal(ausentes.length,total);
  for(const x of ausentes){
   assert.equal(x.modo_disponibilidade,'indisponivel');
   assert.equal(x.municipios_esperados,22);
   for(const campo of ['cobertura_percentual','municipios_disponiveis','municipios_sem_valor','zeros_observados'])assert.equal(x[campo],null,campo);
   assert.equal(x.situacoes['Fonte indisponível'],22);
   assert.deepEqual(items.find(i=>i.id===x.id).ler('4301602'),{valor:null,situacao:'Fonte indisponível'});
  }
 }
});
test('R5: 38 indicadores têm definições específicas e independentes do título',()=>{
 const d=completo(),items=egot.indicadores(d),cat=catalogo.construir(d,items);
 assert.equal(cat.indicadores.length,38);
 const defs=cat.indicadores.map(x=>x.definicao);
 assert.equal(new Set(defs).size,38);
 for(const x of cat.indicadores){
  assert.ok(x.definicao.length>20,x.id);
  assert.notEqual(x.definicao,'Definição ainda não documentada.',x.id);
  assert.notEqual(x.definicao,x.nome+' ('+x.unidade+').',x.id);
 }
 const porId=id=>cat.indicadores.find(x=>x.id===id).definicao;
 assert.match(porId('ppm_leiteq'),/1\.000 litros/);
 assert.match(porId('ppm_ovosq'),/12\.000 ovos/);
 assert.match(porId('perfil_pop'),/residentes/);
 assert.match(porId('perfil_pib'),/não somente o turismo/);
 for(const x of cat.indicadores.filter(x=>/^ppm_.*v$|^pam_\d+v$/.test(x.id))){
  assert.match(x.definicao,/nominal/);
  assert.match(x.definicao,/milhares de reais/);
 }
 const renomeado={...items.find(x=>x.id==='ppm_leiteq'),nome:'Título experimental'};
 assert.equal(catalogo.construir(d,[renomeado]).indicadores[0].definicao,porId('ppm_leiteq'));
 const novo={...renomeado,id:'indicador_inexistente'};
 assert.equal(catalogo.construir(d,[novo]).indicadores[0].definicao,'Definição ainda não documentada.');
});
