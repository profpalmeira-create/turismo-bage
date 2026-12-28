# Pampa em Números

Site estático com indicadores do turismo em Bagé e em 22 municípios da Campanha e da Fronteira gaúcha, e do setor de enogastroolivoturismo no Rio Grande do Sul, atualizado por GitHub Actions a partir de fontes públicas.

Três painéis, uma coleta: `site/index.html` (Bagé), `site/regiao/index.html` (Campanha, Pampa e Fronteira) e `site/enogastroolivoturismo/index.html` (Enogastroolivoturismo).

| Fonte | Script | Ritmo da fonte |
|---|---|---|
| Receita Federal, Dados Abertos do CNPJ | `coleta/cnpj.py` | mensal |
| Ministério do Trabalho, Novo Caged | `coleta/caged.py` | mensal |
| Ministério do Trabalho, RAIS Vínculos | `coleta/rais.py` | anual (mudar `ANO` quando sair a nova base) |
| Ministério do Turismo (chegadas), Banco Central e Anac | `coleta/fronteira.py` | mensal |
| Ministério do Turismo, Cadastur | `coleta/cadastur.py`, `coleta/cadastur_rs.py` (todo o Estado) e `coleta/cadastur_serie.py` (Bagé desde 2019, por categoria e tipo de hospedagem) | trimestral |
| Ministério do Turismo, Mapa do Turismo Brasileiro | `coleta/mapatur.py` | contínuo (categoria, notas e respostas dos municípios) |
| Ministério do Turismo, Fungetur | `coleta/fungetur.py` | periódico, um arquivo por ano |
| ANTT, licenças de fretamento | `coleta/antt.py` | mensal |
| DEE-RS, valor adicionado do turismo | `coleta/valor.py` | anual |
| IBGE, índice de atividades turísticas (PMS) | `coleta/iatur.py` | mensal |
| IBGE, Sidra (população, PIB, olivais, vinhedos, ovinos) | `coleta/ibge.py` | anual |
| IBGE, Produção Agrícola Municipal (olivais e vinhedos de todo o Estado) | `coleta/egot.py` | anual |
| Secretaria da Agricultura do RS, Sisdevin (vendas de vinhos e derivados) | `coleta/sisdevin.py` | mensal |
| Secretaria da Agricultura do RS e Ibraoliva (publicações do setor) | `coleta/setor_fixo.py` | sem calendário fixo; rodar à mão quando sair edição nova |

Antes de publicar, `coleta/valida_dados.py` compara os dados novos com a última versão validada e `tests/navegador.py` abre os três painéis em computador e celular. Dado que não passa não sai: o site segue na última versão validada, e a execução aparece com erro. Mudança grande e verdadeira, depois de conferida, passa com o nome do arquivo em **aceitar**. Alterar a página só testa e republica, sem coletar.

A rotina roda às terças e sextas e só baixa bases novas. Para rodar na hora: aba **Actions**, "Atualizar dados e publicar o site", **Run workflow**.
Se uma fonte falhar, o site mantém o último dado dela e a execução aparece com erro.

Antes da primeira publicação: **Settings > Pages > Source: GitHub Actions**.

O site publica apenas totais. Os arquivos brutos ficam em `raw/`, que não vai para o repositório.

## Autoria

Elaborado por Eduardo Mauch Palmeira, Economista, Corecon-RS nº 6518, Enogastroolivoturismo.

Estudo dirigido elaborado pelo economista Eduardo Mauch Palmeira, baseado em dados públicos, solicitado pela Instância de Governança Regional Pampa Gaúcho de Turismo (APATUR).

## Direitos e uso

© 2026 Eduardo Mauch Palmeira. Todos os direitos reservados. O repositório é público para consulta, não é código aberto. É permitido citar, com indicação da autoria, do endereço do painel e da fonte oficial; reprodução, adaptação ou uso em produto ou serviço dependem de autorização prévia e por escrito. Condições completas em [LICENSE](LICENSE).
