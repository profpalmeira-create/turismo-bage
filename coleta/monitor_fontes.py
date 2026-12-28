"""Monitor de coleta: não consulta fontes nem altera indicadores publicados."""
import calendar
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile

MESES="jan fev mar abr mai jun jul ago set out nov dez".split()
RAIZ=Path(__file__).resolve().parents[1]
ESTADOS={"success","failure","skipped","cancelled"}

def ler(p):
    with p.open(encoding="utf-8") as f:
        return json.load(f)

def caminho(obj, campo):
    for chave in campo.split(".") if campo else []:
        obj=obj[int(chave)] if isinstance(obj,list) else obj[chave]
    return obj

def referencia(obj, cfg):
    tipo=cfg["tipo"]
    if tipo.startswith("fixed:"):
        return tipo.split(":",1)[1]
    valor=caminho(obj,cfg["campo"])
    if tipo=="max": valor=max(valor,key=lambda v:int(v))
    elif tipo=="max_keys": valor=max(valor,key=lambda v:int(v))
    elif tipo=="max_list": valor=max(str(item[cfg["chave"]]) for item in valor)
    elif tipo!="value": raise ValueError("tipo de referência desconhecido")
    if not isinstance(valor,(str,int)) or isinstance(valor,bool):
        raise ValueError("referência inválida")
    return str(valor)

def fim_periodo(ref):
    if re.fullmatch(r"20\d{2}",ref):
        return dt.date(int(ref),12,31)
    if re.fullmatch(r"20\d{2}-\d{2}",ref):
        a,m=map(int,ref.split("-"))
    elif re.fullmatch(r"20\d{4}",ref):
        a,m=int(ref[:4]),int(ref[4:])
    elif re.fullmatch(r"[a-z]{3}/20\d{2}",ref.lower()):
        nome,ano=ref.lower().split("/")
        a,m=int(ano),MESES.index(nome)+1
    elif re.fullmatch(r"\d{2}/\d{2}/20\d{2}",ref):
        return dt.datetime.strptime(ref,"%d/%m/%Y").date()
    elif re.fullmatch(r"20\d{2}-T[1-4]",ref):
        a,m=int(ref[:4]),3*int(ref[-1])
    elif re.fullmatch(r"[1-4]º tri/20\d{2}",ref):
        trimestre,ano=int(ref[0]),int(ref[-4:])
        a,m=ano,3*trimestre
    elif re.fullmatch(r"\d/20\d{2}",ref):
        trimestre,ano=map(int,ref.split("/"))
        a,m=ano,3*trimestre
    else:
        raise ValueError("formato de referência não reconhecido")
    return dt.date(a,m,calendar.monthrange(a,m)[1])

def sinal(ref, limite, hoje):
    if limite is None:
        return "sem_limite_definido"
    try:
        fim=fim_periodo(ref)
        idade=(hoje.year-fim.year)*12+hoje.month-fim.month
        return "revisar_referencia" if idade<0 else "revisar_defasagem" if idade>limite else "dentro_da_janela"
    except (ValueError,IndexError):
        return "referencia_nao_interpretada"

