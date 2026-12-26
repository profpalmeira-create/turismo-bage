"""Publicacoes sem calendario fixo da Secretaria da Agricultura do RS; rodar a mao quando sair edicao nova.
Uso: python coleta/setor_fixo.py PASTA   (PASTA recebe os arquivos baixados). Precisa do pdftotext."""
import collections,csv,html,json,os,re,subprocess,sys,urllib.request
from comum import grava,sem
G="https://www.agricultura.rs.gov.br"; P=sys.argv[1]; os.makedirs(P,exist_ok=True)
FON=dict(cadastro=G+"/upload/arquivos/202208/25095747-circular-tecnica-13-cadastro-olivicola-2022-final.pdf",uva=G+"/upload/arquivos/202410/02093259-sisdevin-dados-brutos-producao-uvas-2004-a-2024.csv",
 pagina=G+"/pro-oliva",safras=G+"/upload/arquivos/202608/05090743-safras-2023-2024-2025-2026.pdf",evolucao=G+"/upload/arquivos/202508/18121051-evolucao-producao-azeites-2010-2024-congreso-uy.pdf",
 rag=G+"/upload/arquivos/202609/01100156-rag-2026-vf.pdf",resumo=G+"/upload/arquivos/202409/23095936-sisdevin-2024-safra-da-uva-e-producao-vitivinicola-resumo.pdf",ibraoliva="https://www.agroeffective.com.br/post/produ%C3%A7%C3%A3o-brasileira-de-azeite-de-oliva-bate-recorde-e-chega-a-1-434-milh%C3%A3o-de-litros")
def arq(k,n):
    f=os.path.join(P,n)
    if not os.path.exists(f): subprocess.run(["curl","-sL","-m","300",FON[k],"-o",f],check=True)
    return f
ch=lambda s:sem(s).replace("-"," ").replace("'","")
J=json.load(urllib.request.urlopen("https://servicodados.ibge.gov.br/api/v1/localidades/estados/43/municipios")); NOME={str(m["id"]):m["nome"] for m in J}; COD={ch(n):c for c,n in NOME.items()}
AL={"INDEPENDECIA":"INDEPENDENCIA","NOVA ROMA":"NOVA ROMA DO SUL","WESTPHALIA":"WESTFALIA","MORRINHOS":"MORRINHOS DO SUL","GUAIBA":"GUAIBA","LIVRAMENTO":"SANTANA DO LIVRAMENTO"}
cod=lambda n:COD.get(AL.get(ch(n),ch(n)))
assert len(NOME)==497
grava("rs_municipios",NOME)
# mapa: so o maior poligono de cada municipio
m=json.load(urllib.request.urlopen("https://servicodados.ibge.gov.br/api/v3/malhas/estados/43?formato=application/vnd.geo%2Bjson&qualidade=minima&intrarregiao=municipio")); F=[]
for f in m["features"]:
    g=f["geometry"]; ps=[g["coordinates"]] if g["type"]=="Polygon" else g["coordinates"]; F.append(dict(c=f["properties"]["codarea"],p=[[round(x,3),round(y,3)] for x,y in max(ps,key=lambda p:len(p[0]))[0]]))
assert len({f["c"] for f in F}&set(NOME))==497; F=[f for f in F if f["c"] in NOME]
grava("rs_mapa",F)
# Cadastro Olivicola 2022, anexo 1
t=subprocess.run(["pdftotext","-layout",arq("cadastro","cad22.pdf"),"-"],capture_output=True,text=True).stdout; t=t[t.rindex("Aceguá    "):].replace("Santo Antonio da\nPatrulha","Santo Antonio da Patrulha"); C={}
for l in t.split("\n"):
    x=re.match(r"^(.+?)\s{2,}((?:\w+ )*Rio-Grandense|Metropolitana de Porto Alegre)\s+([\d.,]+)\s+(\d+)\s*$",l) or re.match(r"^(Santo Antonio da Patrulha)\s+(Metro\D+?)\s+([\d.,]+)\s+(\d+)",l)
    if x: c=cod(x[1]); assert c and c not in C,x[1]; C[c]=dict(ha=float(x[3].replace(".","").replace(",",".")),prod=int(x[4]))
