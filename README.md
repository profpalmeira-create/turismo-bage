# Pampa em Números

Site estático com indicadores do turismo em Bagé e em 22 municípios da Campanha e da Fronteira gaúcha, atualizado por GitHub Actions a partir de fontes públicas.

Dois painéis, uma coleta: `site/index.html` (Bagé) e `site/regiao/index.html` (Campanha, Pampa e Fronteira).

| Fonte | Script | Ritmo da fonte |
|---|---|---|
| Receita Federal, Dados Abertos do CNPJ | `coleta/cnpj.py` | mensal |
| Ministério do Trabalho, Novo Caged | `coleta/caged.py` | mensal |
| Ministério do Trabalho, RAIS Vínculos | `coleta/rais.py` | anual (mudar `ANO` quando sair a nova base) |
| Ministério do Turismo (chegadas), Banco Central e Anac | `coleta/fronteira.py` | mensal |
| Ministério do Turismo, Cadastur | `coleta/cadastur.py` | trimestral |
| Ministério do Turismo, Mapa do Turismo Brasileiro | `coleta/mapatur.py` | contínuo (categoria, notas e respostas dos municípios) |
| Ministério do Turismo, Fungetur | `coleta/fungetur.py` | periódico, um arquivo por ano |
| ANTT, licenças de fretamento | `coleta/antt.py` | mensal |
| DEE-RS, valor adicionado do turismo | `coleta/valor.py` | anual |
| IBGE, índice de atividades turísticas (PMS) | `coleta/iatur.py` | mensal |
| IBGE, Sidra (população, PIB, olivais, vinhedos, ovinos) | `coleta/ibge.py` | anual |

### Painel de desenvolvimento

`site/desenvolvimento/index.html`: 42 municípios dos COREDEs Campanha, Fronteira Oeste e Sul, com recortes por COREDE e por associação de municípios (`coleta/des_regiao.py`).

| Fonte | Script | Ritmo da fonte |
|---|---|---|
| IBGE: PIB, população, Censo 2022, Cadastro Central de Empresas, PAM, PPM | `coleta/des_ibge.py` | anual |
| Receita Federal, CNPJ, todos os setores | `coleta/des_cnpj.py` | mensal |
| Ministério do Trabalho, Novo Caged, todos os setores | `coleta/des_caged.py` | mensal |
| MDIC, Comex Stat por município | `coleta/des_comex.py` | mensal |
| Banco Central, Estban | `coleta/des_credito.py` | mensal |
| Tesouro Nacional, Siconfi (contas anuais) | `coleta/des_fiscal.py` | anual |
| Aneel, Siga | `coleta/des_energia.py` | mensal |
| DEE-RS (Idese) e MDS (Cadastro Único) | `coleta/des_social.py` | anual e mensal |

A rotina roda às terças e sextas e só baixa bases novas. Para rodar na hora: aba **Actions**, "Atualizar dados e publicar o site", **Run workflow**.
Se uma fonte falhar, o site mantém o último dado dela e a execução aparece com erro.

Antes da primeira publicação: **Settings > Pages > Source: GitHub Actions**.

O site publica apenas totais. Os arquivos brutos ficam em `raw/`, que não vai para o repositório.

## Autoria

Elaborado por Eduardo Mauch Palmeira, Economista, Enogastroolivoturismo.

Estudo dirigido elaborado pelo economista Eduardo Mauch Palmeira, baseado em dados públicos, solicitado pela Instância de Governança Regional Pampa Gaúcho de Turismo (APATUR).
