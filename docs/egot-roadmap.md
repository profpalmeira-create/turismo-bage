# Observatório EGOT — plano de desenvolvimento

Objetivo: organizar indicadores territoriais confiáveis, comparáveis e úteis à tomada de decisão, começando pelos 497 municípios do Rio Grande do Sul. A proposta é independente, de autoria de Eduardo Mauch Palmeira, e utiliza bases públicas com indicação de procedência. Não se trata de um sistema oficial.

## Entrega inicial: comparação territorial
- Seleção de até três municípios, filtro temático e tabela com 38 indicadores, incluindo seis da produção alimentar, doze de culturas agrícolas, dois de perfil territorial e seis de emprego/empresas no recorte regional de 22 municípios.
- Exportação CSV com código IBGE, unidade, valor, situação, fonte, referência e endereço da fonte.
- Informação ausente é distinta de zero observado; a fonte pode estar indisponível.
- Status de coleta mostra o último registro da rotina, não a data de publicação da fonte.
- Preservação dos painéis e rotinas existentes.

## Segunda entrega experimental — produção alimentar
- PPM/IBGE tabela 74: leite, mel de abelha e ovos de galinha (quantidade e valor nominal, cinco anos).
- Cobertura dos 497 municípios e total estadual; verificação de símbolos, unidades, duplicidade, completude e consistência com os agregados.
- A coleta é executável com `python coleta/egot_alimentos.py --output site/data/egot_alimentos.json`; a proposta de integração inclui etapas isoladas no workflow de produção, condicionada à validação do PR e publicação.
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

## Terceira entrega — transparência e expansão territorial
- PAM 2021–2025: seis culturas (cebola, mandioca, tomate, laranja, maçã, pêssego), quantidade e valor nominal; nulos são células omitidas, não zeros.
- Perfil territorial estadual: população estimada e PIB nominal com referências próprias.
- Dados de estabelecimentos, MEI, admissões, desligamentos, saldo e estoque de vínculos em ACTs reaproveitados do recorte existente de 22 municípios. Fora do recorte: indisponível. Não equivale ao total da economia, nem comprova atividade turística efetiva.
- Metadados de origem visíveis por gráfico e linha de tabela: fonte clicável, período, frequência de divulgação, data da última publicação quando conhecida e coleta/consulta registrada. Períodos irregulares são declarados; data de coleta não substitui publicação.
- Relatório imprimível/CSV e comparação visual com leitura descritiva, não ranking de qualidade.
- Proposta de serviços: `docs/egot-servicos.md`; colaboração: `CLAUDE.md`. A estrutura comercial precisa de validação antes da oferta paga. Não há assinatura ativa.
- Novos passos do workflow de atualização são independentes; em caso de erro, preservam arquivos anteriores. O monitor compara conteúdo e não apenas timestamp.

## Quarta entrega — EGOT 3.0: catálogo e qualidade (publicada em 27/12/2026)
- Ficha para cada indicador da comparação municipal: unidade, grupo, escopo, fonte, referência, periodicidade e datas registradas, distinção entre monitoramento e publicação.
- Cobertura: contagem de valores numéricos, zeros explícitos, ausências e estados da fonte. A cobertura não é medida de qualidade turística. Os 6 indicadores de ACTs têm denominador regional de 22 municípios, os demais usam a lista estadual de 497 municípios. A lista regional é fixada pelos códigos IBGE do painel já existente.
- Filtros de grupo, nome e lacunas (data de publicação, data de coleta, cobertura, falha de coleta); o catálogo usa os períodos mais recentes, independentemente da seleção anual na comparação.
- Exportação JSON integral do catálogo com versão de esquema e identificadores explícitos e estáveis, independentes dos nomes. Não representa uma API de dados brutos; preserve os IDs em revisões dos títulos.
- Datas sem comprovação ficam nulas, não são preenchidas com a data de execução. Não há garantia de divulgação em calendário fixo quando a fonte não declara.
- Não modifica os coletores, o Wix ou a correção experimental da ANTT. Próximas tarefas: validar datas oficiais de publicação, documentar licenças por base, ampliar séries e indicadores; avaliar backup e portabilidade tecnológica antes de criar serviços comerciais.

### Revisão independente do Claude Code — PR #4
- B1: os 12 indicadores esparsos (Cadastro Olivícola, PAM de uva/azeitona, Sisdevin e Cadastur) informam municípios com valor registrado; percentual de cobertura e contagem de municípios sem valor interpretável ficam nulos. Ausência ambígua não vira zero. Preservar símbolos originais da PAM antiga exigirá revisão futura do coletor.
- B2: 14 indicadores que antes usavam o relógio do monitor agora deixam a data de coleta nula; execução bem-sucedida tem campo independente, inclusive nos gráficos e CSV. PPM/PAM novos e perfil usam somente timestamps registrados pelos próprios coletores.
- B3: falha de carregamento é explicitamente identificada por base e métricas numéricas de disponibilidade ficam nulas, nunca 0%. Monitor ausente, execução ignorada e cancelada são estados separados.
- IDs explícitos, esquema JSON 2 com autoria, data de geração e condições de uso; busca por termos, notas específicas e identificação dos fluxos acumulados no ano. CI também roda em PR para main; testes de regressão do recorte e de indisponibilidade. Sem mudança nos coletores ou produção.
- Pendentes: datas oficiais verificadas com evidência, links específicos do Cadastur, revisão dos coletores históricos, documentação de licenças, proteção de branch (requer decisão do titular), revisão restante de UX e arquitetura.

