"""Credito e depositos bancarios por municipio (Estban, Banco Central). Um retrato por ano, sempre no mes da base mais recente."""
import csv,datetime,io,urllib.error,urllib.request,zipfile
from comum import MESES,grava,le,sem
from des_regiao import TODOS
U="https://www.bcb.gov.br/content/estatisticas/estatistica_bancaria_estban/municipio/{}_ESTBAN"
N={sem(n).replace("SANT'ANA","SANTANA"):n for n in TODOS}
def baixa(am):
    for s in(".csv.zip",".ZIP"):
        try: return urllib.request.urlopen(urllib.request.Request(U.format(am)+s,headers={"User-Agent":"Mozilla/5.0"}),timeout=180).read()
        except urllib.error.HTTPError as e:
            if e.code!=404: raise
def resumo(b):
    z=zipfile.ZipFile(io.BytesIO(b)); t=z.read(z.namelist()[0]).decode("latin1").splitlines()
    i=next(k for k,l in enumerate(t) if l.startswith("#DATA_BASE")); H=t[i].split(";"); c=lambda p:next(k for k,h in enumerate(H) if h.startswith(p))
    K=dict(credito=c("VERBETE_160"),rural=c("VERBETE_163"),imob=c("VERBETE_169"),vista=c("VERBETE_401_SERVICOS"),poup=c("VERBETE_420"),prazo=c("VERBETE_432"),ag=c("AGEN_PROCESSADAS")); im,iu=c("MUNICIPIO"),c("UF")
    S={m:dict.fromkeys(K,0) for m in [*TODOS,"RS"]}
    for r in csv.reader(t[i+1:],delimiter=";"):
        if len(r)<20 or r[iu]!="RS": continue
        n=N.get(sem(r[im]).replace("SANT'ANA","SANTANA").replace("SANT ANA","SANTANA"))
        for k,j in K.items():
            x=int(float(r[j] or 0)); S["RS"][k]+=x
            if n: S[n][k]+=x
    return S
def main():
    h=datetime.date.today(); a,m=h.year,h.month; b=None
    while not b:
        m-=1
        if m==0: a,m=a-1,12
        if a<h.year-1: raise SystemExit("nenhuma base Estban recente")
        b=baixa(f"{a}{m:02d}")
    v=le("des_credito") or {}
    if v.get("mes")==f"{a}{m:02d}": print("base ja processada"); return
    A={str(a):resumo(b)}
    for y in range(a-8,a):
        x=baixa(f"{y}{m:02d}")
        if x: A[str(y)]=resumo(x)
    if A[str(a)]["Bagé"]["credito"]<1e8: raise SystemExit("coleta suspeita")
    grava("des_credito",dict(mes=f"{a}{m:02d}",ate=f"{MESES[m-1]}/{a}",anos=sorted(A),linhas={n:{k:[A[y][n][k] for y in sorted(A)] for k in A[str(a)][n]} for n in [*TODOS,"RS"]}))
    print(a,m,A[str(a)]["Bagé"],[n for n in TODOS if not A[str(a)][n]["credito"]])
if __name__=="__main__": main()
