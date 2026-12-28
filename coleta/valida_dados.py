"""Trava entre a coleta e a publicacao: compara cada arquivo novo com a ultima versao validada (a que esta no git).
Os arquivos dividem o meta.json; por isso, se um deles for incoerente, todos voltam juntos a versao anterior. Nada e corrigido nem estimado aqui.
Mudanca grande e verdadeira so passa depois de conferida: rodar a rotina a mao com o nome do arquivo em "aceitar"."""
import collections,datetime,json,math,os,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from monitor_fontes import fim_periodo,referencia
RAIZ=Path(__file__).resolve().parents[1]; DADOS=RAIZ/"site"/"data"; FORA={"status_fontes"}
PERIODO=("mes","ano","periodo")
ABERTO={"empresas_mes","empresas_coorte","aeroportos","fungetur","emprego_mes","empresas_idade"}      # o passado recente muda a cada coleta
def soma(c,ch): return lambda o:sum((x.get(ch) or 0) for x in (o.values() if isinstance(o,dict) else o)) if c is None else soma(None,ch)(o[c])
# total que muda devagar: (arquivo, nome, conta, minimo e maximo do novo sobre o anterior)
TOTAIS=[("regiao_empresas","empresas ativas",soma(None,"ativas"),.8,1.25),("empresas_resumo","empresas ativas em Bage",soma(None,"ativas"),.8,1.25),("empresas_seg","empresas por segmento",soma(None,"ativas"),.8,1.25),
 ("regiao_cadastur","prestadores no Cadastur",soma(None,"total"),.6,1.6),("regiao_cadastur","leitos no Cadastur",soma(None,"leitos"),.6,1.6),("rs_cadastur","leitos no Estado",soma(None,"leitos"),.6,1.6),
 ("regiao_emprego","empregos em dezembro",soma(None,"dez"),.6,1.6),("emprego_resumo","estoque de empregos",soma(None,"estoque"),.6,1.6),("municipio","populacao",soma(None,"populacao"),.9,1.1),("municipio","PIB",soma(None,"pib_milhoes"),.4,2.5),
 ("egot_perfil","populacao do Estado",soma("series","pop"),.9,1.1),("egot_perfil","PIB do Estado",soma("series","pib"),.4,2.5),("regiao_vocacao","rebanho ovino",soma(None,"ovinos"),.5,1.6)]
class Recusado(ValueError): pass
def carrega(t):
    def nao(x): raise Recusado("numero invalido no arquivo: "+x)
    try: return json.loads(t,parse_constant=nao)
    except json.JSONDecodeError as e: raise Recusado(f"arquivo truncado ou ilegivel ({e.msg})")
def num(v): return isinstance(v,(int,float)) and not isinstance(v,bool)
def folhas(o,p=()):
    """(caminho so com nomes de campo, valor)"""
    if isinstance(o,dict):
        for k,v in o.items(): yield from folhas(v,p if str(k)[:1].isdigit() else (*p,k))
    elif isinstance(o,list):
        for v in o: yield from folhas(v,p)
    else: yield p,o
def series(o):
    """listas de registros com periodo: {nome:{periodo:{campo:soma}}}"""
    R={}
    for n,L in ([("",o)] if isinstance(o,list) else [(k,v) for k,v in o.items() if isinstance(v,list)]):
        c=next((c for c in PERIODO if L and isinstance(L[0],dict) and c in L[0]),None)
        if not c: continue
        S=R[n]=collections.defaultdict(collections.Counter)
        for x in L:
            for k,v in x.items():
                if k!=c and num(v): S[str(x[c])][k]+=v
    return R
