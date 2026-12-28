import collections,copy,datetime,json,pathlib,sys,unittest
R=pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0,str(R/"coleta"))
import valida_dados as v
IND=collections.defaultdict(list)
for f in json.loads((R/"coleta/monitor_fontes.json").read_text(encoding="utf-8")):
    for i in f["indicadores"]: IND[i["arquivo"]].append(i)
J=lambda n:json.loads((R/"site/data"/(n+".json")).read_text(encoding="utf-8"))
NOMES=sorted(p.stem for p in (R/"site/data").glob("*.json") if p.stem not in v.FORA); META=J("meta")
class Trava(unittest.TestCase):
    def ok(self,n,novo,meta=None): v.confere(n,novo,J(n),IND[n],datetime.date.today(),meta or META,META)
    def recusa(self,n,muda,trecho,meta=None):
        o=J(n); o=muda(o) or o
        with self.assertRaises(v.Recusado) as e: self.ok(n,o,meta)
        self.assertIn(trecho,str(e.exception))
    def test_dado_atual_passa(self):
        for n in NOMES:
            with self.subTest(n): self.ok(n,J(n))
    def test_truncado_nan_ou_vazio(self):
        for t in('{"a":[1','','{"a":NaN}','[Infinity]'):
            with self.assertRaises(v.Recusado): v.carrega(t)
        for n in NOMES:
            with self.subTest(n),self.assertRaises(v.Recusado): v.confere(n,type(J(n))(),J(n))
    def test_metade_dos_municipios(self):
        for n in("regiao_empresas","regiao_cadastur","regiao_emprego"): self.recusa(n,lambda o:o[:11],"numeros")
        self.recusa("rs_cadastur",lambda o:dict(list(o.items())[:200]),"sumiram")
    def test_unidade_trocada(self):
        def mil(k):
            def f(o):
                for x in o: x[k]=x[k]*1000
            return f
        self.recusa("regiao_empresas",mil("ativas"),"o total passou"); self.recusa("chegadas",mil("argentina"),"passou de"); self.recusa("municipio",mil("populacao"),"o total passou")
    def test_zerado(self): self.recusa("regiao_cadastur",lambda o:[{**x,"leitos":0} for x in o],"leitos")
    def test_periodo_que_some_ou_volta(self):
        self.recusa("chegadas",lambda o:o[:5]+o[6:],"periodos que sumiram"); self.recusa("chegadas",lambda o:o[:-1],"voltou no tempo")
        self.recusa("empresas_resumo",lambda o:o,"voltou no tempo",{**META,"cnpj_base":"2026-05"})
    def test_negativo(self): self.recusa("regiao_cadastur",lambda o:[{**o[0],"guias":-3},*o[1:]],"negativo")
    def test_mes_novo_e_virada_de_ano_passam(self):
        o=J("chegadas"); a,m=map(int,o[-1]["mes"].split("-")); o.append({**o[-1],"mes":f"{a+(m==12)}-{m%12+1:02d}"}); self.ok("chegadas",o)
        o=J("regiao_empresas")                                # em janeiro, o acumulado do ano recomeca
        for x in o:
            for k in("ab","bx","ab_ant","bx_ant"): x[k]=x[k]//11
        self.ok("regiao_empresas",o)
    def test_revisao_pequena_passa(self): self.ok("chegadas",[{**x,"argentina":round(x["argentina"]*1.03)} for x in J("chegadas")])
if __name__=="__main__": unittest.main()
