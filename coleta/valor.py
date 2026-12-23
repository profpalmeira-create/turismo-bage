"""Valor adicionado das atividades turisticas por municipio (DEE/SPGG-RS), do arquivo oferecido no painel turismo.dee.rs.gov.br. Anual."""
import base64,collections,csv,io,json,re,subprocess
from comum import grava,meta,sem
from regiao import APATUR,CAGED
CHAVE="5416ecdb-2d22-4c19-979b-a2d3b3fe918a"
FIXO="https://rsgovbr-my.sharepoint.com/personal/bruno-paim_spgg_rs_gov_br/_layouts/15/download.aspx?share=Eca6xNr3VLBGu0c_zWZvC7oB2sUYOiPyAiJ0PU4lpsQ9Xw"
def curl(u,*a): return subprocess.run(["curl","-sSL","--compressed","--retry","3","-m","120","-b","","-c","/dev/null",*a,u],capture_output=True).stdout
def links():
    t=curl(f"https://wabi-brazil-south-b-primary-api.analysis.windows.net/public/reports/{CHAVE}/modelsAndExploration?preferReadOnlySession=true","-H","X-PowerBI-ResourceKey: "+CHAVE).decode("utf-8","replace")
    return [*dict.fromkeys(re.findall(r"https://[^\"'\\ ]+download\.aspx\?share=[\w-]+",t)),FIXO]
num=lambda s:float(s.replace("%","").replace(".","").replace(",",".")) if s.strip() else 0.0
def main():
    for u in links():
        b=curl(u)
        if b"VA_ATIVIDADE_TURISTICA" in b[:400]: break
    else: raise SystemExit("arquivo municipal do DEE nao encontrado")
    R=list(csv.DictReader(io.StringIO(b.decode("utf-8-sig")))); A=sorted({r["ANO"] for r in R}); u=A[-1]
    if len(R)<490*len(A): raise SystemExit(f"arquivo incompleto: {len(R)} linhas")
    T=collections.defaultdict(lambda:collections.Counter()); V={}
    for r in R:
        v=num(r["VA_ATIVIDADE_TURISTICA"]); n=CAGED.get(r["COD_IBGE_6D"]); y=r["ANO"]; T[y]["rs"]+=v; pr=num(r["PESO_VA_TOTAL"]); T[y]["trs"]+=v/pr*100 if pr else 0
        if n:
            p=num(r["PESO_VA_TOTAL"]); V[y,n]=dict(va=round(v),peso=p,servicos=num(r["PESO_VA_SERVICOS"]),per_capita=round(num(r["VA_PER_CAPITA_ATIVIDADES_TURISTICAS"]))); T[y]["reg"]+=v; T[y]["ap"]+=v*(n in APATUR)
            if p: T[y]["treg"]+=v/p*100; T[y]["tap"]+=v/p*100*(n in APATUR)
            if n=="Bagé": T[y]["bage"]=v
    assert sum(1 for y,n in V if y==u)==len(CAGED)
    grava("valor",dict(anos=[dict(ano=y,**{k:round(T[y][k]/1e6,1) for k in("rs","reg","ap","bage")},peso_rs=round(100*T[y]["rs"]/T[y]["trs"],2),peso_reg=round(100*T[y]["reg"]/T[y]["treg"],2),peso_ap=round(100*T[y]["ap"]/T[y]["tap"],2)) for y in A],
        cidades=[dict(municipio=n,**V[u,n],va_ant=V[A[-2],n]["va"]) for n in CAGED.values()]))
    meta(valor_ano=u); print(u,dict(T[u]))
if __name__=="__main__": main()
