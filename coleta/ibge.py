"""IBGE/Sidra: populacao (6579), PIB (5938), area de olivais e vinhedos (PAM, 1613) e rebanho ovino (PPM, 3939) na regiao."""
import collections,json,time,urllib.request
from comum import grava,meta
from regiao import APATUR,IBGE
COD=",".join(IBGE)
def q(u):
    for t in range(4):
        try: return json.load(urllib.request.urlopen("https://apisidra.ibge.gov.br/values/"+u.replace(" ","%20"),timeout=120))[1:]
        except Exception as e: erro=e; time.sleep(5*(t+1))
    raise SystemExit(repr(erro))
num=lambda v:float(v) if v.replace(".","",1).replace("-","",1).isdigit() else 0
pop=q(f"t/6579/n6/{COD}/p/last 1"); pib=q(f"t/5938/n6/{COD}/v/37/p/last 1")
P={x["D1C"]:int(x["V"]) for x in pop}; G={x["D1C"]:num(x["V"]) for x in pib}; ag=pib[0]["D3N"]
grava("municipio",[dict(populacao=P["4301602"],ano_pop=pop[0]["D2N"],pib_milhoes=round(G["4301602"]/1000,1),ano_pib=ag)])
pam=q(f"t/1613/n6/{COD}/v/2313/p/last 12/c82/2719,2748"); ov=q(f"t/3939/n6/{COD}/v/105/p/last 12/c79/2677")
A=collections.defaultdict(dict); S=collections.defaultdict(lambda:[0,0,0]); SA=collections.defaultdict(lambda:[0,0,0]); ig=lambda x:IBGE[x["D1C"]] in APATUR
for x in pam:
    k=0 if x["D4C"]=="2719" else 1; A[x["D1C"],x["D3N"]][k]=num(x["V"]); S[x["D3N"]][k]+=num(x["V"]); SA[x["D3N"]][k]+=num(x["V"])*ig(x)
for x in ov: A[x["D1C"],x["D3N"]][2]=num(x["V"]); S[x["D3N"]][2]+=num(x["V"]); SA[x["D3N"]][2]+=num(x["V"])*ig(x)
u=max(S)
grava("regiao_vocacao",[dict(municipio=n,populacao=P[c],pib_pc=round(1000*G[c]/P[c]),olivais=A[c,u].get(0,0),vinhedos=A[c,u].get(1,0),ovinos=A[c,u].get(2,0)) for c,n in IBGE.items()])
grava("vocacao_serie",[dict(ano=a,olivais=v[0],vinhedos=v[1],ovinos=v[2],ap_olivais=SA[a][0],ap_vinhedos=SA[a][1],ap_ovinos=SA[a][2],bage_olivais=A["4301602",a].get(0,0),bage_vinhedos=A["4301602",a].get(1,0)) for a,v in sorted(S.items())])
meta(pam_ano=u,pop_ano=pop[0]["D2N"]); print(u,S[u],P["4301602"])
