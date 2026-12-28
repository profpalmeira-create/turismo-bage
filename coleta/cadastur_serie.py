"""Cadastur (Ministerio do Turismo): serie trimestral de Bage desde 2019, por categoria, e meios de hospedagem por tipo.
So totais sao gravados. Arquivo ja lido nao e baixado de novo, salvo se o Ministerio o substituir (data de alteracao no portal).
Trimestre sem arquivo fica nulo, nunca zero. Arquivo identico ao do trimestre anterior e marcado como repetido na origem."""
import collections,csv,hashlib,io,json,re,subprocess,time
from concurrent.futures import ThreadPoolExecutor
from comum import grava,le,sem
CAT={"meios-de-hospedagem":"Meios de hospedagem","agencia-de-turismo":"Agências de turismo","prestadores-de-servicos-turisticos-guia-turismo_2":"Guias de turismo","restaurantes-cafeterias-e-bares":"Restaurantes, cafeterias e bares","transportadora-turistica":"Transportadoras turísticas","organizador-de-eventos":"Organizadores de eventos","locadora-de-veiculos":"Locadoras de veículos","prestador-de-servicos-de-infraestrutura-de-apoio-a-eventos":"Infraestrutura para eventos","prestador-especializado-em-segmentos-turisticos":"Segmentos turísticos especializados","casas-de-espetaculos-e-equipamentos-de-animacao-turistica":"Casas de espetáculos","centro-de-convencoes":"Centros de convenções","empreendimento-de-entretenimento-e-lazer-e-parques-aquaticos":"Entretenimento e lazer","acampamento-turistico":"Acampamentos turísticos","parque-tematico":"Parques temáticos","empreendimento-de-apoio-ao-turismo-nautico-ou-a-pesca-desportiva":"Turismo náutico e pesca"}
HOSP="Meios de hospedagem"; ANO0=2019; VERSAO=1; MINIMO=3   # capacidade por tipo so com 3 ou mais estabelecimentos no grupo
ORD={"primeiro":1,"segundo":2,"segunto":2,"terceiro":3,"quarto":4,"1":1,"2":2,"3":3,"4":4}
UF=("RS","RIO GRANDE DO SUL")
def get(u,t=180): return subprocess.run(["curl","-sSL","--fail","--retry","3","-m",str(t),u],capture_output=True).stdout
def trimestre(nome):
    m=re.search(r"(primeiro|segun[dt]o|terceiro|quarto|[1-4])\D*?(20\d\d)",nome.lower())
    return f"{m[2]}-T{ORD[m[1]]}" if m and "rimestre" in nome.lower() else None
def linhas(b):
    if b[:2]==b"PK" or b[:4]==b"\xd0\xcf\x11\xe0":
        from python_calamine import CalamineWorkbook
        w=CalamineWorkbook.from_filelike(io.BytesIO(b)); return [r for s in w.sheet_names for r in w.get_sheet_by_name(s).to_python()]
    try: t=b.decode("utf-8-sig")
    except UnicodeDecodeError: t=b.decode("cp1252","replace")
    return list(csv.reader(io.StringIO(t),delimiter=";" if t[:2000].count(";")>t[:2000].count(",") else ","))
def inteiro(v):
    v=str(v).strip(); return int(float(v)) if v.replace(".","",1).isdigit() else 0
def conta(ls,cidade="BAGE",hospedagem=False):
    """cadastros da cidade no arquivo; na hospedagem, tambem o total por tipo: [meios, unidades, leitos, leitos acessiveis]"""
    # ate 2021 a coluna do municipio chamava-se Localidade
    ih=next((i for i,r in enumerate(ls[:15]) if any(re.match("MUNIC|LOCALIDADE",sem(c)) for c in r)),None)
    if ih is None or len(ls)<ih+2: raise ValueError(f"arquivo sem coluna de municipio ou vazio ({len(ls)} linhas)")
    H=[sem(c) for c in ls[ih]]; im=next(i for i,c in enumerate(H) if re.match("MUNIC|LOCALIDADE",c))
    col=lambda p:next((i for i,c in enumerate(H) if re.search(p,c)),None)
    ct,cu,cl,ca=(col("^TIPO DE HOSP"),col("^(UNIDADES? HABIT|UH$)"),col("^(TOTAL DE )?LEITOS$"),col("^LEITOS ACESS")) if hospedagem else (None,)*4
    if hospedagem and None in(ct,cu,cl): raise ValueError(f"faltam colunas de hospedagem: {H}")
    n=0; T=collections.defaultdict(lambda:[0,0,0,0])
    for r in ls[ih+1:]:
        c=[sem(x) for x in r]; j=next((j for j in range(len(c)-1) if c[j] in UF and c[j+1]==cidade),None)
        if j is None: continue
        n+=1
        if hospedagem:
            d=j+1-im   # alguns arquivos trazem os dados deslocados em relacao ao cabecalho
            v=lambda i:r[i+d] if i is not None and 0<=i+d<len(r) else ""
            t=T[str(v(ct)).strip() or "Não informado"]; t[0]+=1; t[1]+=inteiro(v(cu)); t[2]+=inteiro(v(cl)); t[3]+=inteiro(v(ca))
    return n,dict(T)
