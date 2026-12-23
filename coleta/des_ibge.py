"""IBGE para o painel de desenvolvimento: PIB e setores (5938), populacao (6579), Censo 2022, CEMPRE (9509/1685),
lavouras (5457), rebanhos (3939), leite e la (74) e silvicultura (291)."""
import collections,datetime
from comum import grava
from des_regiao import COD,TODOS,js
CS=",".join(COD)
def q(u):
    r=js("https://apisidra.ibge.gov.br/values/"+u.replace(" ","%20")); h=r[0]; return r[1:]
def num(v):
    try: return float(v)
    except ValueError: return 0.0 if v=="-" else None      # "-" e zero; "..", "..." e "X" sao dado ausente ou sigiloso
def dim(r,nome):  # chave da dimensao pelo rotulo do cabecalho
    return next(k for k,v in r.items() if v==nome)
def cubo(t,loc,resto):
    r=js(f"https://apisidra.ibge.gov.br/values/t/{t}/{loc}/{resto}".replace(" ","%20")); h=r[0]
    kv=next(k for k,v in h.items() if v=="Variável (Código)"); ka=next(k for k,v in h.items() if v=="Ano (Código)")
    kc=[k for k in h if k.startswith("D") and k.endswith("C") and k not in("D1C",kv,ka)]
    return [(COD.get(x["D1C"],"RS" if x["D1C"]=="43" else "BR"),x[ka],x[kv],x[kc[0]] if kc else None,num(x["V"]),x[kc[0][:-1]+"N"] if kc else None) for x in r[1:]]
def pib():
    V={"37":"pib","513":"agro","517":"ind","6575":"serv","525":"adm"}; S=collections.defaultdict(dict)
    for loc in(f"n6/{CS}","n3/43"):
        for m,a,v,_,x,_n in cubo(5938,loc,"v/37,513,517,6575,525/p/all"): S[m,a][V[v]]=None if x is None else round(x/1000,2)
    P=collections.defaultdict(dict)
    for loc in(f"n6/{CS}","n3/43"):
        for m,a,v,_,x,_n in cubo(6579,loc,"v/9324/p/all"): P[m][a]=int(x or 0)
    # o IBGE nao publica estimativa nos anos de censo: 2010 e 2022 vem dos censos
    for loc in(f"n6/{CS}","n3/43"):
        for m,a,v,_,x,_n in cubo(4709,loc,"v/93,5936/p/2022"):
            if v=="93": P[m]["2022"]=int(x)
        for m,a,v,_,x,_n in cubo(4709,loc,"v/5936/p/2022"): P[m]["2010"]=P[m]["2022"]-int(x)
    anos=sorted({a for _,a in S}); 
    setor=max(a for a in anos if S["RS",a].get("agro"))      # os setores saem com mais atraso que o total
    grava("des_pib",dict(anos=anos,ano_setor=setor,linhas={m:{k:[S[m,a].get(k) for a in anos] for k in V.values()} for m in [*TODOS,"RS"]}))
    grava("des_pop",dict(linhas=P)); print("PIB",anos[-1],"pop",max(P["RS"]))
def censo():
    C=collections.defaultdict(dict); L=(f"n6/{CS}","n3/43")
    for loc in L:
        for m,a,v,c,x,n in cubo(9756,loc,"v/9175,10613/p/2022/c86/95251"): C[m]["envelhecimento" if v=="9175" else "idade"]=x
        for m,a,v,c,x,n in cubo(10295,loc,"v/13431,13534/p/2022/c2/6794/c86/95251/c58/95253"): C[m]["renda" if v=="13431" else "renda_mediana"]=x
        for m,a,v,c,x,n in cubo(9543,loc,"v/2513/p/2022/c2/6794/c86/95251/c287/100362"): C[m]["alfab"]=x
        for m,a,v,c,x,n in cubo(10061,loc,"v/1002667/p/2022/c1568/99713/c58/108866/c2/6794/c86/95251"): C[m]["superior"]=x
        for m,a,v,c,x,n in cubo(6805,loc,"v/1000381/p/2022/c11558/46290"): C[m]["esgoto"]=round(C[m].get("esgoto",0)+(x or 0),2)
        for m,a,v,c,x,n in cubo(4709,loc,"v/10605/p/2022"): C[m]["cresc"]=x
    grava("des_censo",C); print("censo",C["Bagé"],C["RS"])
