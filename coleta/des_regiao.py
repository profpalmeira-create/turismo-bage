"""Recorte do painel de desenvolvimento: os 42 municipios dos COREDEs Campanha, Fronteira Oeste e Sul.
(codigo IBGE, nome, COREDE, associacao de municipios).
COREDEs: planos estrategicos 2015-2030 publicados pela Secretaria de Planejamento do RS (planejamento.rs.gov.br).
Associacoes: planilha de ICMS da Famurs de junho de 2026 (famurs.com.br/uploads/midia/51367)."""
import json,time,urllib.request
def _l(t): return [x.strip() for x in t.split("|")]
COREDE={"Campanha":_l("Aceguá|Bagé|Caçapava do Sul|Candiota|Dom Pedrito|Hulha Negra|Lavras do Sul"),
"Fronteira Oeste":_l("Alegrete|Barra do Quaraí|Itacurubi|Itaqui|Maçambará|Manoel Viana|Quaraí|Rosário do Sul|Santa Margarida do Sul|Sant'Ana do Livramento|São Borja|São Gabriel|Uruguaiana"),
"Sul":_l("Amaral Ferrador|Arroio do Padre|Arroio Grande|Canguçu|Capão do Leão|Cerrito|Chuí|Herval|Jaguarão|Morro Redondo|Pedras Altas|Pedro Osório|Pelotas|Pinheiro Machado|Piratini|Rio Grande|Santa Vitória do Palmar|Santana da Boa Vista|São José do Norte|São Lourenço do Sul|Tavares|Turuçu")}
ASSOC={"Assudoeste":COREDE["Campanha"],"Amfro":[m for m in COREDE["Fronteira Oeste"] if m not in("São Borja","Itacurubi")],
"Azonasul":[m for m in COREDE["Sul"] if m!="Tavares"],"AMM (Missões)":["São Borja","Itacurubi"]}
# recorte principal: COREDEs Campanha e Fronteira Oeste completos, mais os quatro do COREDE Sul que ja estao no painel de turismo
PAMPA=COREDE["Campanha"]+COREDE["Fronteira Oeste"]+["Jaguarão","Pedras Altas","Pinheiro Machado","Piratini"]
TODOS=[m for v in COREDE.values() for m in v]
assert [len(v) for v in COREDE.values()]==[7,13,22] and len(PAMPA)==24 and len(set(TODOS))==42
CORR={m:c for c,v in COREDE.items() for m in v}; ASS={m:a for a,v in ASSOC.items() for m in v}
def abre(u,dados=None,cab=None,t=6,espera=8,limite=180):
    for k in range(t):
        try: return urllib.request.urlopen(urllib.request.Request(u,data=dados,headers={"User-Agent":"Mozilla/5.0",**(cab or {})}),timeout=limite).read()
        except Exception as e: erro=e; time.sleep(espera*(k+1))
    raise SystemExit(f"{u[:120]}: {erro!r}")
def js(u,**k): return json.loads(abre(u,**k))
COD={'4300034': 'Aceguá', '4301602': 'Bagé', '4302808': 'Caçapava do Sul', '4304358': 'Candiota', '4306601': 'Dom Pedrito', '4309654': 'Hulha Negra', '4311502': 'Lavras do Sul', '4300406': 'Alegrete', '4301875': 'Barra do Quaraí', '4310553': 'Itacurubi', '4310603': 'Itaqui', '4311718': 'Maçambará', '4311759': 'Manoel Viana', '4315305': 'Quaraí', '4316402': 'Rosário do Sul', '4316972': 'Santa Margarida do Sul', '4317103': "Sant'Ana do Livramento", '4318002': 'São Borja', '4318309': 'São Gabriel', '4322400': 'Uruguaiana', '4300638': 'Amaral Ferrador', '4301073': 'Arroio do Padre', '4301305': 'Arroio Grande', '4304507': 'Canguçu', '4304663': 'Capão do Leão', '4305124': 'Cerrito', '4305439': 'Chuí', '4307104': 'Herval', '4311007': 'Jaguarão', '4312450': 'Morro Redondo', '4314175': 'Pedras Altas', '4314209': 'Pedro Osório', '4314407': 'Pelotas', '4314506': 'Pinheiro Machado', '4314605': 'Piratini', '4315602': 'Rio Grande', '4317301': 'Santa Vitória do Palmar', '4317004': 'Santana da Boa Vista', '4318507': 'São José do Norte', '4318804': 'São Lourenço do Sul', '4321352': 'Tavares', '4322327': 'Turuçu'}
RFB={"1118":"Aceguá","8531":"Bagé","8555":"Caçapava do Sul","6083":"Candiota","8629":"Dom Pedrito","6085":"Hulha Negra","8731":"Lavras do Sul","8507":"Alegrete","0956":"Barra do Quaraí","7397":"Itacurubi","8713":"Itaqui","0994":"Maçambará","6079":"Manoel Viana","8809":"Quaraí","8831":"Rosário do Sul","1168":"Santa Margarida do Sul","8845":"Sant'Ana do Livramento","8863":"São Borja","8869":"São Gabriel","8951":"Uruguaiana","8493":"Amaral Ferrador","1122":"Arroio do Padre","8525":"Arroio Grande","8587":"Canguçu","8973":"Capão do Leão","0966":"Cerrito","0968":"Chuí","8639":"Herval","8721":"Jaguarão","7385":"Morro Redondo","1156":"Pedras Altas","8787":"Pedro Osório","8791":"Pelotas","8793":"Pinheiro Machado","8795":"Piratini","8815":"Rio Grande","8849":"Santa Vitória do Palmar","8843":"Santana da Boa Vista","8873":"São José do Norte","8879":"São Lourenço do Sul","8971":"Tavares","1020":"Turuçu"}
assert set(COD.values())==set(RFB.values())==set(TODOS)
SETORES=["Agropecuária e extração","Indústria","Energia, água e saneamento","Construção","Comércio e oficinas","Transporte e logística","Alojamento e alimentação","Serviços às empresas","Educação e saúde","Outros serviços"]
def setor(c):
    """Subclasse CNAE 2 (7 digitos) para um dos dez grupos do painel."""
    d=int(c[:2])
    return SETORES[0 if d<10 else 1 if d<34 else 2 if d<41 else 3 if d<45 else 4 if d<48 else 5 if d<55 else 6 if d<58 else 7 if d<84 else 8 if d in(85,86,87,88) else 9]
