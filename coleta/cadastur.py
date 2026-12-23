"""Cadastur (Ministerio do Turismo, dados.turismo.gov.br): cadastros do municipio por categoria e trimestre."""
import collections,csv,io,json,re,subprocess,time,unicodedata
from concurrent.futures import ThreadPoolExecutor
from comum import grava,meta
from regiao import M
ANO0=2023
CAT={"meios-de-hospedagem":"Meios de hospedagem","agencia-de-turismo":"Agências de turismo","prestadores-de-servicos-turisticos-guia-turismo_2":"Guias de turismo","restaurantes-cafeterias-e-bares":"Restaurantes, cafeterias e bares","transportadora-turistica":"Transportadoras turísticas","organizador-de-eventos":"Organizadores de eventos","locadora-de-veiculos":"Locadoras de veículos","prestador-de-servicos-de-infraestrutura-de-apoio-a-eventos":"Infraestrutura para eventos","prestador-especializado-em-segmentos-turisticos":"Segmentos turísticos especializados","casas-de-espetaculos-e-equipamentos-de-animacao-turistica":"Casas de espetáculos","centro-de-convencoes":"Centros de convenções","empreendimento-de-entretenimento-e-lazer-e-parques-aquaticos":"Entretenimento e lazer","acampamento-turistico":"Acampamentos turísticos","parque-tematico":"Parques temáticos","empreendimento-de-apoio-ao-turismo-nautico-ou-a-pesca-desportiva":"Turismo náutico e pesca"}
ORD={"primeiro":1,"segundo":2,"segunto":2,"terceiro":3,"quarto":4,"1":1,"2":2,"3":3,"4":4}
sem=lambda s:unicodedata.normalize("NFD",str(s)).encode("ascii","ignore").decode().upper().strip()
def get(u,t=180): return subprocess.run(["curl","-sL","--retry","3","-m",str(t),u],capture_output=True).stdout
def linhas(b):
    if b[:2]==b"PK" or b[:4]==b"\xd0\xcf\x11\xe0":
        from python_calamine import CalamineWorkbook
        w=CalamineWorkbook.from_filelike(io.BytesIO(b)); return [r for s in w.sheet_names for r in w.get_sheet_by_name(s).to_python()]
    t=b.decode("utf-8-sig","ignore") if b"\xc3" in b[:20000] else b.decode("latin1")
    return list(csv.reader(io.StringIO(t),delimiter=";" if t[:2000].count(";")>t[:2000].count(",") else ","))
NOMES={}
for *_,n,g in M:
    NOMES[sem(n).replace("'","")]=n
limpa=lambda c:sem(c).replace("'","").replace("SANT ANA","SANTANA")
def um(a):
    ds,cat,nome,url=a; m=re.search(r"(primeiro|segun[dt]o|terceiro|quarto|[1-4])\D*?(20\d\d)",nome.lower())
    per=f"{m.group(2)}-T{ORD[m.group(1)]}"; ls=linhas(get(url))
    ih=next((i for i,r in enumerate(ls[:15]) if any("MUNIC" in sem(c) for c in r)),None)
    if ih is None: return dict(periodo=per,categoria=cat,erro=f"sem coluna municipio, {len(ls)} linhas")
    H=[sem(c) for c in ls[ih]]; im=next(i for i,c in enumerate(H) if "MUNIC" in c)
    iu=next((i for i,c in enumerate(H) if c=="UF" or c.startswith("UF")),None)
    RS=("RS","RIO GRANDE DO SUL")
    # alguns arquivos do MTur trazem o cabecalho deslocado em relacao aos dados; por isso aceita tambem o par vizinho UF, municipio
    def cidade(r):
        c=[limpa(x) for x in r]
        for j in range(min(len(c)-1,12)):
            if c[j] in RS and c[j+1] in NOMES: return NOMES[c[j+1]]
        if len(c)>im and c[im] in NOMES and (iu is None or c[iu] in RS): return NOMES[c[im]]
    il=next((i for i,c in enumerate(H) if re.search(r"^LEITOS",c) and "ACESS" not in c),None)
    n=collections.Counter(); lt=collections.Counter()
    for r in ls[ih+1:]:
        m=cidade(r)
        if m:
            n[m]+=1
            if il is not None and str(r[il]).replace(".","",1).isdigit(): lt[m]+=int(float(r[il]))
    d=dict(periodo=per,categoria=cat,n=n["Bagé"],leitos=lt["Bagé"],cidades=dict(n),leitos_cid=dict(lt))
    return d
tar=[]
for ds,cat in CAT.items():
    for r in json.loads(get("https://dados.turismo.gov.br/api/3/action/package_show?id="+ds))["result"]["resources"]:
        m=re.search(r"(20\d\d)",r["name"])
        if m and int(m.group(1))>=ANO0 and "rimestre" in r["name"].lower() and r["format"].upper() in("XLS","XLSX","CSV"): tar.append((ds,cat,r["name"],r["url"]))
print(len(tar),"arquivos")
def s(a):
    for t in range(5):   # o servidor do MTur as vezes devolve arquivo vazio ou cortado
        try:
            d=um(a)
            if "erro" not in d: return d
            erro=d["erro"]
        except Exception as e: erro=repr(e)[:100]
        time.sleep(4*(t+1))
    return dict(periodo=a[2],categoria=a[1],erro=erro)
with ThreadPoolExecutor(6) as ex: R=list(ex.map(s,tar))
C=[r for r in R if "n" in r]
print("erros:",[r for r in R if "erro" in r])
falhas=[r for r in R if "erro" in r]
if falhas: raise SystemExit(f"{len(falhas)} arquivo(s) nao lidos: nada foi publicado, o site mantem o trimestre anterior")
ult=max(r["periodo"] for r in C); u=[r for r in C if r["periodo"]==ult]
if len(u)<8 or sum(r["n"] for r in u)<40: raise SystemExit(f"{ult} incompleto: nada foi publicado")
ant=f"{int(ult[:4])-1}{ult[4:]}"
g=lambda c,p:next((r["n"] for r in C if r["categoria"]==c and r["periodo"]==p),None)
grava("cadastur",sorted([dict(categoria=c,antes=g(c,ant),agora=g(c,ult)) for c in CAT.values() if g(c,ant) or g(c,ult)],key=lambda d:-(d["agora"] or 0)))
grava("leitos",sorted([dict(periodo=r["periodo"],meios=r["n"],leitos=r["leitos"]) for r in C if r["categoria"]=="Meios de hospedagem" and "leitos" in r],key=lambda r:r["periodo"]))
tri=lambda p:f"{p[6]}º tri/{p[:4]}"
por={c:{r["categoria"]:r["cidades"].get(c,0) for r in u} for c in NOMES.values()}
lc=next((r["leitos_cid"] for r in u if r["categoria"]=="Meios de hospedagem"),{})
grava("regiao_cadastur",[dict(municipio=c,total=sum(v.values()),hospedagem=v.get("Meios de hospedagem",0),guias=v.get("Guias de turismo",0),agencias=v.get("Agências de turismo",0),restaurantes=v.get("Restaurantes, cafeterias e bares",0),leitos=lc.get(c,0)) for c,v in por.items()])
meta(cadastur_agora=tri(ult),cadastur_antes=tri(ant)); print(ult,sum(r["n"] for r in u))
