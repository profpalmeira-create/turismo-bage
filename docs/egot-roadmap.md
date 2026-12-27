# Observatório EGOT — plano de desenvolvimento

Objetivo: organizar indicadores territoriais confiáveis, comparáveis e úteis à tomada de decisão, começando pelos 497 municípios do Rio Grande do Sul. A proposta é independente, de autoria de Eduardo Mauch Palmeira, e utiliza bases públicas com indicação de procedência. Não se trata de um sistema oficial.

## Entrega inicial: comparação territorial
- Seleção de até três municípios, filtro temático e tabela com 18 indicadores, incluindo seis da produção alimentar.
- Exportação CSV com código IBGE, unidade, valor, situação, fonte, referência e endereço da fonte.
- Informação ausente é distinta de zero observado; a fonte pode estar indisponível.
- Status de coleta mostra o último registro da rotina, não a data de publicação da fonte.
- Preservação dos painéis e rotinas existentes.

## Segunda entrega experimental — produção alimentar
- PPM/IBGE tabela 74: leite, mel de abelha e ovos de galinha (quantidade e valor nominal, cinco anos).
- Cobertura dos 497 municípios e total estadual; verificação de símbolos, unidades, duplicidade, completude e consistência com os agregados.
- A coleta experimental é executável com `python coleta/egot_alimentos.py --output site/data/egot_alimentos.json`; ainda não integra o agendamento de produção.
- Comparação por ano PPM, distinta das referências das demais bases.

## Próximas entregas (propostas, não disponíveis ainda)
1. Catálogo de indicadores com documentação de definição, universo, unidade, data de referência e periodicidade, revisão e licenciamento.
2. Estender as bases públicas: produção de leite, mel, frutas e outros alimentos (IBGE/PAM/PPM), empresas por CNAE (Receita Federal), empregos formais (RAIS/Novo Caged), turismo (Cadastur). Validar as tabelas, classificações e licenças antes de automatizar.
3. Séries, comparações intertemporais, normalizações por população e escala econômica, percentuais de variação e recortes regionais. Não apresentar rankings quando os denominadores ou a cobertura não forem comparáveis.
4. Inventário de experiências e produtores: adesão mediante verificação de oferta turística, revisão editorial, consentimento para dados não públicos. Separar produção, oferta turística, demanda e impacto econômico.
5. Relatórios exportáveis e alertas de disponibilidade de novas bases. Qualquer componente comercial deve diferenciar conteúdo editorial, análise e publicidade.

## Portões de qualidade
- Documentar a fonte e o período de cada indicador, sem extrapolar ou estimar números ausentes.
- Classificar os estados: disponível, não informado, não aplicável, fonte indisponível.
- Evitar somar estabelecimentos de universos diferentes e duplicar identificadores.
- Verificar cobertura municipal e consistência de totais, testar valores nulos e atualizações parciais.
- Avaliar interface desktop e móvel, navegação por teclado, contraste e exportação.
- Não publicar material privado ou de terceiros sem autorização. O desenvolvimento deve preservar a coleta e a publicação já existentes; novas integrações precisam de teste próprio antes de chegar à versão principal.

## Validação técnica inicial
Execute `node --test tests/test_egot_inteligencia.cjs` e `python -m unittest discover -s tests -p test_egot_alimentos.py`. A validação no navegador requer Playwright e Chromium; o workflow de testes não publica o site.
