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
