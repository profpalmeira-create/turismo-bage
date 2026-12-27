import json,pathlib,unittest,sys,datetime
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"coleta"))
from monitor_fontes import relatorio
def ler(n): return json.loads((ROOT/"site/data"/n).read_text())
class TestExpansao(unittest.TestCase):
    def test_pam(self):
        d=ler("egot_pam.json");m=ler("rs_municipios.json")
        self.assertEqual(len(d["indicadores"]),12);self.assertEqual(len(d["anos"]),5)
        self.assertEqual(set(d["series"]),set(m)|{"43"})
        for k in d["indicadores"]:
            for i,a in enumerate(d["anos"]):
                v=[d["series"][c][k][i] for c in m]
                self.assertEqual(sum(x is not None for x in v),d["cobertura"][k][a])
                self.assertGreaterEqual(d["cobertura"][k][a],0.97*len(m))
                self.assertTrue(all(x is None or isinstance(x,int) or x in ("X","..","...") for x in v))
    def test_perfil(self):
        d=ler("egot_perfil.json");m=ler("rs_municipios.json")
        self.assertEqual(set(d["series"]),set(m)|{"43"})
        for c,v in d["series"].items():self.assertTrue(v["pop"]>0 and v["pib"]>0)
        self.assertTrue(d["indicadores"]["pop"]["referencia"]);self.assertTrue(d["indicadores"]["pib"]["referencia"])
    def test_monitor_e_workflow(self):
        d=json.loads((ROOT/"coleta/monitor_fontes.json").read_text());s=(ROOT/".github/workflows/atualiza.yml").read_text()
        for k in ("egot_ppm","egot_pam","egot_perfil"):
            self.assertEqual(sum(f["id"]==k for f in d),1)
            self.assertIn("id: "+k,s);self.assertIn('"'+k+'":',s)
    def test_monitor_fontes_novas(self):
        cfg=[f for f in json.loads((ROOT/"coleta/monitor_fontes.json").read_text()) if f["id"].startswith("egot_")]
        r=relatorio(cfg,{f["id"]:"success" for f in cfg},ROOT/"site/data",{},datetime.datetime.now(datetime.timezone.utc),"teste")
        self.assertEqual(sum(len(f["indicadores"]) for f in r["fontes"]),4)
        for f in r["fontes"]:
            for i in f["indicadores"]:
                self.assertIsNotNone(i["referencia"]);self.assertIsNotNone(i["hash"])
        r2=relatorio(cfg,{f["id"]:"failure" for f in cfg},ROOT/"site/data",r,datetime.datetime.now(datetime.timezone.utc),"teste-2")
        self.assertEqual(r["fontes"][0]["ultima_execucao_ok"],r2["fontes"][0]["ultima_execucao_ok"])
if __name__=="__main__":unittest.main()
