"""Emprego formal no turismo em Bage, a partir dos microdados do Novo Caged (MTE), publicados so por FTP.
Cada divulgacao mensal traz MOV (no prazo), FOR (fora do prazo) e EXC (exclusoes). Saldo = MOV + FOR - EXC, pelo mes da movimentacao.
O total de cada divulgacao fica em site/data/caged/AAAAMM.json, para nao baixar tudo de novo."""
import collections,datetime,ftplib,io,json,os,subprocess,sys,time,unicodedata
from comum import ACTS,DADOS,MESES,RAW,grava,meta,segmento
HOST="ftp.mtps.gov.br"; RAIZ_FTP="/pdet/microdados/NOVO CAGED"; MUN="430160"; INICIO=202501
CACHE=os.path.join(DADOS,"caged")
sem=lambda s:unicodedata.normalize("NFD",s).encode("ascii","ignore").decode().lower().strip()
def conecta():
    for t in range(4):
        try:
            f=ftplib.FTP(HOST,timeout=120,encoding="latin-1"); f.login(); return f
        except (OSError,ftplib.Error) as e: erro=e; time.sleep(10*(t+1))
    raise SystemExit(f"FTP do MTE inacessivel: {erro!r}")
def le_7z(caminho,sinal,tot):
    """Le o 7z em fluxo e acumula (competencia, segmento) -> [admissoes, desligamentos]."""
    p=subprocess.Popen(["7z","x","-so",caminho],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
    H=[sem(c) for c in p.stdout.readline().decode("utf-8-sig").rstrip("\r\n").split(";")]
    ic,im,ix,iv=(H.index(c) for c in("competenciamov","municipio","subclasse","saldomovimentacao")); n=0
    for l in p.stdout:
        if MUN.encode() not in l: continue
        r=l.decode("utf-8","replace").rstrip("\r\n").split(";")
        sub=r[ix].zfill(7)
        if r[im]!=MUN or sub not in ACTS: continue
        tot[r[ic],segmento(sub)][0 if int(r[iv])>0 else 1]+=sinal; n+=1
    if p.wait(): raise RuntimeError("7z com defeito: "+caminho)
    return n
def divulgacao(f,am):
    tot=collections.defaultdict(lambda:[0,0]); os.makedirs(RAW,exist_ok=True)
    for tipo,sinal in(("MOV",1),("FOR",1),("EXC",-1)):
        nome=f"CAGED{tipo}{am}.7z"; loc=os.path.join(RAW,nome)
        for t in range(4):
            try:
                with open(loc,"wb") as o: f.retrbinary(f"RETR {RAIZ_FTP}/{str(am)[:4]}/{am}/{nome}",o.write,2**18)
                break
            except (OSError,EOFError,ftplib.Error) as e:
                if t==3: raise
                time.sleep(15); f=conecta()
        print(nome,le_7z(loc,sinal,tot),"registros",flush=True); os.remove(loc)
    os.makedirs(CACHE,exist_ok=True)
    with open(f"{CACHE}/{am}.json","w") as o: json.dump([[c,s,*v] for (c,s),v in sorted(tot.items())],o,ensure_ascii=False)
    return f
def publica():
    T=collections.defaultdict(lambda:[0,0]); ar=sorted(os.listdir(CACHE)); ult=ar[-1][:6]
    for a in ar:
        for c,s,x,y in json.load(open(f"{CACHE}/{a}")): T[c,s][0]+=x; T[c,s][1]+=y
    y=int(ult[:4]); m=int(ult[4:]); segs=sorted({s for _,s in T})
    per=[f"{a}{k:02d}" for a in(y-1,y) for k in range(1,13) if f"{a}{k:02d}"<=ult]
    som=lambda s,a,i:sum(v[i] for (c,g),v in T.items() if (s is None or g==s) and f"{a}01"<=c<=f"{a}{m:02d}")
    grava("emprego_mes",[dict(mes=f"{c[:4]}-{c[4:]}",admissoes=sum(T[c,s][0] for s in segs),desligamentos=sum(T[c,s][1] for s in segs)) for c in per])
    lin=lambda s:dict(admissoes=som(s,y,0),desligamentos=som(s,y,1),saldo=som(s,y,0)-som(s,y,1),saldo_ant=som(s,y-1,0)-som(s,y-1,1))
    grava("emprego_seg",sorted([dict(segmento=s,**lin(s)) for s in segs],key=lambda d:-d["admissoes"])); grava("emprego_resumo",[lin(None)])
    meta(caged_ref=ult,caged_ate=f"{MESES[m-1]}/{y}",caged_ano=str(y),caged_ano_ant=str(y-1),caged_periodo=f"jan a {MESES[m-1]}" if m>1 else "jan"); print(ult,lin(None))
def main():
    f=conecta(); hoje=datetime.date.today(); novos=0
    for a in range(INICIO//100,hoje.year+1):
        try: pastas=sorted(x.split("/")[-1] for x in f.nlst(f"{RAIZ_FTP}/{a}"))
        except ftplib.error_perm: continue
        for am in(p for p in pastas if p.isdigit() and int(p)>=INICIO):
            if not os.path.exists(f"{CACHE}/{am}.json"): f=divulgacao(f,am); novos+=1
    if novos: publica()
    else: print("sem divulgacao nova")
if __name__=="__main__": main()
