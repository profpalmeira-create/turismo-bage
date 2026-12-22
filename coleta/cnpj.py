"""Empresas do turismo em Bage, a partir dos Dados Abertos do CNPJ (Receita Federal).
Uso: python coleta/cnpj.py            usa a base mais recente e nao repete base ja processada
     python coleta/cnpj.py 2026-12    forca uma base
Saem daqui apenas totais. Nome, CNPJ e endereco de empresa nunca sao gravados no site."""
import base64,collections,csv,glob,os,re,subprocess,sys,unicodedata,urllib.request
from concurrent.futures import ThreadPoolExecutor
from comum import ACTS,DADOS,MESES,RAW,SEGMENTOS,grava,le,meta,segmento
BASE="https://arquivos.receitafederal.gov.br/public.php/webdav";TOKEN="YggdBLfdninEJX9" # compartilhamento publico da Receita
AUT={"Authorization":"Basic "+base64.b64encode((TOKEN+":").encode()).decode()}
COD="8531"          # Bage na tabela Municipios da Receita (nao e o codigo do IBGE)
PEDACO=64*2**20
def lista(caminho=""):
    r=urllib.request.Request(f"{BASE}/{caminho}",method="PROPFIND",headers={**AUT,"Depth":"1"})
    return urllib.request.urlopen(r,timeout=90).read().decode()
def ultima_base():
    for m in sorted(set(re.findall(r"/webdav/(20\d\d-\d\d)/",lista())),reverse=True):
        if all(f"Estabelecimentos{i}.zip" in (x:=lista(m+"/")) for i in range(10)) and "Simples.zip" in x: return m
    raise SystemExit("nenhuma base completa encontrada")
def baixa(mes,nome,dest,ex):
    u=f"{BASE}/{mes}/{nome}"
    n=int(urllib.request.urlopen(urllib.request.Request(u,method="HEAD",headers=AUT),timeout=90).headers["Content-Length"])
    def um(a):
        i,ini=a; fim=min(ini+PEDACO,n)-1; f=f"{dest}.{i:03d}"
        for _ in range(8):
            subprocess.run(["curl","-sS","--fail","-m","1200","-u",TOKEN+":","-r",f"{ini}-{fim}","-o",f,u])
            if os.path.exists(f) and os.path.getsize(f)==fim-ini+1: return f
        raise RuntimeError(f"falha ao baixar {nome}")
    partes=list(ex.map(um,enumerate(range(0,n,PEDACO))))
    with open(dest,"wb") as o:
        for f in partes:
            with open(f,"rb") as r:
                while b:=r.read(2**22): o.write(b)
            os.remove(f)
def coleta(mes):
    os.makedirs(RAW,exist_ok=True); marca=os.path.join(RAW,"base.txt")
    if not os.path.exists(marca) or open(marca).read()!=mes:
        for f in glob.glob(RAW+"/*"): os.remove(f)
        open(marca,"w").write(mes)
    with ThreadPoolExecutor(8) as ex:
        for p in range(10):
            out=f"{RAW}/bage_{p}.csv"
            if os.path.exists(out): continue
            z=f"{RAW}/E{p}.zip"; baixa(mes,f"Estabelecimentos{p}.zip",z,ex)
            with open(out+".t","wb") as o:
                a=subprocess.Popen(["unzip","-p",z],stdout=subprocess.PIPE)
                subprocess.run(["grep","-aF",f';"RS";"{COD}";'],stdin=a.stdout,stdout=o,env={**os.environ,"LC_ALL":"C"})
                a.stdout.close()
                if a.wait(): raise RuntimeError(f"zip {p} com defeito")
            os.replace(out+".t",out); os.remove(z); print("parte",p,"ok",flush=True)
        if not os.path.exists(RAW+"/Simples.zip"): baixa(mes,"Simples.zip",RAW+"/S",ex); os.replace(RAW+"/S",RAW+"/Simples.zip")
