# Observatório EGOT — colaboração por GitHub

Este repositório é a referência compartilhada do trabalho técnico. Claude, ChatGPT e colaboradores humanos devem iniciar pela revisão da branch de desenvolvimento e do pull request em curso. Não trabalhem simultaneamente nos mesmos arquivos sem coordenar escopos; usem commits pequenos, verificáveis e PRs sujeitos a revisão. A autoria do projeto permanece com Eduardo Mauch Palmeira.

## Regras inegociáveis
- Somente dados públicos e autorizados; não solicitar, copiar nem publicar pesquisa acadêmica não divulgada, dados pessoais, segredos, credenciais ou material privado.
- Não substituir o site Wix, não modificar a correção experimental da ANTT, não alterar a produção sem validação.
- Cada indicador e gráfico deve apresentar link da fonte, período do dado, periodicidade de divulgação, última publicação oficial quando conhecida e data da última coleta/consulta registrada. Não confundir essas datas, nem inventar calendário ou zero.
- Dados ausentes, inibidos e não aplicáveis são estados distintos. Não interpolar ausências. Informar o universo e recorte territorial.
- O catálogo de procedência está em `site/enogastroolivoturismo/proveniencia.js`; a comparação, em `inteligencia.js`; a configuração do monitor, em `coleta/monitor_fontes.json`.
- Testar: `python -m unittest discover -s tests -p 'test_egot*.py'`, `node --test tests/test_egot_inteligencia.cjs`; workflow isolado `validar-egot.yml` executa testes com Chromium. Manter testes existentes.
- Não mesclar PR sem revisão de alterações, conflito, resultados dos testes e decisão do titular.
- Manter `docs/egot-roadmap.md` atualizado, registrando decisões, limitações e pendências, não alegando atividades que não ocorreram.

## Divisão de trabalho proposta
1. Agente A: ingestão, catálogo e validações de fontes.
2. Agente B: revisão independente da experiência do usuário, acessibilidade, testes de regressão e interpretação dos indicadores.
3. Ambos: comentários no PR e ajustes em branches dedicadas; revisão por outro colaborador antes da integração.
4. Titular: aprovação do escopo, publicação, política comercial e uso de marca.

Para iniciar uma colaboração no Claude, abrir o repositório e esta instrução e pedir revisão independente do PR, sem merge automático. A presença deste arquivo não significa que um agente externo tenha sido conectado ou já executado.
