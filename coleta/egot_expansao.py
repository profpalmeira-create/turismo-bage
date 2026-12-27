"""Expansão EGOT: PAM (6 cultivos) e perfil territorial (população/PIB).
Coletas separadas, validação estrita e substituição atômica do arquivo.
"""
import argparse
import datetime
import concurrent.futures
import json
import pathlib
import time
import urllib.request
from egot_alimentos import numero

BASE="https://apisidra.ibge.gov.br/values/"
CULTIVOS={1612: ("81",{"2697":"Cebola","2708":"Mandioca","2715":"Tomate"}),
          1613: ("82",{"2733":"Laranja","2735":"Maçã","2742":"Pêssego"})}
VAR={"214":("q","Quantidade produzida","Toneladas"),"215":("v","Valor da produção","Mil Reais")}
GEO={"municipios":"n6/in%20n3%2043","estado":"n3/43"}
ANOS=5

def busca(path):
    ultimo=None
    for i in range(3):
        try:
            with urllib.request.urlopen(BASE+path,timeout=120) as h: r=json.load(h)
            if not isinstance(r,list) or len(r)<2 or r[0].get("V")!="Valor":
                raise ValueError("Resposta inválida")
            return r[1:]
        except (OSError,ValueError) as e:
            ultimo=e
            time.sleep(2*(i+1))
    raise RuntimeError("Falha SIDRA: "+path) from ultimo

def verificar_totais(series, municipios, indicadores, anos):
    for k in indicadores:
        for i,ano in enumerate(anos):
            vals=[series[c][k][i] for c in municipios]
            total=series["43"][k][i]
            if not isinstance(total,int): raise ValueError(f"Agregado estadual ausente: {k}/{ano}")
            if all(isinstance(v,int) for v in vals) and abs(sum(vals)-total)>(len(vals)+1)/2:
                raise ValueError(f"Agregado estadual inconsistente: {k}/{ano}")

def montar_pam(partes,municipios,n_anos=ANOS):
    anos=sorted({r["D2N"] for _,r in partes})
    if len(anos)!=n_anos or list(map(int,anos))!=list(range(int(anos[0]),int(anos[-1])+1)):
        raise ValueError("Anos PAM incompletos")
    indic={}
    for t,(_,p) in CULTIVOS.items():
        for pc,n in p.items():
            for vc,(s,v,u) in VAR.items():
                indic[pc+s]={"nome":n+" — "+v.lower(),"unidade":u,"tabela":t,"categoria":pc,"variavel":vc}
    codes=set(municipios)|{"43"}; series={c:{k:[None]*len(anos) for k in indic} for c in sorted(codes)}
    vistos=set()
    for t,r in partes:
        c,ano,pc,vc=r["D1C"],r["D2N"],r["D4C"],r["D3C"]
        if c not in codes or pc not in CULTIVOS[t][1] or vc not in VAR: raise ValueError("Código PAM inválido")
        s,v,u=VAR[vc]; k=pc+s
        if r["D4N"]!=CULTIVOS[t][1][pc] or r["D3N"]!=v or r["MN"]!=u:
            raise ValueError("Metadados PAM incompatíveis")
        chave=(c,k,ano)
        if chave in vistos: raise ValueError("Duplicidade PAM")
        vistos.add(chave);series[c][k][anos.index(ano)]=numero(r["V"])
    # O SIDRA pode omitir células em vez de retornar um símbolo; manter null.
    # Limiar operacional conservador por produto/ano, não cobertura oficial.
    cobertura={}
    for k in indic:
        cobertura[k]={}
        for a in anos:
            n=sum((c,k,a) in vistos for c in municipios)
            if n<0.97*len(municipios) or ("43",k,a) not in vistos:
                raise ValueError(f"Cobertura PAM anômala {k}/{a}: {n}/{len(municipios)}")
            cobertura[k][a]=n
    verificar_totais(series,municipios,indic,anos)
    return {"fonte":{"nome":"IBGE — Produção Agrícola Municipal (PAM)","periodicidade":"Anual","nota_cobertura":"Células omitidas pelo SIDRA: null; não representam zero. Limiar de validação operacional: 97% de municípios por indicador/ano."},"ate":anos[-1],"anos":anos,"indicadores":indic,"cobertura":cobertura,"series":series}

def montar_perfil(pop,pib,municipios):
    codes=set(municipios)|{"43"}
    def montar(rows,refkey,varkey,vc,nome,un):
        d={}; refs=set()
        for r in rows:
            c=r["D1C"];ref=r[refkey+"N"]
            if c not in codes or c in d or r[varkey+"C"]!=vc or r[varkey+"N"]!=nome or r["MN"]!=un:
                raise ValueError("Perfil: código, duplicidade ou metadados incompatíveis")
            v=numero(r["V"])
            if not isinstance(v,int) or v<=0: raise ValueError("Perfil sem valor positivo")
            d[c]=v;refs.add(ref)
        if set(d)!=codes or len(refs)!=1: raise ValueError("Cobertura/período de perfil incompleto")
        return d,refs.pop()
    p,ap=montar(pop,"D2","D3","9324","População residente estimada","Pessoas")
    g,ag=montar(pib,"D3","D2","37","Produto Interno Bruto a preços correntes","Mil Reais")
    return {"indicadores":{"pop":{"nome":"População residente estimada","unidade":"Pessoas","tabela":6579,"referencia":ap,"periodicidade":"Anual"},"pib":{"nome":"PIB a preços correntes","unidade":"Mil Reais","tabela":5938,"referencia":ag,"periodicidade":"Anual"}},"series":{c:{"pop":p[c],"pib":g[c]} for c in sorted(codes)}}

def main():
    p=argparse.ArgumentParser();p.add_argument("modo",choices=["pam","perfil"]);p.add_argument("--output",required=True,type=pathlib.Path);p.add_argument("--municipios",default="site/data/rs_municipios.json",type=pathlib.Path);a=p.parse_args()
    m=json.loads(a.municipios.read_text())
    if len(m)!=497 or any(len(c)!=7 or not c.startswith("43") for c in m):raise ValueError("Recorte RS inválido")
    if a.modo=="pam":
        q=[(t,f"t/{t}/{geo}/p/last%20{ANOS}/v/214,215/c{cat}/"+",".join(prod)) for t,(cat,prod) in CULTIVOS.items() for geo in GEO.values()]
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e: d=list(e.map(lambda x:(x[0],busca(x[1])),q))
        out=montar_pam([(t,r) for t,rs in d for r in rs],m)
        print("PAM",out["anos"],len(out["indicadores"]),"indicadores",len(out["series"]),"territórios")
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e:
            rows=list(e.map(busca,[f"t/6579/{g}/p/last%201" for g in GEO.values()]+[f"t/5938/{g}/v/37/p/last%201" for g in GEO.values()]))
        out=montar_perfil(rows[0]+rows[1],rows[2]+rows[3],m)
        print("Perfil",[(k,v["referencia"]) for k,v in out["indicadores"].items()],len(out["series"]),"territórios")
    out["coletado_em"]=datetime.datetime.now(datetime.timezone.utc).isoformat()
    a.output.parent.mkdir(parents=True,exist_ok=True)
    tmp=a.output.with_suffix(".tmp");tmp.write_text(json.dumps(out,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8");tmp.replace(a.output)
if __name__=="__main__":main()
