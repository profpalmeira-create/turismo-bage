"""Olivais e vinhedos de todos os municipios do RS (IBGE, Producao Agricola Municipal, tabela 1613): area (ha) e quantidade (t), por ano."""
import json,time,urllib.request
from comum import grava,meta
PROD={"2719":"azeitona","2748":"uva"}; VAR={"2313":"area","214":"t"}; ANOS=12
def q(u):
    for t in range(4):
        try: return json.load(urllib.request.urlopen("https://apisidra.ibge.gov.br/values/"+u.replace(" ","%20"),timeout=180))[1:]
        except Exception as e: erro=e; time.sleep(5*(t+1))
    raise SystemExit(repr(erro))
def num(v):
    v=str(v).strip()
    if v=="-": return 0                        # zero verdadeiro; "..", "..." e "X" sao dado ausente ou sigiloso
    try: return float(v) if "." in v else int(v)
    except ValueError: return None
def monta(L):
    """{codigo: {produto: {variavel: [valor por ano]}}}, so com quem teve area em algum ano."""
    anos=sorted({x["D2N"] for x in L}); T={}
    for x in L: T.setdefault(x["D1C"],{}).setdefault(PROD[x["D4C"]],{}).setdefault(VAR[x["D3C"]],[None]*len(anos))[anos.index(x["D2N"])]=num(x["V"])
    return anos,{c:{p:v for p,v in d.items() if any(v["area"])} for c,d in T.items() if any(any(v["area"]) for v in d.values())}
def main():
    L=[]
    for p in PROD:
        for v in VAR: L+=q(f"t/1613/n6/in n3 43/p/last {ANOS}/v/{v}/c82/{p}")+q(f"t/1613/n3/43/p/last {ANOS}/v/{v}/c82/{p}")
    anos,T=monta(L)
    if len(anos)!=ANOS or "43" not in T or not T["43"]["uva"]["area"][-1] or len(T)<200: raise SystemExit("resposta do IBGE incompleta: nada foi publicado")
    grava("egot",dict(ate=anos[-1],anos=anos,series=T)); meta(egot_ano=anos[-1])
    print(anos[-1],len(T),{p:sum(1 for d in T.values() if p in d and d[p]["area"][-1]) for p in PROD.values()})
if __name__=="__main__": main()
