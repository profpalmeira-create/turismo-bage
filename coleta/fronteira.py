"""Demanda externa: chegadas internacionais pelo RS (MTur), dolar medio mensal (BCB) e passageiros nos aeroportos da regiao (Anac)."""
import collections,csv,io,json,re,subprocess
from comum import MESES,grava,le,meta,sem
def get(u,t=300): return subprocess.run(["curl","-sL","--retry","4","-m",str(t),u],capture_output=True).stdout
MN="JANEIRO FEVEREIRO MARCO ABRIL MAIO JUNHO JULHO AGOSTO SETEMBRO OUTUBRO NOVEMBRO DEZEMBRO".split()
def chegadas():
    T=collections.Counter(); ult={}
    for r in json.loads(get("https://dados.turismo.gov.br/api/3/action/package_show?id=chegada-de-turistas-internacionais"))["result"]["resources"]:
        m=re.search(r"20\d\d",r["name"])
        if r["format"].upper()!="CSV" or not m or int(m[0])<2023: continue
        b=get(r["url"]); t=b.decode("utf-8-sig") if b[:3]==b"\xef\xbb\xbf" else b.decode("latin1")
        L=list(csv.reader(io.StringIO(t),delimiter=";")); H=[sem(c) for c in L[0]]
        c=lambda *n:next(i for i,h in enumerate(H) if h in n)
        iv,iu,ip,im,iq=c("VIA_DE_ACESSO","VIA"),c("UF"),c("NOME_PAIS_CORRETO","PAIS"),c("MES"),c("CHEGADAS")
        for q in L[1:]:
            if len(q)>iq and sem(q[iu])=="RIO GRANDE DO SUL" and sem(q[iv])[:5] in("TERRE","FLUVI"):
                v=int(q[iq] or 0); a=int(m[0]); k=MN.index(sem(q[im]))+1; p=q[ip].strip(); p=p if p in("Argentina","Uruguai") else "Outros países"
                T[a,k,p]+=v
                if v: ult[a]=max(ult.get(a,0),k)
    a=max(ult); m=ult[a]
    if sum(v for (y,k,p),v in T.items() if y==a)<1000: raise SystemExit("chegadas suspeitas")
    grava("chegadas",[dict(mes=f"{y}-{k:02d}",**{n:T[y,k,p] for n,p in(("argentina","Argentina"),("uruguai","Uruguai"),("outros","Outros países"))}) for y in sorted(ult) for k in range(1,ult[y]+1)])
    s=lambda y,p=None:sum(v for (yy,k,pp),v in T.items() if yy==y and k<=m and (p is None or pp==p))
    v=sum(T[a,k,p] for k in(1,2) for p in("Argentina","Uruguai","Outros países"))
    grava("chegadas_resumo",[dict(total=s(a),total_ant=s(a-1),argentina=round(100*s(a,"Argentina")/s(a)),uruguai=round(100*s(a,"Uruguai")/s(a)),verao=round(100*v/s(a)))])
    meta(chegadas_periodo=f"jan a {MESES[m-1]}",chegadas_ano=str(a),chegadas_ano_ant=str(a-1)); print(le("chegadas_resumo"))
def dolar():
    d=json.loads(get("https://api.bcb.gov.br/dados/serie/bcdata.sgs.3698/dados?formato=json&dataInicial=01/01/2023"))
    grava("dolar",[dict(mes=f"{x['data'][6:]}-{x['data'][3:5]}",valor=round(float(x["valor"]),2)) for x in d]); print(d[-1])
def aeroportos():
    u="https://sistemas.anac.gov.br/dadosabertos/Voos%20e%20opera%C3%A7%C3%B5es%20a%C3%A9reas/Dados%20Estat%C3%ADsticos%20do%20Transporte%20A%C3%A9reo/Dados_Estatisticos.csv"
    h=subprocess.run(["curl","-sI",u],capture_output=True,text=True).stdout; mod=re.search(r"(?i)last-modified: \w+, \d+ (\w+ \d+)",h); mod=mod and mod[1]
    if mod and le("meta",{}).get("anac_base")==mod: print("Anac",mod,"ja processada"); return
    n=int(re.search(r"(?i)content-length: (\d+)",h)[1]); P=2**24; T=collections.Counter(); resto=b""; cab=None; ult=""
    for a in range(0,n,P):
        for _ in range(6):
            b=subprocess.run(["curl","-s","-m","240","-r",f"{a}-{min(a+P,n)-1}",u],capture_output=True).stdout
            if len(b)==min(P,n-a): break
        else: raise SystemExit("Anac: download incompleto")
        L=(resto+b).split(b"\n"); resto=L.pop()
        for l in L:
            if cab is None:
                if b"EMPRESA_SIGLA" in l: cab=[c.strip('"\r\ufeff') for c in l.decode("utf-8-sig","replace").split(";")]; I=[cab.index(c) for c in("ANO","MES","AEROPORTO_DE_DESTINO_SIGLA","GRUPO_DE_VOO","PASSAGEIROS_PAGOS")]
                continue
            q=l.split(b";"); d=q[I[2]].strip(b'"')
            ult=max(ult,q[I[0]].strip(b'"').decode()+q[I[1]].strip(b'"\r').decode().zfill(2))
            if d in(b"SBBG",b"SBUG") and q[I[3]].strip(b'"\r')==b"REGULAR": T[d.decode(),int(q[I[0]].strip(b'"'))]+=int(q[I[4]].strip(b'"\r') or 0)
    y=int(ult[:4])
    grava("aeroportos",[dict(ano=str(a),bage=T["SBBG",a],uruguaiana=T["SBUG",a]) for a in range(y-9,y+1)]); meta(anac_base=mod,anac_ate=f"{MESES[int(ult[4:])-1]}/{ult[:4]}"); print(le("aeroportos"))
erros=[]
for f in(chegadas,dolar,aeroportos):
    try: f()
    except (Exception,SystemExit) as e: erros.append(f"{f.__name__}: {e!r}")
if erros: raise SystemExit("; ".join(erros))
