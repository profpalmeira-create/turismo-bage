"""Empresas do turismo em Bage e na regiao, a partir dos Dados Abertos do CNPJ (Receita Federal).
Uso: python coleta/cnpj.py            usa a base mais recente e nao repete base ja processada
     python coleta/cnpj.py 2026-12    forca uma base
Saem daqui apenas totais. Nome, CNPJ e endereco de empresa nunca sao gravados no site."""
import base64,collections,csv,glob,os,re,subprocess,sys,urllib.request
from concurrent.futures import ThreadPoolExecutor
from comum import ACTS,DADOS,MESES,RAW,SEGMENTOS,grava,le,mediana,meta,periodo,segmento,sem
from regiao import RFB
BASE="https://arquivos.receitafederal.gov.br/public.php/webdav";TOKEN="YggdBLfdninEJX9" # compartilhamento publico da Receita
AUT={"Authorization":"Basic "+base64.b64encode((TOKEN+":").encode()).decode()}
VERSAO=3            # aumente ao mudar o calculo, para reprocessar a mesma base
COD="8531"          # Bage na tabela Municipios da Receita (nao e o codigo do IBGE)
PEDACO=64*2**20
def lista(caminho=""):
    r=urllib.request.Request(f"{BASE}/{caminho}",method="PROPFIND",headers={**AUT,"Depth":"1"})
    return urllib.request.urlopen(r,timeout=90).read().decode()
def ultima_base():
    for m in sorted(set(re.findall(r"/webdav/(20\d\d-\d\d)/",lista())),reverse=True):
        x=lista(m+"/")      # uma consulta por mes, nao uma por arquivo
        if all(f"Estabelecimentos{i}.zip" in x for i in range(10)) and "Simples.zip" in x: return m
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
        for f in glob.glob(RAW+"/*"):
            if os.path.isfile(f): os.remove(f)      # raw/caged e de outro coletor
        open(marca,"w").write(mes)
    with ThreadPoolExecutor(8) as ex:
        for p in range(10):
            out=f"{RAW}/reg_{p}.csv"
            if os.path.exists(out): continue
            z=f"{RAW}/E{p}.zip"; baixa(mes,f"Estabelecimentos{p}.zip",z,ex)
            with open(out+".t","wb") as o:
                a=subprocess.Popen(["unzip","-p",z],stdout=subprocess.PIPE)
                subprocess.run(["grep","-aF"]+[x for c in RFB for x in("-e",f';"RS";"{c}";')],stdin=a.stdout,stdout=o,env={**os.environ,"LC_ALL":"C"})
                a.stdout.close()
                if a.wait(): raise RuntimeError(f"zip {p} com defeito")
            os.replace(out+".t",out); os.remove(z); print("parte",p,"ok",flush=True)
        if not os.path.exists(RAW+"/Simples.zip"): baixa(mes,"Simples.zip",RAW+"/S",ex); os.replace(RAW+"/S",RAW+"/Simples.zip")
BAIRROS={"GETULIO VARGAS":"Getúlio Vargas","TARUMA":"Tarumã","SAO JUDAS":"São Judas","SAO JORGE":"São Jorge","PASSO DO PRINCIPE":"Passo do Príncipe","ESTRELA D'ALVA":"Estrela D'Alva","SAO JOSE":"São José","TIARAJU":"Tiaraju","SAO MARTINS":"São Martins"}
def cnaes():
    z=RAW+"/Cnaes.zip"
    if not os.path.exists(z): subprocess.run(["curl","-sS","--fail","--retry","5","-u",TOKEN+":","-o",z,f"{BASE}/{open(RAW+'/base.txt').read()}/Cnaes.zip"],check=True)
    t=subprocess.run(["unzip","-p",z],stdout=subprocess.PIPE).stdout.decode("latin1")
    return {r[0]:r[1] for r in csv.reader(t.splitlines(),delimiter=";")}