assert len(C)==110 and sum(v["prod"] for v in C.values())==321 and round(sum(v["ha"] for v in C.values()))==5986   # totais publicados
# marcas e olivais abertos a visitacao, pagina do Pro-Oliva (sem telefones)
h=open(arq("pagina","pro-oliva.html"),encoding="utf-8",errors="ignore").read(); tx=lambda s:re.sub(r"\s+"," ",html.unescape(re.sub("<[^>]+>"," ",s))).strip()
MA=[];VI=[]
for tb in re.findall(r"<table.*?</table>",h,re.S):
    rs=[[tx(c) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>",r,re.S)] for r in re.findall(r"<tr.*?</tr>",tb,re.S)]; k=[ch(c) for c in rs[0]] if rs else []
    if k[:2]==["MARCA","MUNICIPIO"]: MA=[r for r in rs[1:] if len(r)>1 and r[0]]
    if k and k[0].startswith("OLIVAL"): VI=[r[:2] for r in rs[1:] if len(r)>1 and r[0]]
mc=collections.Counter(); semm=[]
for n,mu,*_ in MA:
    for x in mu.split("/"):
        c=cod(x.strip())
        if c: mc[c]+=1
        else: semm.append((n,x))
print(len(MA),"marcas; sem municipio reconhecido:",semm); VIS=[dict(nome=re.sub(r' (D[aeo]s?) ',lambda m:' '+m[1].lower()+' ',n.title()),c=cod(mu)) for n,mu in VI]; assert len(MA)>70 and len(VIS)>15 and all(v["c"] for v in VIS)
ROTA="Bagé, Barra do Ribeiro, Cachoeira do Sul, Caçapava do Sul, Camaquã, Candiota, Canguçu, Dom Feliciano, Dom Pedrito, Encruzilhada do Sul, Formigueiro, Guaíba, Hulha Negra, Pantano Grande, Pinheiro Machado, Piratini, Restinga Sêca, Rosário do Sul, Santa Margarida do Sul, Santana do Livramento, São Gabriel, São João do Polesine, São Sepé, Sentinela do Sul, Viamão, Vila Nova do Sul".split(", ")
assert all(cod(r) for r in ROTA)
grava("azeite_setor",dict(fontes=FON,cadastro=C,marcas=dict(mc),n_marcas=len(MA),visita=VIS,rota=[cod(r) for r in ROTA],
 litros=[["2010",800],["2011",6300],["2012",23500],["2013",7000],["2014",32989],["2015",11141],["2016",32000],["2017",57873],["2018",58000],["2019",198000],["2020",48000],["2021",202000],["2022",448500],["2023",580228],["2024",193150],["2025",190345],["2026",1170000]],
 area=[["2006",80],["2010",290],["2012",787],["2014",1400],["2015",1970],["2016",2600],["2017",3464],["2018",4300],["2019",5000],["2020",5500],["2021",5986],["2022",6100],["2023",6200],["2026",6400]],
 estrutura=[["Produtores","145","321","cerca de 390"],["Municípios com olivais","56","110",None],["Fábricas de azeite (lagares)","8","17","31"],["Marcas","17","70",None],["Área plantada, ha","3.465","5.986","6.400"]]))
# uva processada por municipio da vinicola; o arquivo oficial veio com as virgulas trocadas por aspas e e remontado aqui
U=collections.defaultdict(lambda:collections.defaultdict(lambda:[0,0])); nf=set()
f1=lambda x:float(x.replace(".","").replace(",",".")) if x.strip() else 0
for r in csv.reader(open(arq("uva","uvas.csv"),encoding="latin1"),delimiter=";"):
    f=(",".join(r) if len(r)<9 else ";".join(r)).rstrip(",").split(";")
    if not f[0].isdigit(): continue
    assert len(f)==10; c=cod(f[2])
    if not c: nf.add(f[2]); continue
    U[c][f[1][6:10]][f[4]=="Uva Vinífera"]+=f1(f[8])
print("uva, nao reconhecidos:",nf)
grava("uva_municipio",dict(ano="2024",kg={c:{a:[round(v[0]),round(v[1])] for a,v in sorted(d.items()) if a>="2015"} for c,d in U.items() if any(a>="2015" for a in d)},
 resumo=[["2019",543698390,70580814],["2020",433213775,69278381],["2021",638329173,96140553],["2022",587232247,96533975],["2023",565243922,99738086],["2024",426765199,58799277]],
 produtos=[["Mosto",235.69],["Vinho de mesa",187.15],["Suco de uva",89.36],["Vinho fino",43.53],["Outros vinhos",4.10],["Outros produtos",2.30],["Espumante",0.44]]))
