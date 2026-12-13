> **Contexto (pt):** resumo do BR-HealthBench para o IEA World Congress of Epidemiology (WCE 2027, Medellín, 31/08–03/09/2027). Prazo de submissão: **18/01/2027**, pela plataforma do congresso (https://wcepidemiology.org/submissions/). Regras copiadas do resumo do projeto sintético (`../../Sintetico_LLM_Tabular/docs/submissao/resumo_wce2027.md`): em inglês; título com até 20 palavras, sem abreviações; 2 a 5 palavras-chave; corpo com até 300 palavras em Background, Objective, Methods, Results e Conclusions / Implications for action; sem tabelas, figuras ou referências; quem apresenta pode ter no máximo **1 oral e 2 pôsteres**.
>
> O sintético já pede oral e o do mestrado (desbalanceamento) vai como pôster; este seria o **segundo pôster**, o que esgota a cota de quem apresenta.
>
> **Base:** números de `resultados/linhas_de_base.csv` e do manuscrito `02_manuscrito.md` (19/10/2026), conferidos em 13/12/2026. Cada AUROC citado é do XGBoost na validação cruzada, salvo quando o texto diz "temporal".
>
> **Área temática:** Artificial Intelligence and Data Science (Epidemiology methods). **Formato preferido:** pôster.

---

**Versão em português (para aprovação; a inglesa abaixo é ajustada a partir dela)**

**Título** (16 palavras)

Um benchmark reprodutível de tarefas de predição clínica construído com os sistemas públicos de informação em saúde do Brasil

**Autores:** Victor Hugo Ovani Marchetti

**Palavras-chave:** Modelos de predição clínica; Benchmarking; Sistemas de informação em saúde; Aprendizado de máquina; Brasil

**Introdução**
Os sistemas nacionais de informação em saúde do Brasil publicam registros desidentificados por paciente, muito usados para predição de risco, mas os estudos costumam usar informação registrada depois do momento da predição.

**Objetivo**
Verificar se os estudos de predição publicados com esses dados são reprodutíveis e livres de vazamento, e construir um benchmark aberto sobre eles.

**Métodos**
Buscamos no PubMed, na LILACS, no arXiv, em preprints, nos anais da Sociedade Brasileira de Computação e no GitHub estudos de predição de desfecho binário individual com dados brasileiros de saúde que relataram a área sob a curva ROC (AUROC), avaliando dado baixável sem cadastro, código aberto e vazamento (preditor posterior à predição ou parte do desfecho, ou pré-processamento antes da divisão treino/teste). As tarefas do benchmark usaram os sistemas nacionais de vigilância, nascidos vivos, internações e agravos de notificação, com coorte, desfecho e campos proibidos (posteriores à predição) definidos em código. Regressão logística e XGBoost foram avaliados por validação cruzada estratificada em cinco partições e validação temporal (AUROC, área sob a curva de precisão e sensibilidade, escore de Brier, inclinação de calibração).

**Resultados**
Dos 5.272 registros, 107 estudos de predição foram lidos no texto completo. O dado era público em 47; três destes compartilharam código, e os três tinham vazamento confirmado ou possível, então nenhum era reprodutível como publicado. Dos 126 repositórios do GitHub, 16 cumpriram os três critérios, mas nenhum acompanhava artigo revisado por pares e nenhum era benchmark. O benchmark tem sete tarefas, cada uma com um comparador publicado: óbito por COVID-19 (adultos; menores de 20 anos), óbito por influenza, baixo peso ao nascer, óbito cardiovascular em idosos internados, abandono do tratamento da tuberculose e óbito por leishmaniose visceral (14.505 a 2.676.548 registros). Só com informação do momento da predição, o XGBoost alcançou a AUROC publicada (0,804 contra 0,78 na leishmaniose; 0,713 contra 0,71–0,72 na tuberculose) e ficou abaixo apenas no óbito por COVID-19 em adultos (0,791 contra 0,813), cujo comparador acrescentou variáveis do hospital e do município. A validação temporal reduziu a AUROC em no máximo 0,020; as inclinações de calibração ficaram entre 0,91 e 1,07.

**Conclusões e implicações para a ação**
Os estudos de predição publicados com esses dados raramente são reprodutíveis de ponta a ponta. Um benchmark aberto, com tarefas no momento da predição e validação temporal, oferece uma referência comum para novos modelos.

---

**English version**

**Title** (14 words)

A reproducible benchmark of clinical prediction tasks built on public Brazilian health information systems

**Authors**

Victor Hugo Ovani Marchetti

Laboratory of Big Data and Predictive Analytics in Health (LABDAPS), School of Public Health, University of São Paulo, São Paulo, Brazil

**Keywords:** Clinical prediction models; Benchmarking; Health information systems; Machine learning; Brazil

**Background**
Brazil's national health information systems publish de-identified patient-level records widely used for risk prediction, but studies often use information recorded after the prediction time.

**Objective**
To assess whether published prediction studies on these data are reproducible and leakage-free, and to build an open benchmark on them.

**Methods**
We searched PubMed, LILACS, arXiv, preprints, Brazilian Computer Society proceedings and GitHub for individual-level binary prediction studies on Brazilian health data reporting the area under the ROC curve (AUROC), assessing data downloadable without registration, open code and leakage (post-prediction or outcome-defining predictors, or preprocessing before the train–test split). Benchmark tasks used national surveillance, birth, hospital-admission and notifiable-disease systems, with cohort, outcome and forbidden post-prediction fields defined in code. Logistic regression and XGBoost were evaluated by stratified five-fold and temporal validation (AUROC, precision-recall area, Brier score, calibration slope).

**Results**
Of 5,272 records, 107 prediction studies were read in full. Data were public in 47; three of these shared code, and all three had definite or possible leakage, so none was reproducible as reported. Of 126 GitHub repositories, 16 met all three criteria, but none accompanied a peer-reviewed paper and none was a benchmark. The benchmark has seven tasks, each with a published comparator: COVID-19 death (adults; under 20), influenza death, low birth weight, cardiovascular death in older inpatients, tuberculosis loss to follow-up and visceral leishmaniasis death (14,505 to 2,676,548 records). With prediction-time information only, XGBoost matched published AUROC (0.804 against 0.78 for leishmaniasis; 0.713 against 0.71–0.72 for tuberculosis) and fell short only for adult COVID-19 (0.791 against 0.813), whose comparator added hospital and municipal covariates. Temporal validation lowered AUROC by at most 0.020; calibration slopes were 0.91–1.07.

**Conclusions / Implications for action**
Published prediction studies on these data are rarely reproducible end to end. An open benchmark with prediction-time tasks and temporal validation offers a common reference for new models.

---

> **Para conferir antes de enviar (pt):**
> - **Reescrito em 13/12/2026 com a busca refeita** (`04_busca/03_resultado.md`). Corpo em inglês: 298 palavras. Resultados refeitos em 13/12 para ligar a busca ao benchmark e nomear as tarefas. Os números da busca valem até a data da busca e foram triados e lidos por assistente de IA como revisor único, com conferência cega dos 41 estudos com dado público ou com cadastro; isso não cabe no resumo e vai para o pôster.
> - **Óbito hospitalar de idosos com doença cardiovascular: sem número nos Resultados.** A tarefa usa o diagnóstico secundário do SIH (`DIAG_SECUN`), codificado na alta, o mesmo campo pelo qual o comparador (Cordeiro 2018) foi classificado com vazamento. Volta ao texto se a tarefa for refeita sem esse campo.
> - **A tarefa cardiovascular aparece na lista das sete**, mas sem resultado. "Prediction-time tasks" nas conclusões só vale para as sete se o `DIAG_SECUN` sair dela.
> - **Comparadores:** Coura-Vital 2014 (leishmaniose, 0,78) passou sem vazamento; Rodrigues 2024 (tuberculose, 0,71–0,72) tem vazamento (c), subamostragem antes da divisão; Baqui 2021 (COVID-19, 0,813) ficou com vazamento incerto. Por isso o texto diz "alcançou" (matched), não "reproduziu sem informação posterior".
> - **"three of these shared code":** os três são Baqui 2021, Rodrigues 2024 e Lages dos Santos 2025. Seu preprint de dengue contra chikungunya tem dado público e não tem vazamento, mas o repositório é privado; se ficar público, o número da literatura não muda (preprint conta entre os 107), mas "none met all three" passa a ter uma exceção, de autoria própria.
> - **Autores:** o manuscrito só tem você. Incluir coautores, se houver; todos precisam aprovar antes do envio. A afiliação LABDAPS/FSP-USP segue a dos outros dois resumos; o projeto foi feito com a conta pessoal, sem Hapvida nem Doxa.
> - **Cota de 2 pôsteres:** com este, o sintético (oral) e o do mestrado (pôster), você chega ao limite.
> - **O que ficou de fora dos Resultados:** influenza (0,826 contra 0,81, comparador com vazamento), o escore de Coura-Vital recalculado (0,773), COVID-19 pediátrica (temporal 0,789 sem ventilação contra 0,750 do escore que a inclui) e baixo peso ao nascer (0,753 só com informação pré-parto).
> - **Licença do repositório** ainda não definida; o resumo não cita a URL (o congresso não aceita referências).
> - Conflito de interesses: preencher no formulário da plataforma.
