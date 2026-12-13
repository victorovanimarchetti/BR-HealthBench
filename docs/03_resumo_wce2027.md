> **Contexto (pt):** resumo do BR-HealthBench para o IEA World Congress of Epidemiology (WCE 2027, Medellín, 31/08–03/09/2027). Prazo de submissão: **18/01/2027**, pela plataforma do congresso (https://wcepidemiology.org/submissions/). Regras copiadas do resumo do projeto sintético (`../../Sintetico_LLM_Tabular/docs/submissao/resumo_wce2027.md`): em inglês; título com até 20 palavras, sem abreviações; 2 a 5 palavras-chave; corpo com até 300 palavras em Background, Objective, Methods, Results e Conclusions / Implications for action; sem tabelas, figuras ou referências; quem apresenta pode ter no máximo **1 oral e 2 pôsteres**.
>
> O sintético já pede oral e o do mestrado (desbalanceamento) vai como pôster; este seria o **segundo pôster**, o que esgota a cota de quem apresenta.
>
> **Base:** busca em `04_busca/03_resultado.md` (13/12/2026); coortes em `resultados/tabela1_coortes.csv`; arquivos em `docs/manifesto_dados.csv`. O resumo não traz números de desempenho.
>
> **Área temática:** Artificial Intelligence and Data Science (Epidemiology methods). **Formato preferido:** pôster.

---

**Versão em português (para aprovação; a inglesa abaixo é ajustada a partir dela)**

**Título** (16 palavras)

Um benchmark reprodutível de tarefas de predição clínica construído com os sistemas públicos de informação em saúde do Brasil

**Autores:** Victor Hugo Ovani Marchetti

**Palavras-chave:** Modelos de predição clínica; Benchmarking; Sistemas de informação em saúde; Aprendizado de máquina; Brasil

**Introdução**
Os sistemas nacionais de informação em saúde do Brasil publicam registros desidentificados por paciente, muito usados para predição de risco, mas não existe uma referência comum e reprodutível para avaliar modelos com eles.

**Objetivo**
Revisar os estudos de predição feitos com dados públicos de saúde do Brasil, reunir os datasets que eles usam e construir com eles um benchmark aberto.

**Métodos**
Buscamos no PubMed, na LILACS, no arXiv, em preprints, nos anais da Sociedade Brasileira de Computação e no GitHub, até dezembro de 2026, estudos de predição de desfecho binário individual com dados brasileiros de saúde, avaliando se o dado era baixável sem cadastro, se o código era aberto e se não havia vazamento (preditor registrado depois do momento da predição ou parte da definição do desfecho, ou pré-processamento antes da divisão treino/teste). A partir dos sistemas com comparador publicado, construímos tarefas cuja coorte, desfecho, momento da predição e campos proibidos (posteriores à predição) estão definidos em código, com cada arquivo bruto conferido pelo hash.

**Resultados**
Dos 5.272 registros, 107 estudos de predição foram lidos no texto completo. O dado era público em 47; três destes compartilharam código, e os três tinham vazamento confirmado ou possível. Dos 126 repositórios do GitHub, 16 cumpriram os três critérios, nenhum ligado a artigo revisado por pares; não havia benchmark. Reunimos 127 arquivos públicos (1,1 GB) dos sistemas de vigilância da síndrome respiratória aguda grave, de nascidos vivos, de internações hospitalares e de agravos de notificação em sete tarefas, com 3,8 milhões de registros: óbito por COVID-19 em adultos (309.316 internações, 2020) e em menores de 20 anos (14.505), óbito por influenza (16.542; 2024–2025), baixo peso ao nascer (2.676.548 nascimentos; 2019–2023), óbito cardiovascular em idosos internados (421.919; 2011–2012), abandono do tratamento da tuberculose (317.086; 2015–2022) e óbito por leishmaniose visceral (33.876; 2007–2019). A frequência do desfecho variou de 8,7% a 34,8%. Cada tarefa tem partições fixas de validação cruzada estratificada em cinco partes e uma divisão temporal, e linhas de base de regressão logística e gradient boosting são fornecidas como referência.

**Conclusões e implicações para a ação**
Os estudos de predição com dados públicos de saúde do Brasil raramente são reprodutíveis de ponta a ponta. Este benchmark oferece arquivos públicos, tarefas e partições fixas e linhas de base para comparar novos modelos.

---

**English version**

**Title** (14 words)

A reproducible benchmark of clinical prediction tasks built on public Brazilian health information systems

**Authors**

Victor Hugo Ovani Marchetti

Laboratory of Big Data and Predictive Analytics in Health (LABDAPS), School of Public Health, University of São Paulo, São Paulo, Brazil

**Keywords:** Clinical prediction models; Benchmarking; Health information systems; Machine learning; Brazil

**Background**
Brazil's national health information systems publish de-identified patient-level records widely used for risk prediction, but there is no shared, reproducible reference for evaluating models on them.

**Objective**
To review prediction studies on Brazilian public health data, assemble the datasets they use, and build an open benchmark from them.

**Methods**
We searched PubMed, LILACS, arXiv, preprints, Brazilian Computer Society proceedings and GitHub to December 2026 for individual-level binary prediction studies on Brazilian health data, assessing whether data were downloadable without registration, code was open, and leakage was absent (predictors recorded after the prediction time or defining the outcome, or preprocessing before the train–test split). From systems with published comparators, we built tasks whose cohort, outcome, prediction time and forbidden post-prediction fields are defined in code, with each raw file verified by hash.

**Results**
Of 5,272 records, 107 prediction studies were read in full. Data were public in 47; three of these shared code, and all three had definite or possible leakage. Of 126 GitHub repositories, 16 met all three criteria, none linked to a peer-reviewed paper; no benchmark existed. We assembled 127 public files (1.1 GB) from the respiratory illness surveillance, live birth, hospital admission and notifiable disease systems into seven tasks totalling 3.8 million records: COVID-19 death in adults (309,316 admissions, 2020) and under 20 (14,505), influenza death (16,542; 2024–2025), low birth weight (2,676,548 births; 2019–2023), cardiovascular death in older inpatients (421,919; 2011–2012), tuberculosis loss to follow-up (317,086; 2015–2022) and visceral leishmaniasis death (33,876; 2007–2019). Event rates were 8.7–34.8%. Every task has fixed stratified five-fold splits and a temporal split, and logistic regression and gradient boosting baselines are provided as reference.

**Conclusions / Implications for action**
Prediction studies on Brazilian public health data are rarely reproducible end to end. This benchmark offers public files, fixed tasks and splits, and baselines against which new models can be compared.

---

> **Para conferir antes de enviar (pt):**
> - **Estrutura (13/12/2026):** Resultados seguem a ordem do trabalho: revisão, datasets reunidos, benchmark. Sem números de desempenho; as linhas de base entram numa frase, como referência. Corpo em inglês: 299 palavras.
> - **Fontes dos números:** busca em `04_busca/03_resultado.md`; registros, períodos e frequência do desfecho em `resultados/tabela1_coortes.csv`; arquivos e tamanho em `docs/manifesto_dados.csv` (127 arquivos de dados, sem os 3 PDFs de documentação). Os 3,8 milhões somam as sete coortes; o baixo peso aparece uma vez (as duas variantes usam os mesmos nascimentos).
> - **Período da COVID-19 em menores de 20 anos** (ondas de 2020 e 2021) ficou de fora por espaço.
> - **Tarefa cardiovascular (SIH):** usa o diagnóstico secundário (`DIAG_SECUN`), codificado na alta. Enquanto o campo ficar, a frase "momento da predição definido em código" vale para ela só com essa ressalva. Decisão pendente: retirar e rodar de novo, ou declarar.
> - **Revisão com IA como revisor único**, com conferência cega dos 41 estudos com dado público ou com cadastro: não cabe no resumo; vai para o pôster.
> - **Seu preprint de dengue e chikungunya** tem dado público e não tem vazamento, mas o repositório é privado; se ficar público, "os três tinham vazamento" continua certo, mas passa a existir um estudo que cumpre os três critérios, de autoria própria.
> - **Autores:** o manuscrito só tem você. Incluir coautores, se houver; todos precisam aprovar antes do envio. A afiliação LABDAPS/FSP-USP segue a dos outros dois resumos; o projeto foi feito com a conta pessoal, sem Hapvida nem Doxa.
> - **Cota de 2 pôsteres:** com este, o sintético (oral) e o do mestrado (pôster), você chega ao limite.
> - **Licença do repositório** ainda não definida; o resumo não cita a URL (o congresso não aceita referências).
> - Conflito de interesses: preencher no formulário da plataforma.
