"""Empresas de todos os setores nos 42 municipios (Receita Federal, Dados Abertos do CNPJ). So totais saem daqui.
Uso: python coleta/des_cnpj.py [aaaa-mm]"""
import collections,csv,glob,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from cnpj import baixa,ultima_base
from comum import MESES,RAW,grava,le
from des_regiao import RFB,SETORES,TODOS,setor
D=os.path.join(RAW,"des"); VERSAO=1
def coleta(mes):
    os.makedirs(D,exist_ok=True); marca=D+"/base.txt"
    if not os.path.exists(marca) or open(marca).read()!=mes:
        for f in glob.glob(D+"/*"): os.remove(f)
        open(marca,"w").write(mes)
    with ThreadPoolExecutor(8) as ex:
        for p in range(10):
            out=f"{D}/reg_{p}.csv"
            if os.path.exists(out): continue
            z=f"{D}/E{p}.zip"; baixa(mes,f"Estabelecimentos{p}.zip",z,ex)
            with open(out+".t","wb") as o:
                a=subprocess.Popen(["unzip","-p",z],stdout=subprocess.PIPE)
                subprocess.run(["grep","-aF"]+[x for c in RFB for x in("-e",f';"RS";"{c}";')],stdin=a.stdout,stdout=o,env={**os.environ,"LC_ALL":"C"})
                a.stdout.close()
                if a.wait(): raise RuntimeError(f"zip {p} com defeito")
            os.replace(out+".t",out); os.remove(z); print("parte",p,"ok",flush=True)
        if not os.path.exists(D+"/Simples.zip"): baixa(mes,"Simples.zip",D+"/S",ex); os.replace(D+"/S",D+"/Simples.zip")
def processa(mes):
    X=[]
    for f in glob.glob(D+"/reg_*.csv"):
        with open(f,encoding="latin1") as h: X+=[(r[0],r[5],r[6][:6],r[10][:6],r[11].zfill(7),RFB[r[20]]) for r in csv.reader(h,delimiter=";") if len(r)>20 and r[19]=="RS" and r[20] in RFB]
    if len(X)<100000: raise SystemExit(f"so {len(X)} estabelecimentos: coleta suspeita, nada foi publicado")
    ids={r[0] for r in X}; mei=set(); p=subprocess.Popen(["unzip","-p",D+"/Simples.zip"],stdout=subprocess.PIPE,bufsize=2**20)
    for l in p.stdout:
        if l[1:9].decode("latin1") in ids:
            c=l.decode("latin1").strip().replace('"',"").split(";")
            if c[4]=="S": mei.add(c[0])
    a,m=map(int,mes.split("-")); a,m=(a,m-1) if m>1 else (a-1,12)   # ultimo mes completo
    C={n:dict(municipio=n,ativas=0,mei=0,ab={},bx={},setor=[0]*10,setor_mei=[0]*10,ab_setor=[0]*10) for n in TODOS}; anos=range(a-6,a+1)
    for i,sit,dsit,dini,cn,n in X:
        c=C[n]; k=SETORES.index(setor(cn)); e=i in mei
        if sit=="02": c["ativas"]+=1; c["mei"]+=e; c["setor"][k]+=1; c["setor_mei"][k]+=e
        for campo,d in(("ab",dini),("bx",dsit if sit=="08" else "")):
            if d and int(d[:4]) in anos and 1<=int(d[4:6])<=m:      # mesmo periodo em todos os anos
                c[campo][d[:4]]=c[campo].get(d[:4],0)+1
                if campo=="ab" and d[:4]==str(a): c["ab_setor"][k]+=1
    grava("des_empresas",dict(base=mes,ate=f"{MESES[m-1]}/{a}",periodo=f"jan a {MESES[m-1]}" if m>1 else "jan",ano=a,anos=[str(x) for x in anos],setores=SETORES,versao=VERSAO,cidades=list(C.values())))
    print(mes,sum(c["ativas"] for c in C.values()),{y:sum(c["ab"].get(str(y),0) for c in C.values()) for y in anos})
if __name__=="__main__":
    mes=sys.argv[1] if len(sys.argv)>1 else ultima_base(); v=le("des_empresas") or {}
    if len(sys.argv)<2 and (v.get("base"),v.get("versao"))==(mes,VERSAO): print("base",mes,"ja processada")
    else: coleta(mes); processa(mes)
