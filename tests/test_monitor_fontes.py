import datetime as dt
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"coleta"))
import monitor_fontes as m

class MonitorTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.p=Path(self.tmp.name)
        self.cfg=[{"id":"a","nome":"Fonte A","indicadores":[{"id":"x","nome":"Indicador X","arquivo":"a","campo":"ate","tipo":"value","limite_meses":4}]}]
        self.data=dt.datetime(2026,12,25,tzinfo=dt.timezone.utc)
        self.write({"ate":"nov/2026","valor":1})
    def write(self,obj):
        (self.p/"a.json").write_text(json.dumps(obj),encoding="utf-8")
    def rel(self,outcome,anterior=None):
        return m.relatorio(self.cfg,{"a":outcome},self.p,anterior or {},self.data,"123")
    def test_inicial(self):
        r=self.rel("success")
        i=r["fontes"][0]["indicadores"][0]
        self.assertEqual(i["alteracao"],"primeira_verificacao")
        self.assertEqual(i["referencia"],"nov/2026")
        self.assertEqual(i["sinal_referencia"],"dentro_da_janela")
    def test_sem_alteracao(self):
        r=self.rel("success")
        self.assertEqual(self.rel("success",r)["fontes"][0]["indicadores"][0]["alteracao"],"sem_alteracao")
    def test_falha_parcial(self):
        r=self.rel("success")
        self.write({"ate":"nov/2026","valor":2})
        f=self.rel("failure",r)["fontes"][0]
        self.assertEqual(f["resultado_coleta"],"failure")
        self.assertEqual(f["indicadores"][0]["alteracao"],"alterado")
        self.assertEqual(f["ultima_execucao_ok"],r["fontes"][0]["ultima_execucao_ok"])
    def test_arquivo_invalido(self):
        (self.p/"a.json").write_text("erro")
        i=self.rel("failure")["fontes"][0]["indicadores"][0]
        self.assertEqual(i["sinal_referencia"],"sem_dados")
    def test_janelas(self):
        self.assertEqual(m.sinal("jun/2026",4,self.data.date()),"revisar_defasagem")
        self.assertEqual(m.sinal("2022",None,self.data.date()),"sem_limite_definido")
        self.assertEqual(m.sinal("2027-01",4,self.data.date()),"revisar_referencia")
        self.assertEqual(m.sinal("impossível",4,self.data.date()),"referencia_nao_interpretada")
    def test_trimestre_e_metadado_separado(self):
        (self.p/"meta.json").write_text(json.dumps({"periodo":"3º tri/2026"}))
        cfg=self.cfg[0]["indicadores"][0]
        cfg.update(campo="periodo",referencia_arquivo="meta")
        i=self.rel("success")["fontes"][0]["indicadores"][0]
        self.assertEqual(i["referencia"],"3º tri/2026")
        self.assertEqual(m.fim_periodo("2026-T3"),dt.date(2026,9,30))
        self.assertEqual(m.fim_periodo("3º tri/2026"),dt.date(2026,9,30))
    def test_consulta_nao_vira_referencia(self):
        self.cfg[0]["indicadores"][0]["data_de_consulta"]=True
        self.write({"ate":"25/12/2026"})
        i=self.rel("success")["fontes"][0]["indicadores"][0]
        self.assertIsNone(i["referencia"])
        self.assertEqual(i["consultado_em"],"25/12/2026")
        self.assertEqual(i["sinal_referencia"],"fonte_sem_data_de_referencia")
    def test_arquivo_compartilhado(self):
        base=dict(self.cfg[0]["indicadores"][0],campo="ano_x")
        self.cfg[0]["indicadores"]=[dict(base,campos_comparados=["x","ano_x"]),
                                    dict(base,id="y",campo="ano_y",campos_comparados=["y","ano_y"])]
        self.write({"x":1,"ano_x":"2026","y":1,"ano_y":"2023"})
        r=self.rel("success")
        self.write({"x":2,"ano_x":"2026","y":1,"ano_y":"2023"})
        x,y=self.rel("success",r)["fontes"][0]["indicadores"]
        self.assertEqual((x["alteracao"],y["alteracao"]),("alterado","sem_alteracao"))
    def test_mudanca_de_criterio_nao_e_alteracao(self):
        r=self.rel("success")
        self.cfg[0]["indicadores"][0]["campos_comparados"]=["ate"]
        self.assertEqual(self.rel("success",r)["fontes"][0]["indicadores"][0]["alteracao"],"primeira_verificacao")
    def test_configuracao_real(self):
        cfg=json.loads((Path(m.__file__).parent/"monitor_fontes.json").read_text(encoding="utf-8"))
        ind={i["id"]:i for f in cfg for i in f["indicadores"]}
        self.assertTrue(ind["mapatur"]["data_de_consulta"])
        self.assertEqual(m.sinal("06/03/2026",ind["fungetur"]["limite_meses"],self.data.date()),"revisar_defasagem")
    def test_resultado_incompleto(self):
        with self.assertRaises(ValueError):
            m.relatorio(self.cfg,{},self.p,{},self.data,"123")
    def test_ref_ausente(self):
        self.write({"valor":1})
        i=self.rel("success")["fontes"][0]["indicadores"][0]
        self.assertEqual(i["sinal_referencia"],"referencia_nao_interpretada")
        self.assertIsNotNone(i["hash"])

if __name__=="__main__":
    unittest.main()
