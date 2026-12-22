"""Cadastur (Ministerio do Turismo, dados.turismo.gov.br): cadastros do municipio por categoria e trimestre."""
import collections,csv,io,json,re,subprocess,unicodedata
from concurrent.futures import ThreadPoolExecutor
from comum import grava,meta
MUN="BAGE"; ANO0=2023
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
def um(a):
    ds,cat,nome,url=a; m=re.search(r"(primeiro|segun[dt]o|terceiro|quarto|[1-4])\D*?(20\d\d)",nome.lower())
    per=f"{m.group(2)}-T{ORD[m.group(1)]}"; ls=linhas(get(url))
    ih=next((i for i,r in enumerate(ls[:15]) if any("MUNIC" in sem(c) for c in r)),None)
    if ih is None: return dict(periodo=per,categoria=cat,erro=f"sem coluna municipio, {len(ls)} linhas")
    H=[sem(c) for c in ls[ih]]; im=next(i for i,c in enumerate(H) if "MUNIC" in c)
    iu=next((i for i,c in enumerate(H) if c=="UF" or c.startswith("UF")),None)
    RS=("RS","RIO GRANDE DO SUL")
    # alguns arquivos do MTur trazem o cabecalho deslocado em relacao aos dados; por isso aceita tambem o par vizinho UF, municipio
    def do_mun(r):
        c=[sem(x) for x in r]
        return any(c[j] in RS and c[j+1]==MUN for j in range(min(len(c)-1,12))) or (len(c)>im and c[im]==MUN and (iu is None or c[iu] in RS))
    sel=[r for r in ls[ih+1:] if do_mun(r)]
    d=dict(periodo=per,categoria=cat,n=len(sel),total_brasil=len(ls)-ih-1)
    for k,p in(("uh",r"UNIDADES HABIT|^UH"),("leitos",r"LEITOS")):
        i=next((i for i,c in enumerate(H) if re.search(p,c) and "ACESS" not in c),None)
        if i is not None:
            d[k]=sum(int(float(r[i])) for r in sel if str(r[i]).replace(".","",1).isdigit())
    return d
tar=[]
for ds,cat in CAT.items():
    for r in json.loads(get("https://dados.turismo.gov.br/api/3/action/package_show?id="+ds))["result"]["resources"]:
        m=re.search(r"(20\d\d)",r["name"])
        if m and int(m.group(1))>=ANO0 and "rimestre" in r["name"].lower() and r["format"].upper() in("XLS","XLSX","CSV"): tar.append((ds,cat,r["name"],r["url"]))
print(len(tar),"arquivos")
def s(a):
    try: return um(a)
    except Exception as e: return dict(periodo=a[2],categoria=a[1],erro=repr(e)[:100])
with ThreadPoolExecutor(6) as ex: R=list(ex.map(s,tar))
C=[r for r in R if "n" in r]
print("erros:",[r for r in R if "erro" in r])
ult=max(r["periodo"] for r in C); u=[r for r in C if r["periodo"]==ult]
if len(u)<8 or sum(r["n"] for r in u)<40: raise SystemExit(f"{ult} incompleto: nada foi publicado")
ant=f"{int(ult[:4])-1}{ult[4:]}"
g=lambda c,p:next((r["n"] for r in C if r["categoria"]==c and r["periodo"]==p),None)
grava("cadastur",sorted([dict(categoria=c,antes=g(c,ant),agora=g(c,ult)) for c in CAT.values() if g(c,ant) or g(c,ult)],key=lambda d:-(d["agora"] or 0)))
grava("leitos",sorted([dict(periodo=r["periodo"],meios=r["n"],leitos=r["leitos"]) for r in C if r["categoria"]=="Meios de hospedagem" and "leitos" in r],key=lambda r:r["periodo"]))
tri=lambda p:f"{p[6]}º tri/{p[:4]}"
meta(cadastur_agora=tri(ult),cadastur_antes=tri(ant)); print(ult,sum(r["n"] for r in u))
