"""Vendas de vinhos e derivados declaradas pelas vinicolas do RS (Sisdevin, Secretaria da Agricultura), por mes, em litros.
Venda = venda + venda interna, menos devolucao. Transferencia entre matriz e filial fica fora, para nao contar duas vezes."""
import collections,csv,html,json,os,re,subprocess
from comum import grava,meta,le,MESES
BASE="https://www.agricultura.rs.gov.br"; ANO0=2025   # em 2024 os arquivos tem formatos diferentes
M="janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()
get=lambda u:subprocess.run(["curl","-sL","--retry","3","-m","120",u],capture_output=True).stdout
def grupo(p,c):
    if "spumante" in c: return "espumante"
    if p=="Vinho" and c=="Fino": return "fino"
    if p=="Vinho" and c=="de Mesa": return "mesa"
    if p=="Suco de Uva" and c=="Integral": return "suco"
def le_mes(b):
    t=b.decode("utf-8-sig","ignore") if b"\xc3" in b[:3000] else b.decode("latin1")
    rs=list(csv.reader(t.splitlines(),delimiter=";")); i=next(j for j,r in enumerate(rs) if "PRODUTO" in r and "VOLUME" in r); H=rs[i]; v=collections.Counter(); ruim=0
    for r in rs[i+1:]:
        d=dict(zip(H,r)); g=grupo(d.get("PRODUTO",""),d.get("CLASSE",""))
        if not g: continue
        x=d["VOLUME"]
        try: x=float(x.replace(".","").replace(",",".")) if "," in x else float(x)
        except ValueError: ruim+=1; continue
        if d.get("UNIDADE_MEDIDA") not in("Litro","Litros"): ruim+=1; continue
        o=d["OPERACAO"]
        if o.startswith("Venda") and d["UF_ORIGEM"]=="RS": v[g]+=x
        elif o.startswith("Entrada Devolu"): v[g]-=x
    return {k:round(v[k]) for k in("fino","espumante","mesa","suco")},ruim
def main():
    s=get(BASE+"/dados-uvas-vinhos").decode("utf-8","ignore"); A={}
    for h,t in re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>',s,re.S):
        t=re.sub(r"\s+"," ",html.unescape(re.sub("<[^>]+>"," ",t))).strip(); m=re.match(r"Dados SISDEVIN - (\S+) (20\d\d)$",t)
        if m and m[1].lower() in M and int(m[2])>=ANO0 and h.endswith(".csv"): A[f"{m[2]}-{M.index(m[1].lower())+1:02}"]=h if h.startswith("http") else BASE+h
    if len(A)<12: raise SystemExit("lista de arquivos do Sisdevin nao encontrada: nada foi publicado")
    J=le("vinho_vendas",{"meses":[]}); tem={r["mes"]:r for r in J["meses"]}; ult=sorted(A)[-3:]   # meses antigos ja lidos nao mudam; os tres ultimos sao relidos
    for k in sorted(A):
        if k in tem and k not in ult: continue
        v,ruim=le_mes(get(A[k]))
        if ruim>20 or not v["mesa"]: raise SystemExit(f"{k}: arquivo com problema ({ruim} linhas)")
        tem[k]=dict(mes=k,**v); print(k,v,ruim)
    L=[tem[k] for k in sorted(tem)]; u=L[-1]["mes"]
    grava("vinho_vendas",dict(ate=u,meses=L)); meta(sisdevin_ate=f"{MESES[int(u[5:])-1]}/{u[:4]}")
if __name__=="__main__": main()
