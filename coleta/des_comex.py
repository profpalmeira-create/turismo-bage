"""Exportacoes e importacoes por municipio (Comex Stat, MDIC). O municipio e o do domicilio fiscal da empresa, nao o da producao."""
import collections,json,time
from comum import MESES,grava,le,sem
from des_regiao import COD,TODOS,js,abre
API="https://api-comexstat.mdic.gov.br/cities"
NOME={sem(n):n for n in TODOS}; NOME["SANTANA DO LIVRAMENTO"]="Sant'Ana do Livramento"
def consulta(fluxo,de,ate,det,cid=None):
    b=dict(flow=fluxo,monthDetail=False,period={"from":de,"to":ate},filters=[dict(filter="city",values=list(COD))] if cid is None else [dict(filter="state",values=["45"])],details=det,metrics=["metricFOB"])
    time.sleep(11)      # a API limita a frequencia de consultas
    r=json.loads(abre(API+"?language=pt",dados=json.dumps(b).encode(),cab={"Content-Type":"application/json"},espera=15))
    return r["data"]["list"]
cid=lambda r:NOME[sem(r["noMunMinsgUf"].split(" - ")[0])]
def main():
    u=js(API+"/dates/updated")["data"]; a,m=int(u["year"]),int(u["monthNumber"]); v=le("des_comex") or {}
    if v.get("ate")==f"{MESES[m-1]}/{a}": print("sem mes novo"); return
    # a API aplica o intervalo de meses a cada ano: 2010-01 a 2026-11 devolve jan a nov de todos os anos. Por isso, duas consultas.
    fim=f"{a}-{m:02d}"; S={}
    def anual(f,det,ch,uf=None):
        T=collections.defaultdict(dict)
        for r in consulta(f,"2010-01",f"{a-1}-12",[det],uf): T[ch(r)][r["year"]]=int(r["metricFOB"])
        P=collections.defaultdict(dict)
        for r in consulta(f,f"{a-1}-01",fim,[det],uf): P[ch(r)][r["year"]]=int(r["metricFOB"])
        return dict(anual=T,periodo=P)          # periodo: janeiro ao ultimo mes, ano atual e anterior
    for f in("export","import"): S[f]=anual(f,"city",cid)
    rs=anual("export","state",lambda r:"RS",1)
    pr=collections.defaultdict(collections.Counter); pa=collections.defaultdict(collections.Counter); nome={}
    for r in consulta("export",f"{a}-01",fim,["city","heading"]): pr[cid(r)][r["headingCode"]]+=int(r["metricFOB"]); nome[r["headingCode"]]=r["heading"]
    for r in consulta("export",f"{a}-01",fim,["city","country"]): pa[cid(r)][r["country"]]+=int(r["metricFOB"])
    if not pr["Bagé"] or not rs["anual"]: raise SystemExit("coleta suspeita")
    grava("des_comex",dict(ate=f"{MESES[m-1]}/{a}",periodo=f"jan a {MESES[m-1]}" if m>1 else "jan",ano=a,exp=S["export"],imp=S["import"],rs={k:v["RS"] for k,v in rs.items()},produtos=pr,paises=pa,nomes=nome))
    print(a,m,S["export"]["anual"]["Bagé"],S["export"]["periodo"]["Bagé"],rs["periodo"],pr["Bagé"].most_common(3))
if __name__=="__main__": main()