def indicador(cfg, pasta, anterior, hoje):
    r={"id":cfg["id"],"nome":cfg["nome"],"arquivo":cfg["arquivo"]+".json",
       "limite_meses":cfg["limite_meses"],"referencia":None,"hash":None}
    try:
        obj=ler(pasta/r["arquivo"])
        if not isinstance(obj,(dict,list)) or not obj: raise ValueError("arquivo vazio")
        # Quando varios indicadores dividem o arquivo, compara somente os campos deste indicador.
        campos=cfg.get("campos_comparados")
        parte=[caminho(obj,c) for c in campos] if campos else obj
        if campos: r["campos_comparados"]=campos
        conteudo=json.dumps(parte,ensure_ascii=False,sort_keys=True,separators=(",",":"))
        r["hash"]=hashlib.sha256(conteudo.encode()).hexdigest()
        r["alteracao"]=("primeira_verificacao" if not anterior.get("hash") or anterior.get("campos_comparados")!=campos else
                         "alterado" if r["hash"]!=anterior["hash"] else "sem_alteracao")
        try:
            refobj=ler(pasta/(cfg["referencia_arquivo"]+".json")) if cfg.get("referencia_arquivo") else obj
            valor=referencia(refobj,cfg)
            if cfg.get("data_de_consulta"):
                # A fonte nao informa a data dos dados: a data da consulta nunca vira referencia.
                r["consultado_em"]=valor
                r["sinal_referencia"]="fonte_sem_data_de_referencia"
            else:
                r["referencia"]=valor
                r["sinal_referencia"]=sinal(valor,cfg["limite_meses"],hoje)
        except (ValueError,KeyError,TypeError,IndexError):
            r["sinal_referencia"]="referencia_nao_interpretada"
    except (OSError,ValueError,KeyError,TypeError,IndexError):
        r["alteracao"]="arquivo_invalido_ou_ausente"
        r["sinal_referencia"]="sem_dados"
    return r

def relatorio(config, resultados, pasta, anterior, agora, execucao):
    if set(resultados)!= {s["id"] for s in config} or not set(resultados.values())<=ESTADOS:
        raise ValueError("resultados ausentes ou inválidos")
    antigos={s["id"]:s for s in anterior.get("fontes",[])}
    fontes=[]
    for f in config:
        old=antigos.get(f["id"],{})
        old_ind={i["id"]:i for i in old.get("indicadores",[])}
        estado=resultados[f["id"]]
        inds=[indicador(i,pasta,old_ind.get(i["id"],{}),agora.date()) for i in f["indicadores"]]
        fontes.append({"id":f["id"],"nome":f["nome"],"resultado_coleta":estado,
                      "ultima_execucao_ok":agora.isoformat() if estado=="success" else old.get("ultima_execucao_ok"),
                      "indicadores":inds})
    return {"versao":1,"verificado_em":agora.isoformat(),"execucao":str(execucao),
            "nota":"Sucesso da rotina não confirma publicação nova na origem. Os limites são janelas operacionais para revisão, não calendários oficiais. Falhas podem coexistir com alterações parciais.",
            "fontes":fontes}

def resumo(rel):
    linhas=["## Monitoramento das fontes","",
            "Resultado da rotina | Indicador | Referência | Alteração local | Janela de revisão",
            "---|---|---|---|---"]
    for f in rel["fontes"]:
        for i in f["indicadores"]:
            linhas.append(f'{f["resultado_coleta"]} | {i["nome"]} | {i["referencia"] or "—"} | {i["alteracao"]} | {i["sinal_referencia"]}')
    linhas+=["",rel["nota"]]
    return "\n".join(linhas)+"\n"

def main():
    pasta=RAIZ/"site"/"data"
    destino=pasta/"status_fontes.json"
    anterior=ler(destino) if destino.exists() else {}
    config=ler(RAIZ/"coleta"/"monitor_fontes.json")
    agora=dt.datetime.now(dt.timezone.utc)
    resultados=json.loads(os.environ["RESULTADOS"])
    if os.environ.get("RECUSADAS"):      # coleta feita, mas recusada pela validacao: nada novo entrou no site
        resultados={k:"failure" if v=="success" else v for k,v in resultados.items()}
    rel=relatorio(config,resultados,pasta,anterior,agora,os.environ.get("GITHUB_RUN_ID","local"))
    with tempfile.NamedTemporaryFile(mode="w",encoding="utf-8",dir=pasta,delete=False) as f:
        tmp=Path(f.name)
        try:
            json.dump(rel,f,ensure_ascii=False,indent=2)
            f.write("\n")
            f.close()
            os.replace(tmp,destino)
        finally:
            tmp.unlink(missing_ok=True)
    texto=resumo(rel)
    print(texto)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"],"a",encoding="utf-8") as f: f.write(texto)

if __name__=="__main__":
    main()
