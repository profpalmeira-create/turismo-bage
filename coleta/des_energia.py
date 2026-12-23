"""Usinas por municipio (Siga, Aneel). Usina em mais de um municipio tem a potencia dividida em partes iguais entre eles."""
import collections,csv,io,re
from comum import grava
from des_regiao import TODOS,abre,js
N={**{n:n for n in TODOS},"Santana do Livramento":"Sant'Ana do Livramento"}
T={"EOL":"Eólica","UFV":"Solar","UTE":"Térmica","PCH":"Hídrica","CGH":"Hídrica","UHE":"Hídrica"}
R=js("https://dadosabertos.aneel.gov.br/api/3/action/package_show?id=siga-sistema-de-informacoes-de-geracao-da-aneel")["result"]["resources"]
t=abre(next(r["url"] for r in R if r["url"].endswith("geracao.csv")),limite=300)
try: t=t.decode("utf-8-sig")
except UnicodeDecodeError: t=t.decode("latin1")
S=collections.defaultdict(lambda:collections.defaultdict(float)); rs=collections.Counter(); us=[]; data=""
for r in csv.DictReader(io.StringIO(t),delimiter=";"):
    if "- RS" not in r["DscMuninicpios"]: continue
    data=r["DatGeracaoConjuntoDados"]; mw=float(r["MdaPotenciaOutorgadaKw"].replace(".","").replace(",","."))/1000; op=r["DscFaseUsina"].startswith("Opera"); f="Carvão" if "mineral" in r["DscFonteCombustivel"].lower() else ("Gás e óleo" if r["DscOrigemCombustivel"].startswith("F") else "Biomassa") if r["SigTipoGeracao"]=="UTE" else T.get(r["SigTipoGeracao"],"Outras")
    mu=[x.rsplit(" - ",1)[0].strip() for x in r["DscMuninicpios"].split(",")]; rs["op" if op else "fut"]+=mw*sum(x.strip().endswith("RS") for x in r["DscMuninicpios"].split(","))/len(mu)
    for x in mu:
        if x in N: S[N[x]][("op|" if op else "fut|")+f]+=mw/len(mu); 
    if any(x in N for x in mu) and mw>=30: us.append(dict(nome=r["NomEmpreendimento"],mw=round(mw,1),fonte=f,fase=r["DscFaseUsina"],municipios=[N.get(x,x) for x in mu]))
if len(S)<8: raise SystemExit("coleta suspeita")
grava("des_energia",dict(data="/".join(reversed(data.split("-"))),linhas={m:{k:round(v,2) for k,v in d.items()} for m,d in S.items()},rs={k:round(v,1) for k,v in rs.items()},usinas=sorted(us,key=lambda u:-u["mw"])))
print(data,len(S),dict(rs),{m:dict(d) for m,d in S.items() if m in("Candiota","Bagé","Sant'Ana do Livramento")},len(us))
