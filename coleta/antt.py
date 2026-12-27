"""Fretamento interestadual e internacional (ANTT, dados abertos): viagens e passageiros por tempo de parada na regiao.
Cada licenca traz os trechos com hora de chegada e de saida. Parada: menos de 1 h (passagem), de 1 a 8 h (visita) e 8 h ou mais (pernoite,
a mesma faixa usada pelo Observatorio de Turismo do RS). Viagens que saem do proprio territorio nao contam como chegada a ele.
So totais por municipio e mes sao gravados: empresa, contratante e placa nunca saem do arquivo original."""
import collections,csv,datetime,json,os,re,subprocess,sys,time
from comum import MESES,RAW,grava,le,meta,sem
from regiao import APATUR,IBGE
INICIO=2025; VERSAO=1; API="https://dados.antt.gov.br/api/3/action/package_show?id=sisaut-nacional-internacional"
ch=lambda s:sem(s).replace("'","").replace("SANT ANA","SANTANA"); K={ch(n):n for n in IBGE.values()}; K["SANTANA DO LIVRAMENTO"]="Sant'Ana do Livramento"; APA=set(APATUR)
def dt(s):
    try: return datetime.datetime.strptime(s.strip()[:19],"%d/%m/%Y %H:%M:%S")
    except ValueError: return None
def parada(v,S):
    """maior permanencia continua, em horas, dentro do conjunto S de municipios; None se a viagem nao para nele"""
    mx=ent=None
    for a,b in zip(v,v[1:]+[None]):
        if a["_m"] not in S: ent=None; continue
        ent=ent or dt(a["data_hora_chegada_final_trecho"]); s=dt(b["data_hora_partida_inicio_trecho"]) if b else None
        h=(s-ent).total_seconds()/3600 if s and ent else 0; mx=h if mx is None else max(mx,h)
    return mx
faixa=lambda h:"n" if h>=8 else "d" if h>=1 else "x"
def processa(f):
    g=collections.defaultdict(list); fora=0
    with open(f,encoding="latin1",newline="") as h:
        for r in csv.DictReader(h,delimiter=";"):
            if None in r or not (r["sequencia_trecho"] or "").strip().isdigit(): fora+=1; continue
            r["_m"]=K.get(ch(r["municipio_final_trecho"])) if r["UF_final_trecho"]=="RS" else None; g[r["numero_licenca_viagem"]].append(r)
    if len(g)<5000: raise RuntimeError(f"so {len(g)} licencas em {f}")
    dias=collections.Counter(v[0]["data_inicio_viagem"][:2] for v in g.values()); C=collections.defaultdict(collections.Counter); O=collections.defaultdict(collections.Counter)
    grupos={"Região":set(K.values()),"Apatur":APA}
    for v in g.values():
        v.sort(key=lambda r:int(r["sequencia_trecho"])); vis={r["_m"] for r in v if r["_m"]}
        if not vis: continue
        uf=v[0]["uf_município_origem"].strip(); org=K.get(ch(v[0]["municipio_origem"])) if uf=="RS" else None; p=int(float(v[0]["total_passageiros"] or 0))
        for nome,S in [*grupos.items(),*((m,{m}) for m in vis)]:
            if org in S: continue
            h=parada(v,S)
            if h is None: continue
            k=faixa(h); C[nome]["v"+k]+=1; C[nome]["p"+k]+=p
            if k!="x" and (nome in grupos or nome=="Bagé"): O[nome][uf or "Exterior"]+=p
    ult=max(int(d) for d in dias); med=sum(dias.values())/ult; fim=[dias[f"{d:02d}"] for d in range(26,31)]
    return dict(licencas=len(g),parcial=sum(fim)/5<.45*med,c={k:dict(x) for k,x in C.items()},o={k:dict(x) for k,x in O.items()},descartadas=fora)
def situacao(hoje):
    """diz se a falha ja deixa algum mes fechado de fora, para o aviso nao assustar nem esconder atraso"""
    ms=(le("fretamento_mes") or {}).get("meses",{}); a,m=(hoje.year,hoje.month-1) if hoje.month>1 else (hoje.year-1,12)
    if f"{a}-{m:02d}" in ms: return f"nenhum mes fechado em falta (ultimo: {max(ms)})"
    return f"falta {a}-{m:02d} (ultimo: {max(ms) if ms else 'nenhum'}); rodar coleta/antt.py fora do GitHub"
