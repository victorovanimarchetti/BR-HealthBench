> **Contexto (pt):** resumo do BR-HealthBench para o IEA World Congress of Epidemiology (WCE 2027, Medellín, 31/08–03/09/2027). Prazo de submissão: **18/01/2027**, pela plataforma do congresso (https://wcepidemiology.org/submissions/). Regras copiadas do resumo do projeto sintético (`../../Sintetico_LLM_Tabular/docs/submissao/resumo_wce2027.md`): em inglês; título com até 20 palavras, sem abreviações; 2 a 5 palavras-chave; corpo com até 300 palavras em Background, Objective, Methods, Results e Conclusions / Implications for action; sem tabelas, figuras ou referências; quem apresenta pode ter no máximo **1 oral e 2 pôsteres**.
>
> O sintético já pede oral e o do mestrado (desbalanceamento) vai como pôster; este seria o **segundo pôster**, o que esgota a cota de quem apresenta.
>
> **Base:** busca em `04_busca/03_resultado.md` (13/12/2026); coortes em `resultados/tabela1_coortes.csv`; arquivos em `docs/manifesto_dados.csv`. Tarefas derivadas da revisão em `05_catalogo_tarefas.md`; desempenho em `resultados/linhas_de_base.csv`.
>
> **Área temática:** Artificial Intelligence and Data Science (Epidemiology methods). **Formato preferido:** pôster.

---

**Versão em português (para aprovação; a inglesa abaixo é ajustada a partir dela)**

**Título** (18 palavras)

Um benchmark reprodutível de predição clínica derivado de uma revisão dos estudos com os sistemas públicos de informação em saúde do Brasil

**Autores:** Victor Hugo Ovani Marchetti

**Palavras-chave:** Modelos de predição clínica; Benchmarking; Sistemas de informação em saúde; Aprendizado de máquina; Brasil

**Introdução**
Os sistemas nacionais de informação em saúde do Brasil publicam registros individuais desidentificados, muito usados para construir modelos de predição. Mas cada estudo monta a própria coorte, e os modelos não podem ser comparados entre si.

**Objetivo**
Revisar os estudos de predição feitos com dados públicos de saúde do Brasil e transformar as tarefas que eles abordam num benchmark aberto e reprodutível.

**Métodos**
Buscamos estudos de predição de desfecho binário individual com dados brasileiros de saúde no PubMed, na LILACS, no arXiv, em servidores de preprints, nos anais da Sociedade Brasileira de Computação e no GitHub, até dezembro de 2026. Avaliamos dado aberto, código aberto e vazamento. Os estudos com dado baixável sem cadastro foram agrupados por sistema de informação e desfecho em problemas de predição. Cada problema que podia ser montado com arquivos públicos, sem relacionamento de bases, virou uma tarefa, com a população e o desfecho do estudo de origem e sem preditores registrados depois do momento da predição. Coorte, preditores, pré-processamento (ajustado no treino) e partições fixas (validação cruzada em cinco partes e divisão temporal) estão definidos em código, e só o modelo muda. As linhas de base de regressão logística e gradient boosting (XGBoost) são relatadas pelo AUROC na validação temporal.

**Resultados**
Dos 5.272 registros, 107 estudos foram lidos no texto completo. Destes, 47 usavam dado público; três desses compartilharam código, e os três tinham vazamento possível ou confirmado. Com 42 repositórios do GitHub de dado público, somamos 89 estudos sobre 30 problemas de predição; 62 estudos, sobre 21 problemas, viraram 22 tarefas nos sistemas de vigilância da síndrome respiratória aguda grave, de nascidos vivos, de internações hospitalares e de agravos de notificação. As tarefas foram montadas com 171 arquivos públicos (1,2 GB), com coortes de 14.254 a 2,7 milhões de registros e frequência do desfecho de 0,9% a 67,8%. Nove problemas (27 estudos) ficaram de fora porque exigiam relacionamento de bases, eram inquéritos autorrelatados, eram dados estaduais sem versão, tinham download protegido por CAPTCHA ou não tinham tarefa de predição. O AUROC temporal do gradient boosting foi de 0,58 (anomalia congênita) a 0,96 (internação de alto custo), com mediana de 0,77. Ele superou a regressão logística em todas as tarefas, com ganho mediano de 0,014. A validação cruzada superestimou o desempenho temporal em até 0,08.

**Conclusões e implicações para a ação**
Os estudos de predição com dados públicos do Brasil se concentram em poucas tarefas e raramente são reprodutíveis de ponta a ponta. O benchmark fixa tudo menos o modelo, para que novos modelos sejam comparados nas mesmas condições.

---

**English version**

**Title** (17 words)

A reproducible clinical prediction benchmark derived from a review of studies using Brazilian public health information systems

**Authors**

Victor Hugo Ovani Marchetti

Laboratory of Big Data and Predictive Analytics in Health (LABDAPS), School of Public Health, University of São Paulo, São Paulo, Brazil

**Keywords:** Clinical prediction models; Benchmarking; Health information systems; Machine learning; Brazil

**Background**
Brazil's national health information systems publish de-identified individual records widely used for prediction, but each study builds its own cohort, so models cannot be compared.

**Objective**
To review prediction studies on Brazilian public health data and turn the tasks they address into an open, reproducible benchmark.

**Methods**
We searched PubMed, LILACS, arXiv, preprint servers, Brazilian Computer Society proceedings and GitHub (to December 2026) for individual binary prediction studies on Brazilian health data, assessing open data, open code and leakage. Studies with data downloadable without registration were grouped by information system and outcome into prediction problems. Each problem buildable from public files without record linkage became a task, following the source population and outcome and excluding predictors recorded after prediction time. Cohort, predictors, preprocessing (fitted on training data) and five-fold and temporal splits are fixed in code; only the model changes. Logistic regression and XGBoost baselines are reported as temporal-validation AUROC.

**Results**
Of 5,272 records, 107 studies were read in full; 47 used public data, of which three shared code, all with possible or confirmed leakage. With 42 public-data GitHub repositories, 89 studies addressed 30 prediction problems; 62 studies, on 21 problems, became 22 tasks across four national information systems, built from 171 public files (1.2 GB); cohorts had 14,254 to 2.7 million records and 0.9–67.8% outcome frequency. Nine problems (27 studies) were excluded: record linkage required, self-reported surveys, unversioned state data, CAPTCHA-protected download, or no prediction task. XGBoost temporal AUROC ranged from 0.58 (congenital anomaly) to 0.96 (high-cost admission), median 0.77, exceeding logistic regression in every task (median gain 0.014). Cross-validation overstated temporal performance by up to 0.08.

**Conclusions / Implications for action**
Prediction studies on Brazilian public data concentrate on few tasks and are rarely reproducible end to end. The benchmark fixes everything but the model, so new models are compared on equal terms.

---

> **Para conferir antes de enviar (pt):**
> - **Pré-processamento fixo (14/12/2026):** coorte, preditores, pré-processamento e partições ficam em `src/tarefas.py` (`particoes`, `prepara`); só o modelo muda. As linhas de base foram rodadas de novo sobre a matriz pronta, e os números do resumo se mantiveram, salvo a diferença máxima entre validação cruzada e temporal, que caiu de 0,09 para 0,08.
> - **Estrutura (13/12/2026):** os Resultados seguem uma linha só:
>   1. revisão;
>   2. grupos de estudos;
>   3. tarefas (incluídas e excluídas com motivo);
>   4. números das linhas de base.
>
>   As tarefas agora saem da revisão; a regra está em `05_catalogo_tarefas.md`. Corpo em inglês: 299 palavras.
> - **Fontes dos números:**
>   - **revisão:** `04_busca/03_resultado.md`;
>   - **candidatos e grupos:** 89 = 47 da literatura + 42 repositórios de dado público. São 30 grupos: 21 viraram tarefa (62 estudos) e 9 ficaram de fora (27 estudos);
>   - **coortes:** `resultados/tabela1_coortes.csv`;
>   - **desempenho:** `resultados/linhas_de_base.csv`;
>   - **arquivos:** `docs/manifesto_dados.csv`. São 171 arquivos de dados, sem os PDFs e sem os 2 de dengue da tentativa descartada.
> - **Contagens e desempenho:**
>   - as **22 tarefas** não contam a variante de baixo peso com variáveis do parto, que serve só para a comparação com o estudo publicado;
>   - as estatísticas de AUROC são do XGBoost na validação temporal, nessas 22 tarefas;
>   - a "superestimação de até 0,08" é a diferença entre a validação cruzada e a temporal no óbito por chikungunya (0,818 contra 0,733).
> - **Dengue fora:** o arquivo público do DATASUS não traz os descartados, então a tarefa "confirmado vs. descartado" não se monta. O grupo de arbovirose ficou só com a chikungunya.
> - **Alto custo (0,96):** o valor da AIH é tabelado pelo procedimento, e o procedimento solicitado entra como preditor da admissão. Não é vazamento, mas explica o número alto.
> - **Tarefa cardiovascular (SIH):** ainda usa o diagnóstico secundário (`DIAG_SECUN`), codificado na alta. As tarefas de SIH novas não usam. **Decisão pendente:** retirar e rodar de novo, ou declarar.
> - **Relacionamento SINASC–SIM (9 estudos de óbito neonatal e infantil):** ficou fora por falta de identificador público confiável. **Decisão pendente.**
> - **RHC-INCA:** o download tem reCAPTCHA. Se você baixar manualmente, as duas tarefas de câncer podem entrar.
> - **Revisão com IA como revisor único**, com conferência cega dos 41 estudos com dado público ou com cadastro: não cabe no resumo; vai para o pôster.
> - **Seu preprint de dengue e chikungunya:** é um dos três estudos do grupo de arbovirose. Ele tem dado público e não tem vazamento, mas o repositório é privado.
> - **Autores:** o manuscrito só tem você. Incluir coautores, se houver; todos precisam aprovar antes do envio. A afiliação LABDAPS/FSP-USP segue a dos outros dois resumos.
> - **Cota de 2 pôsteres:** com este, o sintético (oral) e o do mestrado (pôster), você chega ao limite.
> - **Licença do repositório:** ainda não definida. O resumo não cita a URL, porque o congresso não aceita referências.
> - **Conflito de interesses:** preencher no formulário da plataforma.
