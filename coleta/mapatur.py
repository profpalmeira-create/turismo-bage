"""Mapa do Turismo Brasileiro (Ministerio do Turismo): categoria, notas e respostas declaradas dos municipios do recorte.
Usa os relatorios publicos em planilha que a propria pagina do Mapa oferece. As estimativas de visitantes nao sao usadas:
as internacionais repetem os valores de 2019 e as nacionais mudaram de escala sem explicacao."""
import datetime,re,statistics,subprocess,time
from python_calamine import CalamineWorkbook
import io
from comum import grava,meta,sem
from regiao import ADESAO,APATUR,IBGE
B="https://sistema.mapa.turismo.gov.br/geolocalizacao/api/public/relatorio/"
CAT={"MUNICIPIO TURISTICO":"Município turístico","MUNICIPIO COM OFERTA TURISTICA COMPLEMENTAR":"Município com oferta turística complementar","MUNICIPIO DE APOIO AO TURISMO":"Município de apoio ao turismo"}
# classe na categorizacao de 2019 (dados.turismo.gov.br); quem nao aparece estava fora do Mapa
C19={"Bagé":"B","Aceguá":"D","Candiota":"D","Dom Pedrito":"D","Lavras do Sul":"D","Caçapava do Sul":"C","Pinheiro Machado":"D","Sant'Ana do Livramento":"B","Rosário do Sul":"C","Quaraí":"D","São Gabriel":"B","Alegrete":"C","Manoel Viana":"D","Barra do Quaraí":"E","Uruguaiana":"B","Itaqui":"D","São Borja":"C","Jaguarão":"C","Santa Margarida do Sul":"E","Piratini":"D"}
def planilha(u):
    for i in range(4):
        b=subprocess.run(["curl","-sL","-m","240",B+u],capture_output=True).stdout
        if b[:4]==b"\xd0\xcf\x11\xe0" or b[:2]==b"PK":
            w=CalamineWorkbook.from_filelike(io.BytesIO(b)); return w.get_sheet_by_index(0).to_python()
        time.sleep(8*(i+1))
    raise SystemExit("Mapa do Turismo sem resposta: "+u)
def tabela(ls):
    i=next(i for i,r in enumerate(ls[:12]) if any(sem(c)=="MUNICIPIO" for c in r)); return [str(c).strip() for c in ls[i]],ls[i+1:]
MES="JAN FEV MAR ABR MAI JUN JUL AGO SET OUT NOV DEZ".split()
def meses(t):
    """'mar-novembro' -> [3..11]; 'Fevereiro; Abril' -> [2,4]; vazio quando o texto nao cita meses"""
    s=sem(t); a=[(m.start(),m.end(),MES.index(m.group(1))+1) for m in re.finditer(r"\b("+"|".join(MES)+r")[A-Z]*",s)]; o=set()
    for k,(i,f,m) in enumerate(a):
        o.add(m)
        if k+1<len(a) and re.fullmatch(r"[\s.]*(-|A|ATE)\s*",s[f:a[k+1][0]]):
            x=m
            while x!=a[k+1][2]: x=x%12+1; o.add(x)
    return sorted(o)
def inteiro(v):
    m=re.match(r"\s*(\d[\d.]*)",str(v)); return int(float(v)) if isinstance(v,float) else int(m.group(1).replace(".","")) if m else None
if __name__=="__main__":
    H,L=tabela(planilha("relatorio-categorizacao-simplificado-xls?nuRegiao=4&sgUf=RS"))
    ic,ib,ir=H.index("Categoria"),H.index("Código IBGE"),H.index("Região Turística"); DM=H[ic+1:ic+11]
    L=[r for r in L if re.fullmatch(r"43\d{5}(\.0)?",str(r[ib]).strip())]
    assert len(L)>=150 and len(DM)==10 and DM[0]=="Governança",(len(L),DM)
    num=lambda v:float(str(v).replace(",",".")) if str(v).strip() not in("","-") else 0.0
    col=[[num(r[ic+1+j]) for r in L] for j in range(10)]; M={}
    for k,r in enumerate(L):
        n=IBGE.get(str(r[ib]).strip()[:7])
        if n: M[n]=dict(regiao=str(r[ir]).strip(),categoria=CAT[sem(r[ic])],notas=[round(col[j][k],2) for j in range(10)],pos=[sum(v>col[j][k] for v in col[j])+1 for j in range(10)])
    H2,L2=tabela(planilha("relatorio-atividade-turistica-xls/RS")); im=[sem(c) for c in H2].index("MUNICIPIO")
    acha=lambda t:next(i for i,c in enumerate(H2) if sem(c).startswith(sem(t)))
    C=dict(hospedagens="Nº de hospedagem",leitos="Nº de Leitos",fluxo="Qual o período de maior fluxo turístico",plano="O Município possui Plano Municipal de Turismo",inventario="O municipio possui Inventário Turístico",fungetur="O município possui acesso ao crédito do Fundo Geral")
    C={k:acha(v) for k,v in C.items()}; chave=lambda s:sem(s).replace("'","").replace("`",""); K={chave(n):n for n in IBGE.values()}
    for r in L2:
        n=K.get(chave(r[im]))
        if n in M:
            d={k:r[i] for k,i in C.items()}
            M[n].update(hospedagens=inteiro(d["hospedagens"]),leitos=inteiro(d["leitos"]),meses=meses(d["fluxo"]),**{k:str(d[k]).strip() or None for k in("plano","inventario","fungetur")})
    grava("mapatur",dict(dimensoes=DM,mediana=[round(statistics.median(c),2) for c in col],municipios_rs=len(L),
        cidades=[dict(municipio=n,no_mapa=n in M,classe2019=C19.get(n),igr="sim" if n in APATUR else "adesão" if n in ADESAO else "",**M.get(n,{})) for n in IBGE.values()]))
    meta(mapatur_data=datetime.date.today().strftime("%d/%m/%Y")); print(len(L),"municipios do RS;",len(M),"do recorte no Mapa")