def processa(mes):
    X=[]
    for f in glob.glob(RAW+"/reg_*.csv"):
        with open(f,encoding="latin1") as h: X+=[r for r in csv.reader(h,delimiter=";") if len(r)>20 and r[19]=="RS" and r[20] in RFB and r[11] in ACTS]
    ids={r[0] for r in X}; mei=set()
    p=subprocess.Popen(["unzip","-p",RAW+"/Simples.zip"],stdout=subprocess.PIPE)
    for l in p.stdout:
        if l[1:9].decode("latin1") in ids:
            c=l.decode("latin1").strip().replace('"',"").split(";")
            if c[4]=="S": mei.add(c[0])
    E=[r for r in X if r[20]==COD]; at=[r for r in E if r[5]=="02"]
    if len(at)<500: raise SystemExit(f"so {len(at)} empresas ativas: coleta suspeita, nada foi publicado")
    a,m=map(int,mes.split("-")); ref=a+(m-1)/12; a,m=(a,m-1) if m>1 else (a-1,12)   # ultimo mes completo
    def n(y,s,campo,B=E):
        i=10 if campo=="ab" else 6
        return sum(1 for r in B if (s is None or segmento(r[11])==s) and f"{y}01"<=r[i][:6]<=f"{y}{m:02d}" and (campo=="ab" or r[5]=="08"))
    lin=lambda s,B=E:dict(ab_ant=n(a-1,s,"ab",B),ab=n(a,s,"ab",B),bx_ant=n(a-1,s,"bx",B),bx=n(a,s,"bx",B))
    idade=lambda r:ref-(int(r[10][:4])+(int(r[10][4:6])-1)/12)
    ids_at=[idade(r) for r in at]
    fx=[("Menos de 1 ano",0,1),("1 a 3 anos",1,3),("3 a 5 anos",3,5),("5 a 10 anos",5,10),("10 anos ou mais",10,999)]
    novas=[r for r in E if f"{a}01"<=r[10][:6]<=f"{a}{m:02d}"]
    grava("empresas_resumo",[dict(ativas=len(at),mei=sum(r[0] in mei for r in at),cnaes=len({r[11] for r in at}),idade_mediana=round(mediana(ids_at),1),inaptas=sum(r[5]=="04" for r in E),novas_mei=sum(r[0] in mei for r in novas),**lin(None))])
    grava("empresas_idade",[dict(faixa=f,ativas=sum(x<=i<y for i in ids_at)) for f,x,y in fx])
    grava("empresas_seg",sorted([dict(segmento=s,ativas=sum(segmento(r[11])==s for r in at),mei=sum(segmento(r[11])==s and r[0] in mei for r in at),**lin(s)) for s in SEGMENTOS],key=lambda d:-d["ativas"]))
    ab=collections.Counter();bx=collections.Counter()
    for r in E:
        for s in("Todos",segmento(r[11])):
            ab[s,r[10][:6]]+=1
            if r[5]=="08": bx[s,r[6][:6]]+=1
    per=[(y,k) for y in range(a-3,a+1) for k in range(1,13) if (y,k)<=(a,m)]
    grava("empresas_mes",[dict(mes=f"{y}-{k:02d}",segmento=s,aberturas=ab[s,f"{y}{k:02d}"],baixas=bx[s,f"{y}{k:02d}"]) for s in ["Todos"]+SEGMENTOS for y,k in per])
    # sobrevivencia: das abertas no ano Y, quantas continuam com cadastro ativo hoje
    grava("empresas_coorte",[dict(ano=str(y),abertas=len(c),ativas=sum(r[5]=="02" for r in c)) for y in range(a-8,a+1) if (c:=[r for r in E if r[10][:4]==str(y)])])
    b=collections.Counter(); bn=collections.Counter()
    for r in at:
        k=re.sub(r"\s+"," ",sem(r[17]))
        if k: b[k]+=1; bn[k]+=r in novas
    grava("bairros",[dict(bairro=BAIRROS.get(k,k.title()),ativas=v,novas=bn[k]) for k,v in b.most_common(12)])
    # regiao
    N=cnaes(); reg=[]; por={}
    for c,nome in RFB.items():
        B=[r for r in X if r[20]==c]; A=[r for r in B if r[5]=="02"]; por[nome]=collections.Counter(r[11] for r in A)
        reg.append(dict(municipio=nome,ativas=len(A),mei=sum(r[0] in mei for r in A),segmentos={s:sum(segmento(r[11])==s for r in A) for s in SEGMENTOS},**lin(None,B)))
    grava("regiao_empresas",reg)
    grava("empresas_cnae",[dict(cnae=c,atividade=N.get(c,c),segmento=segmento(c),bage=por["Bagé"][c],cidades=sum(por[x][c]>0 for x in por),regiao=sum(por[x][c] for x in por)) for c in sorted(ACTS) if sum(por[x][c] for x in por)])
    meta(cnpj_base=mes,cnpj_versao=VERSAO,cnpj_base_txt=f"{MESES[int(mes[5:])-1]}/{mes[:4]}",cnpj_periodo=periodo(a,m),cnpj_ano=str(a),cnpj_ano_ant=str(a-1),cnpj_ate=f"{MESES[m-1]}/{a}")
    print(le("empresas_resumo"),len(X))
if __name__=="__main__":
    mes=sys.argv[1] if len(sys.argv)>1 else ultima_base()
    q=le("meta",{}); atual=q.get("cnpj_base") or ""
    if len(sys.argv)<2 and mes<atual: mes=atual      # listagem incompleta da Receita: nunca voltar a uma base mais antiga
    if len(sys.argv)<2 and (atual,q.get("cnpj_versao"))==(mes,VERSAO): print("base",mes,"ja processada")
    else: coleta(mes); processa(mes)
