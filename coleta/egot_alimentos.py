"""IBGE/PPM tabela 74 — leite, mel e ovos; quantidade e valor por município do RS.
Uso experimental: python coleta/egot_alimentos.py --output site/data/egot_alimentos.json
Não é acionado pela rotina de produção. Só grava após todas as validações.
"""
import argparse
import datetime
import concurrent.futures
import json
import pathlib
import time
import urllib.request

BASE = "https://apisidra.ibge.gov.br/values/"
TABELA = "https://sidra.ibge.gov.br/tabela/74"
ANOS = 5
PROD = {"2682": ("leite", "Leite", "Mil litros"),
        "2687": ("mel", "Mel de abelha", "Quilogramas"),
        "2685": ("ovos", "Ovos de galinha", "Mil dúzias")}
VAR = {"106": ("q", "Produção de origem animal"), "215": ("v", "Valor da produção")}
ESTADOS = {"-": 0, "...": "...", "..": "..", "X": "X"}
def numero(v):
    v = str(v).strip()
    if v in ESTADOS:
        return ESTADOS[v]
    try:
        n = int(v)
    except (ValueError, TypeError) as e:
        raise ValueError(f"Valor inesperado do SIDRA: {v!r}") from e
    if n < 0:
        raise ValueError("Valor negativo inesperado")
    return n

def busca(geo):
    path = f"t/74/{geo}/p/last%20{ANOS}/v/106,215/c80/2682,2687,2685"
    for t in range(3):
        try:
            with urllib.request.urlopen(BASE+path, timeout=120) as f:
                r = json.load(f)
            if not isinstance(r,list) or len(r)<2 or r[0].get("V")!="Valor":
                raise ValueError("Resposta sem cabeçalho e dados")
            return r[1:]
        except (OSError, ValueError) as erro:
            ultimo = erro
            time.sleep(2*(t+1))
    raise RuntimeError(f"SIDRA indisponível: {geo}") from ultimo

def montar(linhas, municipios, n_anos=ANOS):
    anos = sorted({r["D2N"] for r in linhas})
    if len(anos)!=n_anos or not all(a.isdigit() for a in anos) or list(map(int,anos))!=list(range(int(anos[0]),int(anos[-1])+1)):
        raise ValueError("Série anual incompleta")
    codes = set(municipios) | {"43"}
    itens = {}
    for pc,(idp,nome,un) in PROD.items():
        itens[idp+"q"] = {"nome":nome+" — quantidade produzida","unidade":un,"codigo_produto":pc,"variavel":"106"}
        itens[idp+"v"] = {"nome":nome+" — valor da produção","unidade":"Mil Reais","codigo_produto":pc,"variavel":"215"}
    series = {c:{k:[None]*len(anos) for k in itens} for c in sorted(codes)}
    vistos = set()
    for r in linhas:
        c,ano,vc,pc = r["D1C"],r["D2N"],r["D3C"],r["D4C"]
        if c not in codes or vc not in VAR or pc not in PROD:
            raise ValueError("Código territorial, variável ou produto inesperado")
        k = PROD[pc][0]+VAR[vc][0]
        if r["D4N"] != PROD[pc][1] or r["D3N"] != VAR[vc][1] or r["MN"] != itens[k]["unidade"]:
            raise ValueError(f"Metadados não correspondem ao indicador {k}: {r!r}")
        chave=(c,k,ano)
        if chave in vistos:
            raise ValueError(f"Registro duplicado: {chave}")
        vistos.add(chave)
        series[c][k][anos.index(ano)]=numero(r["V"])
    for k in itens:
        for ano in anos:
            if ("43",k,ano) not in vistos:
                raise ValueError(f"Total estadual ausente: {k}, {ano}")
            # SIDRA devolve inclusive ausência/zero. Uma extração parcial não deve ser publicada.
            presentes=sum((c,k,ano) in vistos for c in municipios)
            if presentes != len(municipios):
                raise ValueError(f"Cobertura incompleta {k}, {ano}: {presentes}/{len(municipios)}")
            # Valores inteiros arredondados por município podem diferir do agregado.
            # Não impor soma quando houver símbolos de ausência/inibição.
            i=anos.index(ano)
            vals=[series[c][k][i] for c in municipios]
            total=series["43"][k][i]
            if isinstance(total,int) and all(isinstance(v,int) for v in vals):
                if abs(sum(vals)-total) > (len(vals)+1)/2:
                    raise ValueError(f"Total estadual fora da tolerância de arredondamento: {k}, {ano}")
        if not isinstance(series["43"][k][-1], int) or series["43"][k][-1] <= 0:
            raise ValueError(f"Total estadual recente indisponível: {k}")
    return {"fonte":{"nome":"IBGE — Pesquisa da Pecuária Municipal (PPM)","tabela":74,"url":TABELA,"periodicidade":"anual","observacao":"Valor nominal da produção, em mil reais; não é receita de turismo. Quantidade de leite em mil litros, ovos em mil dúzias e mel em quilogramas."},"ate":anos[-1],"anos":anos,"indicadores":itens,"series":series}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output", required=True, type=pathlib.Path)
    p.add_argument("--municipios",type=pathlib.Path,default=pathlib.Path("site/data/rs_municipios.json"))
    a=p.parse_args()
    municipios=json.loads(a.municipios.read_text())
    if len(municipios)!=497 or any(not c.startswith("43") or len(c)!=7 for c in municipios):
        raise ValueError("Lista municipal do RS inválida")
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
        partes=list(ex.map(busca,["n6/in%20n3%2043","n3/43"]))
    d=montar(partes[0]+partes[1],municipios)
    d["coletado_em"]=datetime.datetime.now(datetime.timezone.utc).isoformat()
    a.output.parent.mkdir(parents=True,exist_ok=True)
    temp=a.output.with_suffix(".tmp")
    temp.write_text(json.dumps(d,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    temp.replace(a.output)
    print(f"PPM {d['anos'][0]}–{d['ate']}: {len(municipios)} municípios, 6 indicadores, total RS; {len(partes[0])+len(partes[1])} registros")

if __name__=="__main__":
    main()