def lista_recursos():
    """Repete falhas de transporte, HTTP e respostas invalidas sem alterar dados locais.
    Em dez/2026 o portal recusava a conexao das maquinas do GitHub (curl 7): repetir nao resolve esse caso, so as falhas passageiras."""
    causa=""
    for tentativa in range(4):
        try:
            resposta=subprocess.run(
                ["curl","-sS","--fail","--connect-timeout","15","-m","90",API],
                capture_output=True,check=True)
            pacote=json.loads(resposta.stdout)
            recursos=pacote["result"]["resources"]
            if pacote.get("success") is not True or not isinstance(recursos,list) or not recursos:
                raise ValueError("resposta CKAN sem recursos validos")
            if not any(isinstance(r,dict) and isinstance(r.get("url"),str)
                       and r["url"].endswith(".csv") for r in recursos):
                raise ValueError("catalogo CKAN sem CSV")
            return recursos
        except (subprocess.CalledProcessError,ValueError,KeyError,TypeError,AttributeError) as erro:
            causa=(erro.stderr or b"").decode("utf-8","ignore").strip() if isinstance(erro,subprocess.CalledProcessError) else ""
            causa=" ".join((causa or f"{type(erro).__name__}: {erro}").split())[:200]
            print(f"ANTT: tentativa {tentativa+1}/4 falhou: {causa}",file=sys.stderr,flush=True)
            if tentativa<3: time.sleep(5*2**tentativa)
    print(f"::warning title=ANTT::{causa} | {situacao(datetime.date.today())}",flush=True)      # aparece no resumo da execucao, sem abrir o registro
    raise SystemExit("portal da ANTT sem resposta valida; o site mantem os ultimos dados")
def main():
    if len(sys.argv)<2:
        j=lista_recursos()
    else: j=json.load(open(os.path.join(sys.argv[1],"lista.json")))      # pasta com arquivos ja baixados
    hoje=datetime.date.today(); g=le("fretamento_mes") or {}
    if g.get("versao")!=VERSAO: g=dict(versao=VERSAO,meses={})
    os.makedirs(RAW,exist_ok=True)
    for x in j:
        m=re.search(r"(Jan|Fev|Mar|Abr|Mai|Jun|Jul|Ago|Set|Out|Nov|Dez)(20\d\d)$",x["name"])
        if not m or not x["url"].endswith(".csv") or int(m[2])<INICIO: continue
        am=f"{m[2]}-{MESES.index(m[1].lower())+1:02d}"
        if am>=f"{hoje:%Y-%m}" or g["meses"].get(am,{}).get("arquivo")==x["last_modified"]: continue      # mes em curso ainda incompleto; mes ja lido
        f=os.path.join(RAW,"antt.csv") if len(sys.argv)<2 else os.path.join(sys.argv[1],m[1]+m[2]+".csv")
        if len(sys.argv)<2: subprocess.run(["curl","-sS","--fail","--retry","4","-m","900","-o",f,x["url"]],check=True)
        g["meses"][am]=dict(arquivo=x["last_modified"],**processa(f)); print(am,g["meses"][am]["licencas"],"parcial" if g["meses"][am]["parcial"] else "",flush=True); grava("fretamento_mes",g)
        if len(sys.argv)<2: os.remove(f)
    ms=sorted(g["meses"]); u=ms[-1]; y,k=u.split("-"); d12=ms[-12:]; at=[a for a in ms if a[:4]==y and a<=u]; an=[f"{int(y)-1}{a[4:]}" for a in at]
    def som(l,n):
        c=collections.Counter()
        for a in l: c.update(g["meses"].get(a,{}).get("c",{}).get(n,{}))
        return {z:c[z] for z in("vx","vd","vn","px","pd","pn")}
    nomes=["Região","Apatur",*IBGE.values()]
    def org(n):
        c=collections.Counter()
        for a in d12: c.update(g["meses"][a]["o"].get(n,{}))
        return [dict(uf=q,p=v) for q,v in c.most_common(8)]
    grava("fretamento",dict(serie=[dict(mes=a,territorio=n,parcial=g["meses"][a]["parcial"],**{z:g["meses"][a]["c"].get(n,{}).get(z,0) for z in("vx","vd","vn","px","pd","pn")}) for n in("Região","Apatur","Bagé") for a in ms],
        doze=[dict(territorio=n,**som(d12,n)) for n in nomes],ano=[dict(territorio=n,atual=som(at,n),anterior=som(an,n)) for n in nomes],origem={n:org(n) for n in("Região","Apatur","Bagé")}))
    t=lambda a:f"{MESES[int(a[5:])-1]}/{a[:4]}"
    meta(antt_de=t(d12[0]),antt_ate=t(u),antt_periodo=f"jan a {MESES[int(k)-1]}" if k!="01" else "jan",antt_ano=y,antt_ano_ant=str(int(y)-1),antt_parcial=", ".join(t(a) for a in ms if g["meses"][a]["parcial"])); print(som(d12,"Região"),som(d12,"Bagé"))
if __name__=="__main__": main()