def confere(nome,novo,velho,cfg=(),hoje=None,meta=None,meta_velho=None):
    """levanta Recusado com o motivo; velho=None na primeira vez"""
    if not isinstance(novo,(dict,list)) or not novo: raise Recusado("arquivo vazio")
    if velho is None: return
    if type(novo) is not type(velho): raise Recusado("estrutura diferente da esperada")
    if isinstance(velho,dict):
        some=[k for k in velho if k not in novo]
        if len(some)>(.1*len(velho) if len(velho)>=60 else 0): raise Recusado("campos que sumiram: "+", ".join(map(str,some[:5])))
    a,b=[(p,v) for p,v in folhas(velho) if num(v)],[(p,v) for p,v in folhas(novo) if num(v)]
    if any(not math.isfinite(v) for _,v in b): raise Recusado("numero invalido")
    if len(b)<.8*len(a): raise Recusado(f"o arquivo tinha {len(a)} numeros e veio com {len(b)}")
    neg=lambda f:{p for p,v in f if v<0}; campos={p for p,_ in a}
    for p in sorted(neg(b)-neg(a)):
        if p in campos and not any(x in p[-1] for x in("saldo","variacao")): raise Recusado("apareceu valor negativo em "+".".join(p))
    try:
        for i in cfg:
            r=[referencia(m if i.get("referencia_arquivo") else o,i) for o,m in((novo,meta),(velho,meta_velho))]; x,y=map(fim_periodo,r)
            if x<y: raise Recusado(f"{i['nome']}: a referencia voltou no tempo, de {r[1]} para {r[0]}")
            if hoje and x.year>hoje.year+1: raise Recusado(f"{i['nome']}: referencia no futuro, {r[0]}")
        for n,rotulo,f,lo,hi in TOTAIS:
            if n==nome and f(velho) and not lo<=f(novo)/f(velho)<=hi: raise Recusado(f"{rotulo}: o total passou de {f(velho):,.0f} para {f(novo):,.0f}")
        S=series(novo)
        for n,V in series(velho).items():
            N=S.get(n,{}); falta=[p for p in V if p not in N]
            if falta and (not N or max(falta)>min(N)): raise Recusado("periodos que sumiram: "+", ".join(sorted(falta)[:5]))
            if nome in ABERTO: continue
            for p in sorted(V)[:-1]:                       # o periodo mais novo ainda pode ser completado
                for k,v in V[p].items():
                    if p in N and v>=100 and not .7<=N[p][k]/v<=1.4: raise Recusado(f"{k} de {p}: passou de {v:,.0f} para {N[p][k]:,.0f}")
    except (KeyError,TypeError,AttributeError,IndexError) as e: raise Recusado(f"estrutura diferente da esperada ({e!r})")
def anterior(nome,ref="HEAD"):
    r=subprocess.run(["git","show",f"{ref}:site/data/{nome}.json"],cwd=RAIZ,capture_output=True); return r.stdout if r.returncode==0 else None
def main(aceitar=()):
    ind=collections.defaultdict(list); ruim={}
    for f in json.loads((RAIZ/"coleta"/"monitor_fontes.json").read_text(encoding="utf-8")):
        for i in f["indicadores"]: ind[i["arquivo"]].append(i)
    for t in DADOS.glob("*.t"): t.unlink()
    def le(b): return carrega(b.decode("utf-8","replace")) if b is not None else None
    novo=lambda n:(DADOS/(n+".json")).read_bytes() if (DADOS/(n+".json")).exists() else b""
    try: M=(le(novo("meta")),le(anterior("meta")))
    except Recusado as e: M=(None,None); ruim["meta"]=str(e)
    nomes={p.stem for p in DADOS.glob("*.json")}|{Path(x).stem for x in subprocess.run(["git","ls-tree","--name-only","HEAD","site/data/"],cwd=RAIZ,capture_output=True,text=True).stdout.split()}
    for n in sorted(nomes-FORA):
        t,v=novo(n),anterior(n)
        if n in ruim or t==v: continue
        try: confere(n,le(t),le(v),ind[n],datetime.date.today(),*M); print("validado:",n)
        except Recusado as e:
            if n in aceitar and t: print("aceito a pedido, apesar de:",n,e); continue
            ruim[n]=str(e); print(f"::error title=Dado recusado::{n}: {e}")
    if ruim: print("Todos os dados voltam a ultima versao validada.")
    if os.environ.get("GITHUB_STEP_SUMMARY") and ruim:
        with open(os.environ["GITHUB_STEP_SUMMARY"],"a",encoding="utf-8") as f: f.write("## Dados recusados (mantida a versao anterior de todos)\n"+"".join(f"- {n}: {m}\n" for n,m in ruim.items()))
    return ruim
if __name__=="__main__":
    if main(set(os.environ.get("ACEITAR","").replace(","," ").split())): raise SystemExit(1)
