"""Teste visual/funcional independente; requer Playwright e Chromium."""
from functools import partial
import os
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass

def main():
    server=ThreadingHTTPServer(("127.0.0.1",0),partial(Handler,directory=str(ROOT/"site")))
    Thread(target=server.serve_forever,daemon=True).start()
    errors=[]
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True,args=["--no-sandbox"],executable_path=os.environ.get("EGOT_CHROMIUM_EXECUTABLE"))
            page=browser.new_page(viewport={"width":1440,"height":1000},accept_downloads=True)
            page.on("pageerror",lambda e:errors.append(str(e)))
            url=f"http://127.0.0.1:{server.server_port}/enogastroolivoturismo/"
            page.goto(url);page.wait_for_function("document.querySelectorAll('#egot-corpo tr').length===38")
            assert page.locator("#egot-mun-a option").count()==497
            assert page.locator("#egot-cab th").count()==5
            page.locator("#egot-grupo").select_option("Produção alimentar (PPM)")
            assert page.locator("#egot-corpo tr").count()==6
            data=page.locator("#egot-corpo").inner_text()
            years=page.locator("#egot-ano-ppm option").all_text_contents()
            assert len(years)==5
            page.locator("#egot-ano-ppm").select_option(years[-1])
            assert years[-1] in page.locator("#egot-corpo").inner_text()
            assert data!=page.locator("#egot-corpo").inner_text()
            page.locator("#egot-mun-c").select_option("")
            assert page.locator("#egot-cab th").count()==4
            with page.expect_download() as d:
                page.locator("#egot-exportar").click()
            assert d.value.suggested_filename=="egot-comparacao-municipal.csv"
            csv=Path(d.value.path()).read_text(encoding="utf-8-sig")
            assert len(csv.splitlines())==13 and "referencia" in csv and years[-1] in csv
            page.locator(".egot-monitor summary").click()
            assert page.locator("#egot-status li").count()>=4
            assert page.locator("#egot-grafico-fonte a").count()==1
            assert "Divulgação:" in page.locator("#egot-grafico-fonte").inner_text()
            assert page.locator("#prov-g-li a").count()>=2
            assert "Última coleta/consulta registrada:" in page.locator("#prov-g-li").inner_text()
            page.locator("#egot-grupo").select_option("Culturas agrícolas (PAM)")
            assert page.locator("#egot-corpo tr").count()==12
            page.locator("#egot-ano-pam").select_option(page.locator("#egot-ano-pam option").last.get_attribute("value"))
            assert page.locator("#egot-grafico-barras .egot-barra-linha").count()==2
            page.evaluate("window.print=()=>{window.__egotPrint=true;window.dispatchEvent(new Event('afterprint'))}")
            page.locator("#egot-imprimir").click()
            assert page.evaluate("window.__egotPrint")
            page.locator("#egot-grupo").select_option("")
            assert page.locator("#egot-corpo tr").count()==38
            assert page.locator("#cat-lista article").count()==9
            page.locator("#cat-proxima").click()
            assert "Página 2 de 5" in page.locator("#cat-pagina").inner_text()
            assert page.locator("#cat-total").inner_text()=="38"
            assert page.locator("#cat-escopo").inner_text()=="32 / 6"
            page.locator("#cat-busca").fill("mel")
            assert page.locator("#cat-lista article").count()==2
            assert "Divulgação: Anual" in page.locator("#cat-lista").inner_text()
            page.locator("#cat-busca").fill("")
            page.locator("#cat-grupo").select_option("Empresas e empregos turísticos (recorte regional)")
            assert page.locator("#cat-lista article").count()==6
            assert "22 municípios" in page.locator("#cat-lista").inner_text()
            page.locator("#cat-grupo").select_option("")
            with page.expect_download() as d:
                page.locator("#cat-exportar").click()
            import json
            catalogo=json.loads(Path(d.value.path()).read_text())
            assert len(catalogo["indicadores"])==38
            assert len(catalogo["recorte_regional_codigos_ibge"])==22
            page.set_viewport_size({"width":390,"height":844})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"),"Overflow horizontal da página"
            assert page.locator("#egot-mun-a").is_visible()
            # Simular fontes não carregadas: não exibir uma falsa cobertura de 0%.
            falha=browser.new_page(viewport={"width":390,"height":844})
            falha.route("**/data/rs_cadastur.json*",lambda route:route.abort())
            falha.route("**/data/status_fontes.json*",lambda route:route.abort())
            falha.goto(url)
            falha.wait_for_function("document.querySelectorAll('#cat-lista article').length>0")
            assert "Cadastur estadual" in falha.locator("#cat-status").inner_text()
            assert "Monitoramento indisponível" in falha.locator("#cat-status").inner_text()
            falha.locator("#cat-lacuna").select_option("indisponivel")
            assert falha.locator("#cat-lista article").count()==4
            assert falha.locator("#cat-lista progress").count()==0
            assert "Cobertura não calculada" in falha.locator("#cat-lista").inner_text()
            falha.close()
            parcial=browser.new_page()
            parcial.route("**/data/egot_alimentos.json*",lambda route:route.abort())
            parcial.route("**/data/regiao_emprego.json*",lambda route:route.abort())
            parcial.goto(url)
            parcial.wait_for_function("document.querySelector('#cat-total').textContent==='38'")
            assert parcial.locator("#egot-corpo tr").count()==38
            assert "PPM" in parcial.locator("#cat-status").inner_text()
            assert "Emprego regional" in parcial.locator("#cat-status").inner_text()
            parcial.locator("#cat-lacuna").select_option("indisponivel")
            assert "10 de 38" in parcial.locator("#cat-status").inner_text()
            parcial.locator("#egot-grupo").select_option("Produção alimentar (PPM)")
            assert parcial.locator("#egot-corpo tr").count()==6
            assert "Fonte indisponível" in parcial.locator("#egot-corpo").inner_text()
            parcial.close()
            sem_municipios=browser.new_page()
            sem_municipios.route("**/data/rs_municipios.json*",lambda route:route.abort())
            sem_municipios.goto(url)
            sem_municipios.wait_for_function("document.querySelector('#cat-status').textContent.includes('Catálogo indisponível')")
            assert sem_municipios.locator("#egot-mun-a").is_disabled()
            assert sem_municipios.locator("#cat-exportar").is_disabled()
            sem_municipios.close()
            assert not errors,errors
            browser.close()
        print("Interface EGOT desktop/mobile: 38 indicadores, seleção anual, exportação e fontes OK")
    finally:server.shutdown()
if __name__=="__main__":main()
