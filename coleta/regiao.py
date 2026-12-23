"""Recorte regional: 19 municipios da Campanha, do Pampa e da faixa de fronteira.
(codigo IBGE, codigo Receita, nome, grupo). Grupos: regioes turisticas Pampa Gaucho e Fronteira, mais municipios vizinhos."""
M=[("4301602","8531","Bagé","Pampa Gaúcho"),("4300034","1118","Aceguá","Vizinhos"),("4309654","6085","Hulha Negra","Vizinhos"),("4304358","6083","Candiota","Pampa Gaúcho"),
("4306601","8629","Dom Pedrito","Pampa Gaúcho"),("4311502","8731","Lavras do Sul","Pampa Gaúcho"),("4302808","8555","Caçapava do Sul","Pampa Gaúcho"),("4314506","8793","Pinheiro Machado","Pampa Gaúcho"),
("4317103","8845","Sant'Ana do Livramento","Pampa Gaúcho"),("4316402","8831","Rosário do Sul","Vizinhos"),("4315305","8809","Quaraí","Fronteira"),("4318309","8869","São Gabriel","Fronteira"),
("4300406","8507","Alegrete","Fronteira"),("4311759","6079","Manoel Viana","Fronteira"),("4301875","0956","Barra do Quaraí","Fronteira"),("4322400","8951","Uruguaiana","Fronteira"),
("4310603","8713","Itaqui","Fronteira"),("4318002","8863","São Borja","Vizinhos"),("4311007","8721","Jaguarão","Vizinhos")]
assert len({m[0] for m in M})==len({m[1] for m in M})==19
RFB={r:n for _,r,n,_ in M}; CAGED={i[:6]:n for i,_,n,_ in M}; IBGE={i:n for i,_,n,_ in M}; GRUPO={n:g for *_,n,g in M}
# cidades com divisa internacional onde a legislacao de lojas francas (free shops) se aplica: ver pagina "Sobre"