def cempre():
    V={"706":"un","707":"po","708":"ass","662":"sal","10143":"medio"}; S=collections.defaultdict(dict)
    for t in(1685,9509):
        for loc in(f"n6/{CS}","n3/43"):
            for m,a,v,_,x,_n in cubo(t,loc,"v/706,707,708,662,10143/p/all"): S[m,a][V[v]]=x
    anos=sorted({a for _,a in S}); grava("des_cempre",dict(anos=anos,linhas={m:{k:[S[m,a].get(k) for a in anos] for k in V.values()} for m in [*TODOS,"RS"]})); print("CEMPRE",anos[-1])
def agro():
    y0=2005; per=lambda t:",".join(str(a) for a in range(y0,datetime.date.today().year)); A=collections.defaultdict(lambda:collections.defaultdict(dict))
    PR={"40124":"soja","40102":"arroz","40127":"trigo","40122":"milho","40274":"uva","40129":"azeitona"}
    meta={str(c["id"]):c["nome"] for c in js("https://servicodados.ibge.gov.br/api/v3/agregados/5457/metadados")["classificacoes"][0]["categorias"]}
    PR={c:k for c,n in meta.items() for k,t in dict(soja="Soja (em",arroz="Arroz (em",trigo="Trigo (em",milho="Milho (em",uva="Uva",azeitona="Azeitona").items() if n.startswith(t)}
    assert len(PR)==6,PR
    ult=max(a for *_,a in [(x["D3C"],) for x in q(f"t/5457/n6/4301602/v/215/p/last 1/c782/0")])
    anos=[str(a) for a in range(y0,int(ult)+1)]; PA=",".join(anos)
    for loc in(f"n6/{CS}","n3/43"):
        for m,a,v,c,x,n in cubo(5457,loc,f"v/215/p/{PA}/c782/0"): A[m]["valor"][a]=x
        for i in range(0,len(anos),7):
            for m,a,v,c,x,n in cubo(5457,loc,f"v/8331/p/{','.join(anos[i:i+7])}/c782/{','.join(PR)}"): A[m]["ha_"+PR[c]][a]=x
        for i in range(0,len(anos),7):
            for m,a,v,c,x,n in cubo(3939,loc,f"v/105/p/{','.join(anos[i:i+7])}/c79/2670,2677"): A[m]["bovinos" if c=="2670" else "ovinos"][a]=x
        for m,a,v,c,x,n in cubo(74,loc,f"v/215/p/{PA}/c80/0"): A[m]["valor_animal"][a]=x
        for m,a,v,c,x,n in cubo(291,loc,f"v/143/p/{PA}/c194/0"): A[m]["valor_silv"][a]=x
    top=collections.defaultdict(list)
    for loc in(f"n6/{CS}","n3/43"):
        for m,a,v,c,x,n in cubo(5457,loc,f"v/215/p/{ult}/c782/all"):
            if c!="0" and x: top[m].append([n.split(" (")[0].rstrip("*"),x])
    for m in top: top[m].sort(key=lambda t:-t[1])
    grava("des_agro",dict(anos=anos,linhas={m:{k:[A[m][k].get(a) for a in anos] for k in A[m]} for m in [*TODOS,"RS"]},top={m:v for m,v in top.items()})); print("PAM",ult,top["Bagé"][:4])
if __name__=="__main__":
    falhas=[]
    for f in(pib,censo,cempre,agro):
        try: f()
        except (Exception,SystemExit) as e: falhas.append(f.__name__); print("FALHOU",f.__name__,repr(e)[:300])
    if falhas: raise SystemExit("falhas: "+", ".join(falhas))
