"""Indice de atividades turisticas (IBGE, Pesquisa Mensal de Servicos, tabela 8694): volume, Rio Grande do Sul e Brasil, 2022 = 100."""
import json,subprocess
from comum import MESES,grava,meta
U="https://servicodados.ibge.gov.br/api/v3/agregados/8694/periodos/{p}/variaveis/{v}?localidades=N1[all]|N3[41,42,43]&classificacao=11046[56728]"
def q(p,v):
    j=json.loads(subprocess.run(["curl","-gsS","--compressed","--retry","5","--retry-delay","8","-m","120",U.format(p=p,v=v)],capture_output=True).stdout)
    return {s["localidade"]["nome"]:{k:float(x) for k,x in s["serie"].items() if x.replace(".","",1).replace("-","",1).isdigit()} for s in j[0]["resultados"][0]["series"]}
def main():
    S,B,A=q("-60","7168"),q("-60","7167"),q("-24","11625"); R,BR="Rio Grande do Sul","Brasil"; ms=[m for m in sorted(S[R]) if m>="202301"]; u=ms[-1]
    if len(ms)<30: raise SystemExit("serie curta")
    grava("iatur",dict(serie=[dict(mes=f"{m[:4]}-{m[4:]}",rs=S[R][m],br=S[BR][m],rs_bruto=B[R].get(m)) for m in ms],acumulado=[dict(local=n,v=A[n][u]) for n in(R,"Santa Catarina","Paraná",BR)]))
    meta(iatur_ate=f"{MESES[int(u[4:])-1]}/{u[:4]}",iatur_periodo=f"jan a {MESES[int(u[4:])-1]}",iatur_ano=u[:4]); print(u,{n:A[n][u] for n in A},S[R][u],min(S[R][m] for m in ms))
if __name__=="__main__": main()
