"""Emprego formal, a partir dos microdados do Novo Caged (MTE), publicados so por FTP.
Cada divulgacao mensal traz MOV (no prazo), FOR (fora do prazo) e EXC (exclusoes). Saldo = MOV + FOR - EXC, pelo mes da movimentacao.
raw/caged guarda os registros de Bage e das atividades do turismo na regiao (nao vai para o repositorio); o site recebe so agregados."""
import collections,csv,datetime,ftplib,json,os,subprocess,sys,time
from concurrent.futures import ThreadPoolExecutor
from comum import ACTS,MESES,RAW,SEGMENTOS,grava,le,mediana,meta,periodo,segmento,sem
from regiao import CAGED
HOST="ftp.mtps.gov.br"; RAIZ_FTP="/pdet/microdados/NOVO CAGED"; BAGE="430160"; INICIO=202301; VERSAO=1
C=os.path.join(RAW,"caged"); ACTB={a.encode() for a in ACTS}; REG={k.encode():v for k,v in CAGED.items()}
def conecta():
    for t in range(5):
        try:
            f=ftplib.FTP(HOST,timeout=120,encoding="latin-1"); f.login(); return f
        except (OSError,EOFError,ftplib.Error) as e: erro=e; time.sleep(15*(t+1))
    raise SystemExit(f"FTP do MTE inacessivel: {erro!r}")
def baixa(caminho,loc):
    for t in range(6):
        try:
            f=conecta()
            with open(loc,"wb") as o: f.retrbinary("RETR "+caminho,o.write,2**18)
            f.close(); return
        except (OSError,EOFError,ftplib.Error) as e:
            if t==5: raise
            time.sleep(20)
CAMPOS="competenciamov municipio subclasse saldomovimentacao cbo2002ocupacao graudeinstrucao idade sexo indtrabintermitente salario".split()
def le_7z(caminho,sinal,linhas,geral):
    p=subprocess.Popen(["7z","x","-so",caminho],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,bufsize=2**20)
    H=[sem(c).lower() for c in p.stdout.readline().decode("utf-8-sig").rstrip("\r\n").split(";")]; I=[H.index(c) for c in CAMPOS]
    ic,im,ix,iv=I[:4]; iu=H.index("uf"); k=max(ic,im,ix,iv,iu)+1
    for l in p.stdout:
        r=l.split(b";",k); sub=r[ix].zfill(7); act=sub in ACTB; mun=r[im]; j=0 if int(r[iv])>0 else 1; c=r[ic].decode()
        geral["BR","total",c][j]+=sinal
        if r[iu]==b"43": geral["RS","total",c][j]+=sinal
        if act:
            geral["BR",segmento(sub.decode()),c][j]+=sinal
            if r[iu]==b"43": geral["RS",segmento(sub.decode()),c][j]+=sinal
        if mun==b"430160" or (act and mun in REG):
            q=l.decode("utf-8","replace").rstrip("\r\n").split(";"); linhas.append([sinal]+[q[i] for i in I])
    if p.wait(): raise RuntimeError("7z com defeito: "+caminho)
def divulgacao(am):
    L=[]; G=collections.defaultdict(lambda:[0,0])
    for tipo,sinal in(("MOV",1),("FOR",1),("EXC",-1)):
        nome=f"CAGED{tipo}{am}.7z"; loc=os.path.join(C,nome); baixa(f"{RAIZ_FTP}/{am[:4]}/{am}/{nome}",loc); le_7z(loc,sinal,L,G); os.remove(loc)
    with open(f"{C}/{am}.json.t","w") as o: json.dump(dict(linhas=L,geral=[[*k,*v] for k,v in G.items()]),o)
    os.replace(f"{C}/{am}.json.t",f"{C}/{am}.json"); print(am,len(L),flush=True)
