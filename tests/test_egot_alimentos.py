import json
import pathlib
import sys
import unittest

ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"coleta"))
from egot_alimentos import montar, numero, PROD, VAR

def fixture():
    municipios={"4300001":"A","4300002":"B"}
    linhas=[]
    for p,(_,nome,un) in PROD.items():
        for v,(_,variavel) in VAR.items():
            for c,n in [("4300001","10"),("4300002","-"),("43","10")]:
                linhas.append({"D1C":c,"D2N":"2025","D3C":v,"D3N":variavel,"D4C":p,"D4N":nome,"MN":un if v=="106" else "Mil Reais","V":n})
    return linhas,municipios

class TestAlimentos(unittest.TestCase):
    def test_sinais_sidra(self):
        self.assertEqual(numero("-"),0)
        for sinal in ["...","..","X"]: self.assertEqual(numero(sinal),sinal)
        with self.assertRaises(ValueError): numero("erro")
    def test_monta(self):
        linhas,mun=fixture()
        d=montar(linhas,mun,1)
        self.assertEqual(d["series"]["4300002"]["leiteq"],[0])
        self.assertEqual(d["series"]["43"]["melv"],[10])
        self.assertEqual(len(d["indicadores"]),6)
    def test_rejeita_cobertura_incompleta(self):
        linhas,mun=fixture()
        with self.assertRaisesRegex(ValueError,"Cobertura incompleta"): montar(linhas[1:],mun,1)
    def test_rejeita_duplicidade(self):
        linhas,mun=fixture()
        with self.assertRaisesRegex(ValueError,"duplicado"): montar(linhas+[linhas[0]],mun,1)
    def test_rejeita_unidade(self):
        linhas,mun=fixture()
        linhas[0]["MN"]="Quilogramas"
        with self.assertRaisesRegex(ValueError,"Metadados"): montar(linhas,mun,1)
    def test_rejeita_total_inconsistente(self):
        linhas,mun=fixture()
        linhas[2]["V"]="999"
        with self.assertRaisesRegex(ValueError,"Total estadual"): montar(linhas,mun,1)
    def test_snapshot_publico(self):
        d=json.loads((ROOT/"site/data/egot_alimentos.json").read_text())
        m=json.loads((ROOT/"site/data/rs_municipios.json").read_text())
        self.assertEqual(set(d["series"]),set(m)|{"43"})
        self.assertEqual(len(d["anos"]),5)
        for c,series in d["series"].items():
            self.assertEqual(set(series),set(d["indicadores"]))
            for v in series.values():
                self.assertEqual(len(v),5)
                self.assertTrue(all(isinstance(n,int) or n in ("X","..","...") for n in v))
        for k in d["indicadores"]:
            for i in range(len(d["anos"])):
                vals=[d["series"][c][k][i] for c in m]
                total=d["series"]["43"][k][i]
                if isinstance(total,int) and all(isinstance(v,int) for v in vals):
                    self.assertLessEqual(abs(sum(vals)-total),(len(vals)+1)/2)
if __name__=="__main__": unittest.main()
