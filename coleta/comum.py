"""Funcoes e constantes comuns. As 59 atividades sao a lista de ACTs do Ministerio do Turismo/IBGE/Ipea (RIET 2008/OMT)."""
import json,os
RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DADOS=os.path.join(RAIZ,"site","data"); RAW=os.path.join(RAIZ,"raw")
ACTS=set("5510801 5510802 5590601 5590602 5590603 5590699 5611201 5611202 5611203 5611204 5611205 5612100 4950700 4922101 4922102 4922103 4923001 4923002 4929901 4929902 4929903 4929904 4929999 5011402 5012202 5022001 5022002 5091201 5091202 5099801 5099899 5111100 5112901 5112999 7711000 7911200 7912100 7990200 9001901 9001902 9001903 9001904 9001905 9001999 9102301 9103100 7721700 9200301 9200302 9200399 9319101 9319199 9321200 9329801 9329802 9329803 9329804 9329899 8230001".split())
assert len(ACTS)==59
def segmento(c):
    if c[:2]=="55": return "Hospedagem"
    if c=="5611201": return "Restaurantes"
    if c in("5611202","5611204","5611205"): return "Bares e bebidas"
    if c in("5611203","5612100"): return "Lanchonetes e ambulantes"
    if c[:2] in("49","50","51"): return "Transporte de passageiros"
    if c=="7711000": return "Locação de veículos"
    if c[:2]=="79": return "Agências e operadoras"
    if c[:2] in("90","91"): return "Cultura e atrações"
    if c=="8230001": return "Eventos e feiras"
    return "Esporte e lazer"
SEGMENTOS=sorted({segmento(c) for c in ACTS})
MESES="jan fev mar abr mai jun jul ago set out nov dez".split()
def grava(nome,obj):
    os.makedirs(DADOS,exist_ok=True); p=os.path.join(DADOS,nome+".json")
    with open(p+".t","w",encoding="utf-8") as f: json.dump(obj,f,ensure_ascii=False,indent=0)
    os.replace(p+".t",p)
def le(nome,padrao=None):
    try:
        with open(os.path.join(DADOS,nome+".json"),encoding="utf-8") as f: return json.load(f)
    except FileNotFoundError: return padrao
def meta(**k):
    m=le("meta",{}); m.update(k); grava("meta",m)

def periodo(a,m): return f"jan a {MESES[m-1]}" if m>1 else "jan"
def mediana(v):
    v=sorted(v); n=len(v); return None if not n else (v[n//2] if n%2 else (v[n//2-1]+v[n//2])/2)
import unicodedata as _u
def sem(s): return _u.normalize("NFD",str(s)).encode("ascii","ignore").decode().upper().strip()