def fx_idade(i): i=int(i or 0); return "Até 24 anos" if i<25 else "25 a 29" if i<30 else "30 a 39" if i<40 else "40 a 49" if i<50 else "50 anos ou mais"
def fx_instr(g): g=int(g or 0); return "Fundamental ou menos" if g<=5 else "Médio incompleto" if g==6 else "Médio completo" if g==7 else "Superior incompleto" if g==8 else "Superior completo ou mais" if g in(9,10,11,80) else "Não informado"
CBO={"513505":"Auxiliar de serviços de alimentação","513315":"Camareiro de hotel","782405":"Motorista de ônibus rodoviário","513435":"Atendente de lanchonete","513205":"Cozinheiro geral","513405":"Garçom","422120":"Recepcionista de hotel","514320":"Faxineiro","717020":"Servente de obras","411010":"Assistente administrativo","521110":"Vendedor de comércio varejista","513420":"Barman","421125":"Operador de caixa","411005":"Auxiliar de escritório","782410":"Motorista de ônibus urbano","513610":"Pizzaiolo","513605":"Churrasqueiro","513425":"Copeiro","414105":"Almoxarife","782510":"Motorista de caminhão","519110":"Entregador (motociclista)","510130":"Chefe de bar","510135":"Maître","848510":"Açougueiro","848305":"Padeiro","514325":"Trabalhador de manutenção de edificações","517410":"Porteiro","517420":"Vigia","513215":"Cozinheiro industrial","422105":"Recepcionista","782305":"Motorista de carro de passeio","782310":"Motorista de furgão","516345":"Auxiliar de lavanderia","516305":"Lavadeiro","141505":"Gerente de hotel","141510":"Gerente de restaurante","141515":"Gerente de bar"}
SM={2023:1320,2024:1412,2025:1518,2026:1621,2027:None}
def publica():
    ar=sorted(x for x in os.listdir(C) if x.endswith(".json")); ult=ar[-1][:6]; y,m=int(ult[:4]),int(ult[4:])
    T=collections.Counter(); G=collections.defaultdict(lambda:[0,0])
    for a in ar:
        with open(f"{C}/{a}") as h: d=json.load(h)
        for r in d["linhas"]: r[3]=r[3].zfill(7); T[tuple(r[1:])]+=r[0]
        for t,s,c,x,z in d["geral"]: G[t,s,c][0]+=x; G[t,s,c][1]+=z
    R=[(k,n) for k,n in T.items() if n]   # exclusoes ja abatidas do evento original
    act=lambda k:k[2] in ACTS; adm=lambda k:int(k[3])>0; no=lambda k,a:f"{a}01"<=k[0]<=f"{a}{m:02d}"
    per=[f"{a}{k:02d}" for a in range(INICIO//100,y+1) for k in range(1,13) if f"{a}{k:02d}"<=ult]
    F=collections.defaultdict(lambda:[0,0])      # (municipio, subclasse, mes)
    for k,n in R:
        if act(k): F[k[1],k[2],k[0]][0 if adm(k) else 1]+=n
    def som(a,mun=None,f=lambda s:True):
        x=z=0
        for (mu,s,c),v in F.items():
            if (mun is None or mu==mun) and f(s) and f"{a}01"<=c<=f"{a}{m:02d}": x+=v[0]; z+=v[1]
        return x,z
    rais=le("rais") or {}
    grava("emprego_mes",[dict(mes=f"{c[:4]}-{c[4:]}",admissoes=sum(v[0] for (mu,s,k),v in F.items() if mu==BAGE and k==c),desligamentos=sum(v[1] for (mu,s,k),v in F.items() if mu==BAGE and k==c)) for c in per])
    def lin(mun,f):
        x,z=som(y,mun,f); p,q=som(y-1,mun,f); return dict(admissoes=x,desligamentos=z,saldo=x-z,saldo_ant=p-q,adm_ant=p,desl_ant=q)
    est=rais.get("estoque",{})
    e_seg=lambda mu,s:sum(v for c,v in est.get(mu,{}).items() if segmento(c)==s) if est else None
    pos=lambda s,mu=BAGE:sum(v[0]-v[1] for (a,b,c),v in F.items() if a==mu and s(b) and c>"202512")
    ref=lambda e,s:None if e is None else e+pos(s)
    grava("emprego_seg",[dict(segmento=s,dez=e_seg(BAGE,s),estoque=ref(e_seg(BAGE,s),lambda b,s=s:segmento(b)==s),**lin(BAGE,lambda b,s=s:segmento(b)==s)) for s in SEGMENTOS])
    tot_e=sum(est.get(BAGE,{}).values()) if est else None
    grava("emprego_resumo",[dict(dez=tot_e,estoque=ref(tot_e,lambda b:True),**lin(BAGE,lambda b:True))])
    subs=sorted({s for mu,s,_ in F if mu==BAGE}|set(est.get(BAGE,{})))
    grava("emprego_cnae",[dict(cnae=s,estoque=(est.get(BAGE,{}).get(s,0)+pos(lambda b,s=s:b==s)) if est else None,**lin(BAGE,lambda b,s=s:b==s)) for s in subs])
    grava("regiao_emprego",[dict(municipio=n,dez=sum(est.get(c,{}).values()) if est else None,**lin(c,lambda b:True)) for c,n in CAGED.items()])
    def g(t,s,a):
        x=z=0
        for (tt,ss,c),v in G.items():
            if tt==t and (ss==s if s=="total" else ss!="total") and f"{a}01"<=c<=f"{a}{m:02d}": x+=v[0]; z+=v[1]
        return x,z
    cb=[sum(n*(1 if adm(k)==w else 0) for k,n in R if k[1]==BAGE and no(k,y)) for w in(True,False)]
    comp=[("Turismo, Bagé",*som(y,BAGE),tot_e),("Todos os setores, Bagé",*cb,rais.get("total",{}).get(BAGE)),("Turismo, RS",*g("RS","act",y),sum(rais["rs_seg"].values()) if rais else None),("Todos os setores, RS",*g("RS","total",y),rais.get("total",{}).get("RS")),("Turismo, Brasil",*g("BR","act",y),None),("Todos os setores, Brasil",*g("BR","total",y),None)]
    grava("emprego_comp",[dict(territorio=n,admissoes=x,desligamentos=z,saldo=x-z,dez=e,variacao=round(100*(x-z)/e,2) if e else None) for n,x,z,e in comp])
    # talentos: so recortes com 10 ou mais admissoes
    B=[(k,n) for k,n in R if k[1]==BAGE]
    num=lambda s:float((s or "0").replace(".","").replace(",",".")) if "," in (s or "") else float(s or 0)
    def sal(f,a):
        lim=SM.get(a) or SM[max(k for k,v in SM.items() if v)]
        return [num(k[9]) for k,n in B if adm(k) and no(k,a) and k[8]=="0" and .3*lim<=num(k[9])<=150*lim and f(k) for _ in range(max(n,0))]
    md=lambda f,a:(round(mediana(v)) if len(v:=sal(f,a))>=10 else None)
    oc=collections.defaultdict(lambda:[0,0])
    for k,n in B:
        if act(k) and no(k,y): oc[k[4]][0 if adm(k) else 1]+=n
    grava("ocupacoes",[dict(ocupacao=CBO.get(c,"CBO "+c),admissoes=v[0],saldo=v[0]-v[1],salario=md(lambda k,c=c:act(k) and k[4]==c,y),salario_ant=md(lambda k,c=c:act(k) and k[4]==c,y-1)) for c,v in sorted(oc.items(),key=lambda t:-t[1][0]) if v[0]>=10 and (v[1]>=10 or v[1]==0)])
    pf=[]
    for dim,fn in(("Sexo",lambda k:{"1":"Homens","3":"Mulheres"}.get(k[7],"Não informado")),("Idade",lambda k:fx_idade(k[6])),("Escolaridade",lambda k:fx_instr(k[5]))):
        for grupo,w in(("turismo",True),("demais",False)):
            c=collections.Counter()
            for k,n in B:
                if adm(k) and no(k,y) and act(k)==w: c[fn(k)]+=n
            t=sum(c.values())
            for kk,v in c.items():
                if v>=10: pf.append(dict(dim=dim,classe=kk,grupo=grupo,pct=round(100*v/t)))
    grava("perfil",pf)
    grava("salarios",[dict(recorte=s,atual=md(lambda k,s=s:act(k) and segmento(k[2])==s,y),anterior=md(lambda k,s=s:act(k) and segmento(k[2])==s,y-1)) for s in SEGMENTOS if md(lambda k,s=s:act(k) and segmento(k[2])==s,y)]+[dict(recorte="Turismo (total)",atual=md(act,y),anterior=md(act,y-1)),dict(recorte="Demais setores de Bagé",atual=md(lambda k:not act(k),y),anterior=md(lambda k:not act(k),y-1))])
    meta(caged_ref=ult,caged_versao=VERSAO,caged_ate=f"{MESES[m-1]}/{y}",caged_ano=str(y),caged_ano_ant=str(y-1),caged_periodo=periodo(y,m)); print(ult,le("emprego_resumo"),le("emprego_comp"))
def main():
    os.makedirs(C,exist_ok=True); f=conecta(); falta=[]
    for a in range(INICIO//100,datetime.date.today().year+1):
        try: falta+=[x for x in sorted(q.split("/")[-1] for q in f.nlst(f"{RAIZ_FTP}/{a}")) if x.isdigit() and not os.path.exists(f"{C}/{x}.json")]
        except ftplib.error_perm: pass
    f.close(); print("a baixar:",len(falta),flush=True)
    with ThreadPoolExecutor(3) as ex: list(ex.map(divulgacao,falta))
    publica()
if __name__=="__main__": main()
