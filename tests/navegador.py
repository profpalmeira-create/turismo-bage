"""Abre os tres paineis em um navegador, em computador e celular, antes de publicar."""
import functools,http.server,os,pathlib,re,sys,threading
from playwright.sync_api import sync_playwright
S=pathlib.Path(__file__).resolve().parents[1]/"site"
PAG={"":("#lista-leituras li","#g-mes svg","#tb-cad tr"),"regiao/":("#lista-leituras li","#g-mapa svg"),"enogastroolivoturismo/":("#lista li","#g-mapa svg","#egot-corpo tr")}
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(H,directory=str(S))); threading.Thread(target=srv.serve_forever,daemon=True).start(); erros=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=["--no-sandbox"],executable_path=os.environ.get("EGOT_CHROMIUM_EXECUTABLE"))
    for w,h in((1280,900),(390,844)):
        for u,sel in PAG.items():
            g=b.new_page(viewport=dict(width=w,height=h)); n=f"/{u} {w}x{h}"
            g.on("pageerror",lambda e,n=n:erros.append(f"{n}: erro de script {e}")); g.on("response",lambda r,n=n:erros.append(f"{n}: {r.status} em {r.url}") if r.status>=400 and "favicon" not in r.url else None)
            g.goto(f"http://127.0.0.1:{srv.server_port}/{u}",wait_until="networkidle")
            for s in sel:
                try: g.wait_for_selector(s,timeout=15000,state="attached")
                except Exception: erros.append(f"{n}: nada apareceu em {s}")
            t=g.evaluate("document.body.innerText"); x=re.search(r".{0,40}\b(NaN|undefined|Infinity|null)\b.{0,20}",t)
            if x: erros.append(f"{n}: texto invalido, {x.group(0)!r}")
            k=g.evaluate("[...document.querySelectorAll('.kp dd,.k b')].filter(e=>e.offsetParent&&(e.textContent.trim()===''||['…','n/d'].includes(e.textContent.trim()))).length")
            if k: erros.append(f"{n}: {k} numeros de destaque sem valor")
            if g.evaluate("document.documentElement.scrollWidth-innerWidth")>1: erros.append(f"{n}: a pagina passa da largura da tela")
            g.close()
    b.close()
print("\n".join(dict.fromkeys(erros)) or f"{2*len(PAG)} aberturas sem erro"); sys.exit(bool(erros))
