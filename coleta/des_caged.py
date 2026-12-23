"""Emprego formal em todos os setores nos 42 municipios (Novo Caged, MTE). Guarda so contagens por municipio, setor e mes."""
import collections,datetime,ftplib,json,os,subprocess
from concurrent.futures import ThreadPoolExecutor
from caged import RAIZ_FTP,baixa,conecta
from comum import MESES,RAW,grava,le,periodo,sem
from des_regiao import COD,SETORES,TODOS,setor
C=os.path.join(RAW,"caged","todos"); MUN={c[:6].encode():n for c,n in COD.items()}; INICIO=202401
def le_7z(caminho,sinal,T):
    p=subprocess.Popen(["7z","x","-so",caminho],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,bufsize=2**20)
    H=[sem(c).lower() for c in p.stdout.readline().decode("utf-8-sig").rstrip("\r\n").split(";")]
    ic,im,ix,iv,iu=[H.index(c) for c in("competenciamov","municipio","subclasse","saldomovimentacao","uf")]; k=max(ic,im,ix,iv,iu)+1
    for l in p.stdout:
        r=l.split(b";",k)
        if r[iu]!=b"43": continue
        j=0 if int(r[iv])>0 else 1; s=SETORES.index(setor(r[ix].decode().zfill(7))); c=r[ic].decode()
        T["RS",s,c][j]+=sinal
        if r[im] in MUN: T[MUN[r[im]],s,c][j]+=sinal
    if p.wait(): raise RuntimeError("7z com defeito: "+caminho)
def divulgacao(am):
    T=collections.defaultdict(lambda:[0,0])
    for tipo,sinal in(("MOV",1),("FOR",1),("EXC",-1)):
        n=f"CAGED{tipo}{am}.7z"; loc=f"{C}/{n}"; baixa(f"{RAIZ_FTP}/{am[:4]}/{am}/{n}",loc); le_7z(loc,sinal,T); os.remove(loc)
    with open(f"{C}/{am}.json.t","w") as o: json.dump([[*k,*v] for k,v in T.items()],o)
    os.replace(f"{C}/{am}.json.t",f"{C}/{am}.json"); print(am,"ok",flush=True)
def publica():
    ar=sorted(x for x in os.listdir(C) if x.endswith(".json")); ult=ar[-1][:6]; y,m=int(ult[:4]),int(ult[4:]); T=collections.defaultdict(lambda:[0,0])
    for a in ar:
        with open(f"{C}/{a}") as h:
            for n,s,c,x,z in json.load(h): T[n,s,c][0]+=x; T[n,s,c][1]+=z
    per=[f"{a}{k:02d}" for a in range(INICIO//100,y+1) for k in range(1,13) if f"{a}{k:02d}"<=ult]; L={}
    for n in [*TODOS,"RS"]:
        L[n]=dict(adm=[sum(T[n,s,c][0] for s in range(10)) for c in per],desl=[sum(T[n,s,c][1] for s in range(10)) for c in per],
            setor=[sum(T[n,s,c][0]-T[n,s,c][1] for c in per if c[:4]==str(y)) for s in range(10)],
            setor_ant=[sum(T[n,s,c][0]-T[n,s,c][1] for c in per if c[:4]==str(y-1) and int(c[4:])<=m) for s in range(10)])
    grava("des_emprego",dict(ate=f"{MESES[m-1]}/{y}",ano=y,mes=m,periodo=periodo(y,m),meses=[f"{c[:4]}-{c[4:]}" for c in per],setores=SETORES,linhas=L)); print(ult,"RS",sum(L["RS"]["setor"]),"Bagé",sum(L["Bagé"]["setor"]))
def main():
    os.makedirs(C,exist_ok=True); f=conecta(); falta=[]
    for a in range(INICIO//100,datetime.date.today().year+1):
        try: falta+=[x for x in sorted(q.split("/")[-1] for q in f.nlst(f"{RAIZ_FTP}/{a}")) if x.isdigit() and not os.path.exists(f"{C}/{x}.json")]
        except ftplib.error_perm: pass
    f.close(); print("a baixar:",len(falta),flush=True)
    with ThreadPoolExecutor(3) as ex: list(ex.map(divulgacao,falta))
    publica()
if __name__=="__main__": main()
