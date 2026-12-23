"""Idese Revisao 2026 (DEE-RS, IdeseVis) e Cadastro Unico / Bolsa Familia (MDS, MI Social)."""
import csv,datetime,io
from comum import MESES,grava
from des_regiao import COD,COREDE,js
def baixa_idese():
    """O IdeseVis so entrega a base completa pelo botao da pagina; um navegador automatico aperta o botao."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b=p.chromium.launch(); g=b.new_page(accept_downloads=True); g.goto("https://idesevis.dee.rs.gov.br",timeout=90000); g.wait_for_timeout(6000)
        g.get_by_text("Download dos Dados").first.click(); g.wait_for_timeout(8000)
        with g.expect_download(timeout=120000) as d: g.click("#downloadData")
        t=open(d.value.path(),encoding="latin1").read(); b.close()
    return t
def idese():
    R=list(csv.DictReader(io.StringIO(baixa_idese()))); K={"Idese":"total","Bloco_Educacao":"educacao","Bloco_Renda":"renda","Bloco_Saude":"saude"}
    anos=sorted({r["Ano"] for r in R}); O={}; C={}; T={}
    for r in R:
        k=K.get(r["Cod_Variavel"])
        if not k or r["VALOR"] in("","NA"): continue
        v=round(float(r["VALOR"]),4); t=r["TIPO_UNID"]
        if t=="Municipio":
            T.setdefault((k,r["Ano"]),{})[r["COD"]]=v
        elif t=="Corede" and r["NOME"] in COREDE: C.setdefault(r["NOME"],{}).setdefault(k,{})[r["Ano"]]=v
        elif t=="Corede": C.setdefault("_todos",{}).setdefault(k,{}).setdefault(r["Ano"],[]).append(v)
        elif t=="Estado": O.setdefault("RS",{}).setdefault(k,{})[r["Ano"]]=v
    if len(T["total",anos[-1]])<490: raise SystemExit("base do Idese incompleta")
    for (k,a),d in T.items():
        u=sorted(d.values(),reverse=True)
        for c,n in COD.items(): O.setdefault(n,{}).setdefault(k,{})[a]=d.get(c); O[n].setdefault("pos_"+k,{})[a]=u.index(d[c])+1
    ult=anos[-1]; tot=C.pop("_todos")
    for n in COREDE: C[n]["pos"]=sum(v>C[n]["total"][ult] for v in tot["total"][ult])+sum(C[x]["total"][ult]>C[n]["total"][ult] for x in COREDE)+1
    grava("des_idese",dict(anos=anos,linhas=O,coredes=C)); print("Idese",anos,O["RS"],O["Bagé"]["total"],O["Bagé"]["pos_total"],{n:C[n]["pos"] for n in COREDE})
def cad():
    h=datetime.date.today(); B="https://aplicacoes.mds.gov.br/sagi/servicos/misocial?q=*&rows=9000&wt=json&fl=codigo_ibge,anomes_s,pbf_qtd_benef_renda_cidadania_i,cadun_qtd_pessoas_cadastradas_i,cadun_qtd_pessoas_cadastradas_pobreza_pbf_i,cadun_qtd_familias_cadastradas_i"
    F="&fq=codigo_ibge:("+"%20OR%20".join(c[:6] for c in COD)+")"
    for k in range(8):
        a,m=(h.year*12+h.month-1-k)//12,(h.year*12+h.month-1-k)%12+1; am=f"{a}{m:02d}"; D=js(B+F+"&fq=anomes_s:"+am)["response"]["docs"]
        ok=[d for d in D if d.get("cadun_qtd_pessoas_cadastradas_i") and d.get("cadun_qtd_pessoas_cadastradas_pobreza_pbf_i") is not None]
        if len(ok)==42: break
    else: raise SystemExit("Cadastro Unico sem mes completo")
    n={c[:6]:v for c,v in COD.items()}
    grava("des_cad",dict(ate=f"{MESES[m-1]}/{a}",linhas={n[d["codigo_ibge"]]:dict(pessoas=d["cadun_qtd_pessoas_cadastradas_i"],pobreza=d["cadun_qtd_pessoas_cadastradas_pobreza_pbf_i"],pbf_pessoas=d.get("pbf_qtd_benef_renda_cidadania_i")) for d in ok})); print("CadUnico",am,ok[0])
if __name__=="__main__":
    falhas=[]
    for f in(idese,cad):
        try: f()
        except (Exception,SystemExit) as e: falhas.append(f.__name__); print("FALHOU",f.__name__,repr(e)[:300])
    if falhas: raise SystemExit("falhas: "+", ".join(falhas))
