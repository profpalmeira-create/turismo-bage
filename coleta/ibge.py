"""Populacao estimada (tabela 6579) e PIB (tabela 5938) de Bage, IBGE/Sidra."""
import json,urllib.request
from comum import grava
def ult(u): return json.load(urllib.request.urlopen("https://apisidra.ibge.gov.br/values/"+u,timeout=90))[1]
p=ult("t/6579/n6/4301602/p/last%201"); g=ult("t/5938/n6/4301602/v/37/p/last%201")
grava("municipio",[dict(populacao=int(p["V"]),ano_pop=p["D2N"],pib_milhoes=round(int(g["V"])/1000,1),ano_pib=g["D3N"])]); print(p["V"],g["V"])
