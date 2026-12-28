import os,sys,unittest
sys.path.insert(0,os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"coleta"))
import cadastur_serie as c
CAB=["CNPJ","UF","Município","Tipo de Hospedagem","Unidade Habitacionais","Leitos","UHs Acessíveis","Leitos Acessíveis"]
def reg(n,sha,tipos=None,marca="x|2026-12-03T10:00"):
    d=dict(marca=marca,sha=sha,n=n)
    if tipos is not None: d.update(c.resume(tipos))
    return d
class Leitura(unittest.TestCase):
    def test_trimestre(self):
        self.assertEqual(c.trimestre("Segunto Trimestre de 2024"),"2024-T2"); self.assertEqual(c.trimestre("Quarto Trimestre 2019"),"2019-T4"); self.assertIsNone(c.trimestre("2015"))
    def test_so_bage_do_rs(self):
        n,T=c.conta([CAB,["1","RS","Bagé","Hotel","10","20","1","2"],["2","RS","Candiota","Hotel","9","9","0","0"],["3","SP","Bagé","Hotel","9","9","0","0"]],hospedagem=True)
        self.assertEqual((n,T),(1,{"Hotel":[1,10,20,2]}))
    def test_cabecalho_deslocado(self):
        n,T=c.conta([CAB,["RS","BAGÉ","Pousada","5","8","0","0"]],hospedagem=True); self.assertEqual((n,T),(1,{"Pousada":[1,5,8,0]}))
    def test_formato_de_2019(self):
        n,T=c.conta([["CNPJ","UF","Localidade","Tipo de Hospedagem","UH","UHs Acessíveis","Total de Leitos"],["1","RS","Bagé","Hotel","40","2","80"]],hospedagem=True)
        self.assertEqual(T,{"Hotel":[1,40,80,0]})
    def test_arquivo_vazio_ou_estranho_falha(self):
        for ls in([],[["a","b"]],[CAB]):
            with self.assertRaises(ValueError): c.conta(ls)
    def test_acentos_em_latin1(self): self.assertEqual(c.linhas("UF;Município\nRS;Bagé\nSP;SÃO PAULO".encode("cp1252"))[1],["RS","Bagé"])
class Publicacao(unittest.TestCase):
    def test_capacidade_nao_expoe_estabelecimento(self):
        self.assertIsNone(c.capacidade({"Hotel":[13,600,1100,0],"Outros":[1,23,23,0]}))
        g=c.capacidade({"Hotel":[14,665,1132,0],"Outros":[1,23,23,0],"Pousada":[1,14,14,0],"Albergue/Hostel":[1,14,32,0]})
        self.assertEqual([(x["tipo"],x["meios"],x["leitos"]) for x in g],[("Hotel",14,1132),("Demais tipos",3,69)])
    def test_ausente_e_nulo_e_repetido_e_marcado(self):
        t={"Hotel":[3,9,18,0]}
        S=c.monta({c.HOSP:{"2025-T3":reg(3,"a",t),"2025-T4":reg(3,"b",t),"2026-T1":reg(3,"c",t)},"Guias de turismo":{"2025-T3":reg(28,"g"),"2026-T1":reg(28,"h")},"Agências de turismo":{"2025-T3":reg(1,"z"),"2025-T4":reg(1,"z"),"2026-T1":reg(0,"w")}})
        self.assertEqual(S["categorias"]["Guias de turismo"],[28,None,28]); self.assertEqual(S["ausentes"]["Guias de turismo"],["2025-T4"])
        self.assertEqual(S["categorias"]["Agências de turismo"],[1,1,0]); self.assertEqual(S["repetidos"],{"Agências de turismo":["2025-T4"]})
        self.assertEqual(S["publicado_em"],"2026-12-03")
class DadosPublicados(unittest.TestCase):
    def test_bate_com_os_arquivos_ja_publicados(self):
        S=c.le("cadastur_serie"); P=S["periodos"]
        for r in (x for x in c.le("leitos") if x["periodo"] in P):
            h=S["hospedagem"][P.index(r["periodo"])]; self.assertEqual((h["meios"],h["leitos"]),(r["meios"],r["leitos"]),r["periodo"])
        for h,n in zip(S["hospedagem"],S["categorias"][c.HOSP]): self.assertEqual(sum(h["tipos"].values()),n)
if __name__=="__main__": unittest.main()
