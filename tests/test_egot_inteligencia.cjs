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
 const emp=items.find(i=>i.nome==='Estabelecimentos ativos em ACTs');assert.equal(emp.ler('4301602').valor,1290);assert.equal(emp.ler('4300109').valor,null);assert.equal(emp.periodicidade,'Mensal');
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