## Segunda revisão cruzada — robustez antes de publicar
- R1: os 38 indicadores permanecem no catálogo e na comparação mesmo se arquivos de dados não carregarem; métricas indisponíveis são nulas. Sem lista municipal, há aviso explícito e a comparação não é habilitada.
- R2: fichas das bases esparsas informam zeros observados sem calcular cobertura enganosa.
- R3: CI de validação inclui alterações nos coletores históricos e monitor, sem modificar a rotina de publicação.
- R4: documentação alinhada com os IDs estáveis do esquema 2.
- R5: aprofundar definições e evidências de publicação e licenciamento em etapa posterior.

## Terceira e quarta revisões — ajustes finais e publicação do EGOT 3.0
- O1: teste automatizado confere se IDs, nomes e unidades fixos no código dos 20 indicadores de PPM, PAM (culturas agrícolas) e perfil coincidem com os metadados dos JSON.
- O2: lista regional vazia (`[]`) em empresas ou emprego é tratada como base indisponível, com fichas preservadas e métricas nulas, nunca como cobertura de 0%.
- O3: descrição do PR #4 atualizada com testes, CI e pareceres.
- Integração autorizada pelo titular e executada em 27/12/2026 (commit revisado `b19dc58`, merge `3d0db55`). Publicação concluída na [execução 52155369137](https://github.com/profpalmeira-create/turismo-bage/actions/runs/52155369137).
- Conferência após a publicação, feita pelo Claude: página com 38 de 38 fichas, em computador e celular; 14 arquivos publicados idênticos aos da `main`; 33 testes aprovados com os dados novos. Em PPM, PAM (culturas agrícolas) e perfil, a coleta atualizou apenas a data. Os valores não foram conferidos contra as fontes oficiais.
- Limitação conhecida: a execução terminou com alerta porque a rotina não conseguiu estabelecer conexão com o portal da ANTT nas quatro tentativas. A publicação foi concluída e os últimos dados da ANTT foram mantidos.

### Proposta para decisão do titular — conferir nomes e unidades na coleta agendada (não implementada)
- Problema: `atualiza.yml` não executa os testes. Se um coletor mudar nome ou unidade, a divergência com o código só aparece na próxima execução da CI, depois de publicada.
- Proposta: após as coletas e antes de gravar os dados, comparar os metadados de PPM, PAM (culturas agrícolas) e perfil com o contrato do código. Em caso de divergência, manter o arquivo anterior somente da base afetada, registrar a falha no monitor e publicar o restante.
- Alternativa mais simples: executar a mesma conferência e apenas emitir alerta, sem impedir a publicação.
- As duas opções alteram a rotina de produção. Exigem PR próprio, teste e aprovação do titular.

### Pendências, em PRs separados
1. Definições dos indicadores (R5).
2. Links do Cadastur para os conjuntos de dados utilizados.
3. Datas oficiais de publicação e licenças por base, sempre com link da evidência; sem comprovação, manter "Não informada".
4. Tamanho da seção do catálogo no celular.
5. Investigação da conexão com o portal da ANTT, sem alterar a correção experimental antes de validação.
6. Proteção da branch `main`, preservando a gravação automática dos dados pela rotina (decisão do titular).

## Painel de Bagé: matriz hoteleira e procedência por gráfico (dez/2026)
- Série trimestral do Cadastur para Bagé desde 2019, por categoria e por tipo de hospedagem (`coleta/cadastur_serie.py`). Trimestre sem arquivo na origem fica nulo; arquivo idêntico ao do trimestre anterior é sinalizado.
- Capacidade por tipo só com 3 ou mais estabelecimentos no grupo; os demais vão somados.
- Fonte, período, periodicidade e última execução da rotina junto de cada gráfico e tabela do painel de Bagé. A data de publicação só aparece quando conhecida (Cadastur e Fungetur).
- A série trimestral não acompanha a consulta pública do Cadastur, que é contínua: em 28/12/2026 a consulta mostrava 22 agências e o arquivo do 3º trimestre, 21.
- As contagens fixas de `validar-monitor.yml` foram atualizadas para 15 fontes e 22 indicadores em 28/12/2026.

## Trava antes da publicação (28/12/2026)
- A rotina de atualização publicava sem teste. A pedido do titular, passa a validar os dados (`coleta/valida_dados.py`) e a abrir os três painéis no navegador antes de publicar, como já faz o painel de desenvolvimento.
- Os arquivos dividem o `meta.json`. Por isso, se um for recusado, todos voltam à última versão validada, e o monitor registra a coleta como falha.
- Os limites da trava são escolhas operacionais, não regras das fontes. Os acumulados do ano não têm limite de variação, porque recomeçam em janeiro.
- Mudança na página não dispara mais a coleta.
- Enogastroolivoturismo: a data de publicação dos arquivos da Secretaria da Agricultura vem do endereço do arquivo. Nos números do topo, só aparece o que se conhece; a ficha completa segue junto dos gráficos.
- Pendente: a coleta da ANTT falha desde antes desta mudança; o painel mantém o último dado. A correção experimental não foi tocada.
