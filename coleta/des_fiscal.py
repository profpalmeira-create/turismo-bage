"""Contas anuais dos municipios (Siconfi, Tesouro Nacional): receita, arrecadacao propria, transferencias, pessoal e investimento."""
import datetime
from concurrent.futures import ThreadPoolExecutor
from comum import grava,le
from des_regiao import COD,js
API="https://apidatalake.tesouro.gov.br/ords/siconfi/tt/dca?an_exercicio={}&no_anexo={}&id_ente={}"
def itens(a,x,c): return js(API.format(a,x,c),limite=60)["items"]
def le_ano(a,c):
    R=itens(a,"DCA-Anexo%20I-C",c)
    if not R: return None
    # receita liquida das deducoes (Fundeb e outras); so contas orcamentarias, sem as intra
    def rec(p): return sum((1 if r["coluna"].startswith("Receitas Brutas") else -1)*(r["valor"] or 0) for r in R if (r["cod_conta"] or "").startswith("RO"+p) and (r["coluna"].startswith("Receitas Brutas") or r["coluna"].startswith("Dedu") or r["coluna"].startswith("Outras Dedu")))
    D=itens(a,"DCA-Anexo%20I-D",c)
    def des(p,col="Despesas Liquidadas"): return sum(r["valor"] or 0 for r in D if (r["cod_conta"] or "")==("DO"+p+".00") and r["coluna"]==col)
    return dict(corrente=round(rec("1.0.0.0.00")),propria=round(rec("1.1.0.0.00")),transf=round(rec("1.7.0.0.00")),pop=R[0].get("populacao"),
        pessoal=round(des("3.1.00.00.00")),invest=round(des("4.4.00.00.00")),despesa=round(sum(des(p) for p in("3.0.00.00.00","4.0.00.00.00"))))
def main():
    v=le("des_fiscal") or {"linhas":{}}; L=v["linhas"]; ano=datetime.date.today().year; faltas=[]
    # contas antigas ficam guardadas; as duas ultimas podem ser retificadas e sao relidas
    T=[(a,c,n) for c,n in COD.items() for a in range(2018,ano) if a>=ano-2 or str(a) not in L.setdefault(n,{})]
    def um(t):
        try: return t,le_ano(t[0],t[1])
        except SystemExit as e: print(e); return t,None
    with ThreadPoolExecutor(8) as ex:
        for k,((a,c,n),x) in enumerate(ex.map(um,T)):
            if x and x["corrente"]>0: L.setdefault(n,{})[str(a)]=x
            if k%60==59: grava("des_fiscal",v)
    faltas=[f"{n} {a}" for n in COD.values() for a in range(2018,ano) if str(a) not in L[n]]
    ult=max(a for d in L.values() for a in d if sum(a in e for e in L.values())>=34)   # ultimo ano com pelo menos 80% das contas
    grava("des_fiscal",dict(ano=ult,linhas=L,faltas=faltas)); print(ult,L["Bagé"][ult],"faltam",faltas)
if __name__=="__main__": main()
