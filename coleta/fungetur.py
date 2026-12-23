"""Fungetur (Ministerio do Turismo, dados abertos): contratos de financiamento ao turismo por municipio desde 2019."""
import collections,csv,datetime,io,json,re,subprocess
from comum import grava,meta,sem
from regiao import APATUR,IBGE
def get(u): return subprocess.run(["curl","-sL","--retry","4","--retry-delay","5","-m","180",u],capture_output=True).stdout
IDS={2019:"operacoes-de-financiamento-fungetur-2019",2020:"operacoes-de-financiamento-2020",2021:"operacoes-de-financiamento-fugnetur-2021"}
def valor(s):
    s=re.sub(r"[^\d,.]","",str(s)); return float(s.replace(".","").replace(",",".")) if "," in s else float(s or 0)
chave=lambda s:sem(s).replace("'","").replace("`","").replace("´",""); K={chave(n):n for n in IBGE.values()}
if __name__=="__main__":
    ANOS=[];MU=collections.defaultdict(lambda:[0,0.0]); atual=datetime.date.today().year; ult=""
    for y in range(2019,atual+1):
        j=json.loads(get("https://dados.turismo.gov.br/api/3/action/package_show?id="+IDS.get(y,f"operacoes-de-financiamento-fungetur-{y}")) or b"{}")
        if not j.get("success"):
            if y==atual: continue          # o ano corrente pode ainda nao ter arquivo
            raise SystemExit(f"Fungetur {y} sem resposta")
        rs=j["result"]["resources"][0]; b=get(rs["url"])
        try: t=b.decode("utf-8-sig")
        except UnicodeDecodeError: t=b.decode("latin-1")
        L=list(csv.reader(io.StringIO(t),delimiter=";" if t[:600].count(";")>3 else ",")); H=[sem(c) for c in L[0]]
        im=next(i for i,c in enumerate(H) if "MUNIC" in c); iv=next(i for i,c in enumerate(H) if "VALOR" in c); iu=H.index("UF")
        R=[(chave(r[im]),valor(r[iv])) for r in L[1:] if len(r)>max(im,iv,iu) and r[iu].strip()=="RS"]; q=[(K[m],v) for m,v in R if m in K]
        for m,v in q: MU[m][0]+=1; MU[m][1]+=v
        ANOS.append(dict(ano=y,rs_n=len(R),rs_valor=round(sum(v for _,v in R)),n=len(q),valor=round(sum(v for _,v in q)),ap_n=sum(m in APATUR for m,_ in q),ap_valor=round(sum(v for m,v in q if m in APATUR)))); ult=(rs.get("last_modified") or rs.get("created") or "")[:10]
    assert sum(a["rs_n"] for a in ANOS)>=1700,ANOS
    grava("fungetur",dict(anos=ANOS,cidades=[dict(municipio=m,n=n,valor=round(v)) for m,(n,v) in sorted(MU.items(),key=lambda t:-t[1][1])]))
    meta(fungetur_de=str(ANOS[0]["ano"]),fungetur_ate=str(ANOS[-1]["ano"]),fungetur_arquivo="/".join(reversed(ult.split("-")))); print(ANOS)
