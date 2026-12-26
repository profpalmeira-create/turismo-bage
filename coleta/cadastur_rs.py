"""Cadastur (Ministerio do Turismo) para todos os municipios do RS no trimestre mais recente: restaurantes, hospedagem, leitos e guias."""
import collections,csv,io,json,re,subprocess,time
from comum import grava,meta,sem,le
CAT={"meios-de-hospedagem":"hospedagem","restaurantes-cafeterias-e-bares":"restaurantes","prestadores-de-servicos-turisticos-guia-turismo_2":"guias"}
ORD={"primeiro":1,"segundo":2,"segunto":2,"terceiro":3,"quarto":4,"1":1,"2":2,"3":3,"4":4}
get=lambda u,t=180:subprocess.run(["curl","-sL","--retry","3","-m",str(t),u],capture_output=True).stdout
chave=lambda c:sem(c).replace("'","").replace("-"," ").replace("SANT ANA","SANTANA")
def linhas(b):
    if b[:2]==b"PK" or b[:4]==b"\xd0\xcf\x11\xe0":
        from python_calamine import CalamineWorkbook
        w=CalamineWorkbook.from_filelike(io.BytesIO(b)); return [r for s in w.sheet_names for r in w.get_sheet_by_name(s).to_python()]
    t=b.decode("utf-8-sig","ignore") if b"\xc3" in b[:20000] else b.decode("latin1")
    return list(csv.reader(io.StringIO(t),delimiter=";" if t[:2000].count(";")>t[:2000].count(",") else ","))
def conta(ls,N):
    ih=next(i for i,r in enumerate(ls[:15]) if any("MUNIC" in sem(c) for c in r)); H=[sem(c) for c in ls[ih]]
    il=next((i for i,c in enumerate(H) if re.search(r"^LEITOS",c) and "ACESS" not in c),None); n=collections.Counter(); lt=collections.Counter(); fora=collections.Counter()
    for r in ls[ih+1:]:
        c=[chave(x) for x in r]
        j=next((j for j in range(min(len(c)-1,12)) if c[j] in("RS","RIO GRANDE DO SUL")),None)
        if j is None: continue
        m=N.get(c[j+1]) 
        if not m: fora[c[j+1]]+=1; continue
        n[m]+=1
        if il is not None and str(r[il]).replace(".","",1).isdigit(): lt[m]+=int(float(r[il]))
    return n,lt,fora
def main():
    N={chave(n):c for c,n in le("rs_municipios").items()}; R=collections.defaultdict(dict); P={}
    for ds,k in CAT.items():
        A=[]
        for r in json.loads(get("https://dados.turismo.gov.br/api/3/action/package_show?id="+ds))["result"]["resources"]:
            m=re.search(r"(primeiro|segun[dt]o|terceiro|quarto|[1-4])\D*?(20\d\d)",r["name"].lower())
            if m and "rimestre" in r["name"].lower() and r["format"].upper() in("XLS","XLSX","CSV"): A.append((f"{m[2]}-T{ORD[m[1]]}",r["url"]))
        P[k]=max(A)
    if len({p for p,_ in P.values()})!=1: raise SystemExit(f"trimestres diferentes entre as bases: {P}")
    for k,(p,u) in P.items():
        for t in range(5):
            try: n,lt,fora=conta(linhas(get(u)),N); break
            except Exception as e: erro=e; time.sleep(4*(t+1))
        else: raise SystemExit(f"{k}: {erro!r}")
        if sum(fora.values())>.02*sum(n.values())+2: raise SystemExit(f"{k}: municipios nao reconhecidos {fora.most_common(8)}")
        print(k,p,sum(n.values()),"fora:",dict(fora))
        for m,v in n.items(): R[m][k]=v
        for m,v in lt.items():
            if k=="hospedagem": R[m]["leitos"]=v
    if sum(v.get("hospedagem",0) for v in R.values())<500: raise SystemExit("base incompleta: nada foi publicado")
    grava("rs_cadastur",dict(sorted(R.items()))); meta(cadastur_rs=f"{p[6]}º tri/{p[:4]}")
if __name__=="__main__": main()
