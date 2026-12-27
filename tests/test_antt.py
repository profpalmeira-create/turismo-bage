"""Testes offline do catalogo ANTT; nao baixam nem publicam dados."""
import datetime
import json
import pathlib
import subprocess
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"coleta"))
import antt

RECURSOS=[{"name":"Licencas - Nov2026","url":"https://dados.antt.gov.br/teste.csv","last_modified":"2026-12-01"}]

def resposta(payload):
    return subprocess.CompletedProcess(["curl"],0,json.dumps(payload).encode(),b"")

class CatalogoANTT(unittest.TestCase):
    @patch("antt.time.sleep")
    @patch("antt.subprocess.run")
    def test_sucesso(self,run,sleep):
        run.return_value=resposta({"success":True,"result":{"resources":RECURSOS}})
        self.assertEqual(antt.lista_recursos(),RECURSOS)
        self.assertIn("--fail",run.call_args.args[0])
        sleep.assert_not_called()

    @patch("antt.time.sleep")
    @patch("antt.subprocess.run")
    def test_recupera_erro_http_e_json(self,run,sleep):
        run.side_effect=[subprocess.CalledProcessError(22,["curl"]),
                         subprocess.CompletedProcess(["curl"],0,b"<html>",b""),
                         resposta({"success":True,"result":{"resources":RECURSOS}})]
        self.assertEqual(antt.lista_recursos(),RECURSOS)
        self.assertEqual(run.call_count,3)
        self.assertEqual([c.args[0] for c in sleep.call_args_list],[5,10])

    @patch("antt.time.sleep")
    @patch("antt.subprocess.run")
    def test_catalogo_invalido_nao_grava(self,run,sleep):
        run.side_effect=[resposta({"success":False,"result":{"resources":RECURSOS}}),
                         resposta({"success":True,"result":{"resources":[]}}),
                         resposta({"success":True,"result":{"resources":[{"url":"x.json"}]}}),
                         resposta({"success":True,"result":{"resources":[{"url":None}]}})]
        with patch("antt.grava") as grava, patch("antt.meta") as meta, patch("sys.argv",["antt.py"]):
            with self.assertRaises(SystemExit):
                antt.main()
            grava.assert_not_called()
            meta.assert_not_called()
        self.assertEqual(run.call_count,4)
        self.assertEqual([c.args[0] for c in sleep.call_args_list],[5,10,20])

    @patch("antt.time.sleep")
    @patch("antt.subprocess.run")
    def test_conexao_recusada_informa_causa(self,run,sleep):
        run.side_effect=subprocess.CalledProcessError(7,["curl"],stderr=b"curl: (7) Failed to connect")
        with patch("builtins.print") as p, self.assertRaises(SystemExit):
            antt.lista_recursos()
        aviso=[c.args[0] for c in p.call_args_list if c.args[0].startswith("::warning")]
        self.assertEqual(len(aviso),1); self.assertIn("curl: (7) Failed to connect",aviso[0])

    def test_situacao(self):
        with patch("antt.le",return_value={"meses":{"2026-11":{}}}):
            self.assertIn("nenhum mes fechado em falta",antt.situacao(datetime.date(2026,12,27)))
            self.assertIn("falta 2026-12",antt.situacao(datetime.date(2027,1,5)))
        with patch("antt.le",return_value=None):
            self.assertIn("nenhum)",antt.situacao(datetime.date(2027,1,5)))

if __name__=="__main__":
    unittest.main()