BAIRROS={"GETULIO VARGAS":"Getúlio Vargas","TARUMA":"Tarumã","SAO JUDAS":"São Judas","SAO JORGE":"São Jorge","PASSO DO PRINCIPE":"Passo do Príncipe","ESTRELA D'ALVA":"Estrela D'Alva","SAO JOSE":"São José","TIARAJU":"Tiaraju","SAO MARTINS":"São Martins"}
def processa(mes):
    E=[]
    for f in glob.glob(RAW+"/bage_*.csv"):
        with open(f,encoding="latin1") as h: E+=[r for r in csv.reader(h,delimiter=";") if len(r)>20 and r[20]==COD and r[11] in ACTS]
    ids={r[0] for r in E}; mei=set()
    p=subprocess.Popen(["unzip","-p",RAW+"/Simples.zip"],stdout=subprocess.PIPE)
    for l in p.stdout:
        if l[1:9].decode("latin1") in ids:
            c=l.decode("latin1").strip().replace('"',"").split(";")
            if c[4]=="S": mei.add(c[0])
    at=[r for r in E if r[5]=="02"]
    if len(at)<500: raise SystemExit(f"so {len(at)} empresas ativas: coleta suspeita, nada foi publicado")
    a,m=map(int,mes.split("-")); a,m=(a,m-1) if m>1 else (a-1,12)   # ultimo mes completo
    def n(y,s,campo):
        i=10 if campo=="ab" else 6
        return sum(1 for r in E if (s is None or segmento(r[11])==s) and f"{y}01"<=r[i][:6]<=f"{y}{m:02d}" and (campo=="ab" or r[5]=="08"))
    lin=lambda s:dict(ab_ant=n(a-1,s,"ab"),ab=n(a,s,"ab"),bx_ant=n(a-1,s,"bx"),bx=n(a,s,"bx"))
    grava("empresas_resumo",[dict(ativas=len(at),mei=sum(r[0] in mei for r in at),**lin(None))])
    grava("empresas_seg",sorted([dict(segmento=s,ativas=sum(segmento(r[11])==s for r in at),mei=sum(segmento(r[11])==s and r[0] in mei for r in at),**lin(s)) for s in SEGMENTOS],key=lambda d:-d["ativas"]))
    ab=collections.Counter();bx=collections.Counter()
    for r in E:
        for s in("Todos",segmento(r[11])):
            ab[s,r[10][:6]]+=1
            if r[5]=="08": bx[s,r[6][:6]]+=1
    per=[(y,k) for y in range(a-3,a+1) for k in range(1,13) if (y,k)<=(a,m)]
    grava("empresas_mes",[dict(mes=f"{y}-{k:02d}",segmento=s,aberturas=ab[s,f"{y}{k:02d}"],baixas=bx[s,f"{y}{k:02d}"]) for s in ["Todos"]+SEGMENTOS for y,k in per])
    sem=lambda s:re.sub(r"\s+"," ",unicodedata.normalize("NFD",s).encode("ascii","ignore").decode().upper().strip())
    b=collections.Counter(sem(r[17]) for r in at if r[17].strip())
    grava("bairros",[dict(bairro=BAIRROS.get(k,k.title()),ativas=v) for k,v in b.most_common(12)])
    meta(cnpj_base=mes,cnpj_base_txt=f"{MESES[int(mes[5:])-1]}/{mes[:4]}",cnpj_periodo=f"jan a {MESES[m-1]}" if m>1 else "jan",cnpj_ano=str(a),cnpj_ano_ant=str(a-1),cnpj_ate=f"{MESES[m-1]}/{a}")
    print(le("empresas_resumo"))
if __name__=="__main__":
    mes=sys.argv[1] if len(sys.argv)>1 else ultima_base()
    if len(sys.argv)<2 and le("meta",{}).get("cnpj_base")==mes: print("base",mes,"ja processada")
    else: coleta(mes); processa(mes)