def capacidade(T):
    """capacidade por tipo; tipos com menos de MINIMO estabelecimentos vao juntos, e nada sai se o grupo ainda for pequeno"""
    soma=lambda v:[sum(x) for x in zip(*v)] if v else [0,0,0,0]
    g={k:v for k,v in T.items() if v[0]>=MINIMO}; resto=[v for k,v in T.items() if v[0]<MINIMO]
    if resto:
        r=soma(resto)
        if r[0]<MINIMO: return None
        g["Demais tipos"]=r
    return [dict(tipo=k,meios=v[0],unidades=v[1],leitos=v[2],acessiveis=v[3]) for k,v in g.items()]
def resume(T):
    """o que pode ser gravado de um trimestre: quantos ha de cada tipo, os totais e a capacidade ja agrupada"""
    return dict(tipos={k:v[0] for k,v in T.items()},unidades=sum(v[1] for v in T.values()),leitos=sum(v[2] for v in T.values()),capacidade=capacidade(T))
def monta(F):
    """F: {categoria: {periodo: registro}} -> estrutura publicada"""
    P=sorted({p for d in F.values() for p in d}); a0,af=P[0],P[-1]
    P=[f"{a}-T{t}" for a in range(int(a0[:4]),int(af[:4])+1) for t in(1,2,3,4) if a0<=f"{a}-T{t}"<=af]
    cat={c:[F.get(c,{}).get(p,{}).get("n") for p in P] for c in CAT.values()}
    rep={}
    for c,d in F.items():
        q=[p for a,p in zip(P,P[1:]) if a in d and p in d and d[a]["sha"]==d[p]["sha"]]
        if q: rep[c]=q
    hosp=[]
    for p in P:
        r=F.get(HOSP,{}).get(p)
        if r:
            hosp.append(dict(periodo=p,tipos=r["tipos"],meios=r["n"],unidades=r["unidades"],leitos=r["leitos"]))
        else: hosp.append(dict(periodo=p,tipos=None,meios=None,unidades=None,leitos=None))
    u=F.get(HOSP,{}).get(af) or {}
    return dict(versao=VERSAO,municipio="Bagé",periodos=P,categorias={c:v for c,v in cat.items() if any(v)},sem_registro=[c for c,v in cat.items() if not any(v)],ausentes={c:q for c,v in cat.items() if (q:=[p for p,x in zip(P,v) if x is None])},repetidos=rep,hospedagem=hosp,capacidade=u.get("capacidade"),publicado_em=(u.get("marca") or "|").split("|")[1][:10] or None)
def recursos():
    R=collections.defaultdict(list)
    for ds,c in CAT.items():
        for t in range(4):
            try: L=json.loads(get("https://dados.turismo.gov.br/api/3/action/package_show?id="+ds))["result"]["resources"]; break
            except (ValueError,KeyError): time.sleep(4*(t+1))
        else: raise SystemExit(f"{c}: catalogo do Ministerio sem resposta valida; a serie anterior foi mantida")
        for r in L:
            p=trimestre(r["name"])
            if p and int(p[:4])>=ANO0 and r["format"].upper() in("XLS","XLSX","CSV"): R[c,p].append(r)
    return R
def main():
    C=le("cadastur_arquivos") or {}; C=C.get("arquivos",{}) if C.get("versao")==VERSAO else {}
    tarefas=[]; N={}
    for (c,p),L in recursos().items():
        if len(L)>1: print(f"{c} {p}: {len(L)} arquivos no portal; usado o mais recente")
        r=max(L,key=lambda r:(r.get("last_modified") or r.get("created") or "")); k=f"{c}|{p}"; marca=f"{r['id']}|{r.get('last_modified') or r.get('created')}"
        if C.get(k,{}).get("marca")==marca: N[k]=C[k]
        else: tarefas.append((k,c,r["url"],marca))
    def um(a):
        k,c,u,marca=a
        for t in range(5):   # o servidor as vezes devolve arquivo vazio ou cortado
            try:
                b=get(u); n,T=conta(linhas(b),hospedagem=c==HOSP); d=dict(marca=marca,sha=hashlib.sha256(b).hexdigest()[:16],n=n)
                if c==HOSP: d.update(resume(T))
                return k,d
            except Exception as e: erro=repr(e)[:160]; time.sleep(3*(t+1))
        return k,erro
    with ThreadPoolExecutor(6) as ex: R=list(ex.map(um,tarefas))
    falhas=[r for r in R if isinstance(r[1],str)]
    if falhas: raise SystemExit(f"{len(falhas)} arquivo(s) nao lidos, a serie anterior foi mantida: {falhas[:5]}")
    N.update(R); F=collections.defaultdict(dict)
    for k,d in N.items(): c,p=k.split("|"); F[c][p]=d
    S=monta(F)
    if S["periodos"][-1] not in F[HOSP]: raise SystemExit("ultimo trimestre sem hospedagem: a serie anterior foi mantida")
    grava("cadastur_arquivos",dict(versao=VERSAO,arquivos=dict(sorted(N.items())))); grava("cadastur_serie",S)
    print(len(tarefas),"arquivos lidos;",S["periodos"][0],"a",S["periodos"][-1],"| ausentes:",S["ausentes"],"| repetidos:",S["repetidos"])
if __name__=="__main__": main()
