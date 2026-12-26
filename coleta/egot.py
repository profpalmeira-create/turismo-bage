"""Enogastroolivoturismo: olivais e vinhedos dos municipios com lei municipal sobre o tema (IBGE, Producao Agricola Municipal, tabela 1613).
Area destinada a colheita (ha), area colhida (ha), quantidade (t) e valor da producao (mil reais correntes), por ano."""
import json,time,urllib.request
from comum import grava,meta
from regiao import IBGE
LEI=["Bagé","Candiota","Pinheiro Machado","Alegrete"]      # municipios com lei; inclua aqui quando houver outra
VAR={"2313":"area","216":"colhida","214":"toneladas","215":"valor"}; PROD={"2719":"azeitona","2748":"uva"}; ANOS=12
def q(u):
    for t in range(4):
        try: return json.load(urllib.request.urlopen("https://apisidra.ibge.gov.br/values/"+u.replace(" ","%20"),timeout=120))[1:]
        except Exception as e: erro=e; time.sleep(5*(t+1))
    raise SystemExit(repr(erro))
def num(v):
    v=str(v).strip()
    if v=="-": return 0                        # zero verdadeiro; "..", "..." e "X" sao dado ausente ou sigiloso
    try: return float(v) if "." in v else int(v)
    except ValueError: return None
def monta(L):
    """Agrupa as linhas do Sidra em {local: {produto: {variavel: [valor por ano]}}}."""
    anos=sorted({x["D2N"] for x in L}); T={}
    for x in L:
        nome=IBGE.get(x["D1C"],"RS"); s=T.setdefault(nome,{}).setdefault(PROD[x["D4C"]],{}).setdefault(VAR[x["D3C"]],[None]*len(anos))
        s[anos.index(x["D2N"])]=num(x["V"])
    return anos,T
def main():
    cod=",".join(c for c,n in IBGE.items() if n in LEI); fim=f"p/last {ANOS}/v/{','.join(VAR)}/c82/{','.join(PROD)}"
    anos,T=monta(q(f"t/1613/n6/{cod}/{fim}")+q(f"t/1613/n3/43/{fim}"))
    if set(T)!={*LEI,"RS"} or len(anos)!=ANOS: raise SystemExit("resposta do IBGE incompleta: nada foi publicado")
    if not T["RS"]["uva"]["area"][-1]: raise SystemExit("total do Estado ausente: nada foi publicado")
    grava("egot",dict(ate=anos[-1],anos=anos,municipios=LEI,series=T)); meta(egot_ano=anos[-1]); print(anos[-1],{n:(T[n]["azeitona"]["area"][-1],T[n]["uva"]["area"][-1]) for n in T})
if __name__=="__main__": main()
