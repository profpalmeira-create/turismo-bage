# Turismo de Bagé em dados

Site estático com indicadores do turismo de Bagé (RS), atualizado por GitHub Actions a partir de fontes públicas.

| Fonte | Script | Ritmo da fonte |
|---|---|---|
| Receita Federal, Dados Abertos do CNPJ | `coleta/cnpj.py` | mensal |
| Ministério do Trabalho, Novo Caged | `coleta/caged.py` | mensal |
| Ministério do Turismo, Cadastur | `coleta/cadastur.py` | trimestral |
| IBGE, Sidra | `coleta/ibge.py` | anual |

A rotina roda toda terça-feira e só baixa bases novas. Para rodar na hora: aba **Actions**, "Atualizar dados e publicar o site", **Run workflow**.
Se uma fonte falhar, o site mantém o último dado dela e a execução aparece com erro.

Antes da primeira publicação: **Settings > Pages > Source: GitHub Actions**.

O site publica apenas totais. Os arquivos brutos ficam em `raw/`, que não vai para o repositório.
