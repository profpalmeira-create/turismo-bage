"""Estoque de empregos em 31/12 pela RAIS Vinculos (MTE): base anual. Roda so quando muda o ano-base."""
import collections,json,os,subprocess
from caged import baixa,conecta,fx_idade,fx_instr
from comum import ACTS,RAW,grava,le,mediana,meta,segmento,sem
from regiao import CAGED
ANO=2025; VERSAO=3; BAGE="430160"
def main():
    r=le("rais") or {}
    if r.get("ano")==ANO and r.get("versao")==VERSAO: print("RAIS",ANO,"ja processada"); return
    os.makedirs(RAW,exist_ok=True); loc=os.path.join(RAW,"rais.7z"); baixa(f"/pdet/microdados/RAIS/{ANO}/RAIS_VINC_PUB_SUL.7z",loc)
    p=subprocess.Popen(["7z","x","-so",loc],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,bufsize=2**20)
    cab=p.stdout.readline(); cod="utf-8" if b"\xc3" in cab else "latin1"; h=cab.decode(cod).lstrip("\ufeff").rstrip("\r\n"); d=";" if h.count(";")>h.count(",") else ","
    H=[sem(c.strip('"')).lower() for c in h.split(d)]; print(d,H,flush=True)
    def col(*op):
        for ws in op:
            c=[i for i,x in enumerate(H) if all(w in x for w in ws) and not any(z in x for z in("trab","tipo def")) ]
            if c: return c[0]
        raise SystemExit(f"coluna nao encontrada {op}")
    im=next(i for i,x in enumerate(H) if x.startswith("municipio") and "trab" not in x); ix=col(("subclasse",)); ia=col(("vinculo ativo",),("ativo","31/12")); it=next(i for i,x in enumerate(H) if x.startswith("tipo vinculo"))
    ise=col(("sexo",)); ii=next(i for i,x in enumerate(H) if x.startswith("idade")); ig=col(("escolaridade",),("instrucao",)); isa=next((i for i,x in enumerate(H) if ("rem" in x and "med" in x and "nom" in x)),None)
    iab=next((i for i,x in enumerate(H) if "abandonado" in x),None); aband=collections.Counter()
    est=collections.defaultdict(collections.Counter); tot=collections.Counter(); rs=collections.Counter(); tv=collections.Counter(); pf=collections.defaultdict(collections.Counter); sal=collections.defaultdict(list); um=None
    for l in p.stdout:
        q=l.decode(cod,"replace").rstrip("\r\n").replace('"',"").split(d)
        if d=="," and len(q)!=len(H): import csv; q=next(csv.reader([l.decode(cod,"replace")]))
        um=um or print(q) or q
        mu=q[im].strip()[:6]
        if mu[:2]!="43" or q[ia].strip() not in("1","1.0"): continue
        t=q[it].strip().lstrip("0"); sub=q[ix].strip().zfill(7)
        if mu==BAGE: tv[t,sub in ACTS]+=1
        if t in("30","31","35","40","80","90","95","96","97"): continue   # estatutarios, avulsos, dirigentes e contratos por lei ficam fora do Caged
        if iab is not None and q[iab].strip()=="1":   # vinculo que a empresa deixou de declarar: o estoque do Caged tambem nao conta
            aband[mu==BAGE,sub in ACTS]+=1; continue
        tot["RS"]+=1; tot[mu]+=mu in CAGED
        if sub in ACTS:
            rs[segmento(sub)]+=1
            if mu in CAGED: est[mu][sub]+=1
            if mu==BAGE:
                pf["Sexo"][{"1":"Homens","2":"Mulheres","3":"Mulheres"}.get(q[ise].strip().lstrip("0"),"Não informado")]+=1; pf["Idade"][fx_idade(q[ii])]+=1; pf["Escolaridade"][fx_instr(q[ig])]+=1
                if isa is not None:
                    v=float(q[isa].replace(".","").replace(",",".") if "," in q[isa] else q[isa] or 0)
                    if v>0: sal[segmento(sub)].append(v); sal["Turismo (total)"].append(v)
    if p.wait(): raise SystemExit("7z da RAIS com defeito")
    os.remove(loc); print("tipos de vinculo em Bage",tv,"abandonados",aband)
    b=sum(est[BAGE].values()); print("Bage ACT",b,"Bage total",tot[BAGE],"RS ACT",sum(rs.values()),"RS total",tot["RS"])
    if b<300: raise SystemExit("estoque suspeito, nada publicado")
    grava("rais",dict(ano=ANO,versao=VERSAO,estoque=est,total=tot,rs_seg=rs))
    grava("rais_perfil",[dict(dim=k,classe=c,pct=round(100*v/sum(x.values()))) for k,x in pf.items() for c,v in x.items() if v>=10])
    grava("rais_salario",[dict(recorte=k,mediana=round(mediana(v))) for k,v in sal.items() if len(v)>=10]); meta(rais_ano=str(ANO))
if __name__=="__main__": main()
