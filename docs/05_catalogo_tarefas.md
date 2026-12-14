# Catálogo de tarefas: da revisão ao benchmark

Como as tarefas do BR-HealthBench saíram da revisão (`docs/04_busca/03_resultado.md`). As
definições de coorte, desfecho e preditores estão nas docstrings de `src/tarefas.py`. Os números
de cada coorte estão em `resultados/tabela1_coortes.csv` e os das linhas de base em
`resultados/linhas_de_base.csv`.

## Regra de derivação

1. **Candidatos:** os 89 estudos e repositórios da revisão que usaram dado de saúde brasileiro de
   nível A (público, sem cadastro). São 47 da literatura e 42 do GitHub. Ficaram fora o material de
   curso e uma cópia de repositório.
2. **Agrupamento:** os candidatos foram agrupados por sistema de informação e desfecho. Cada
   grupo é uma tarefa candidata.
3. **Viram tarefa** os grupos em que:
   - o desfecho é individual;
   - o arquivo é público e baixável sem cadastro e sem CAPTCHA;
   - é possível montar a coorte só com o arquivo, sem vínculo entre bases.
4. **Definição da coorte:** segue o estudo de origem sempre que ele não vaza (definição de
   vazamento no protocolo da busca). Se vazava, a variável saiu e a docstring diz qual saiu.
   O momento da predição é declarado em cada tarefa.
5. **Tudo fixo menos o modelo** (`src/tarefas.py`):
   - partições: validação cruzada estratificada em 5 dobras, semente 0, e validação temporal com corte declarado por tarefa (`CORTE`), em `particoes()`;
   - pré-processamento ajustado só no treino de cada partição, em `prepara()`: categóricas em uma coluna por nível mais faltante; numéricas com a mediana do treino no faltante, indicador de faltante e padronização.

   Quem usa o benchmark recebe `X_treino, y_treino, X_teste, y_teste` prontos e só troca o
   modelo. A regressão logística e o XGBoost de `src/linhas_de_base.py` são exemplos dessa troca.

## Grupos que viraram tarefa

| Grupo da revisão (n de estudos/repositórios) | Tarefa | Base e recorte |
|---|---|---|
| Óbito COVID-19 adulto (9) | `sivep_covid_obito` | SIVEP-Gripe 2020 |
| Óbito COVID-19 pediátrico (2) | `sivep_covid_obito_pediatrico` | SIVEP-Gripe 2020–2021 |
| Óbito por influenza (2) | `sivep_influenza_obito_2024` | SIVEP-Gripe 2024 |
| Óbito por SRAG de qualquer etiologia (4) | `sivep_srag_obito` | SIVEP-Gripe 2023 |
| Baixo peso ao nascer (7) | `sinasc_baixo_peso` (+ variante `_ao_nascer`) | SINASC SP 2019–2023 |
| Prematuridade (2) | `sinasc_prematuridade` | SINASC SP 2019–2023 |
| Anomalia congênita (4) | `sinasc_anomalia_congenita` | SINASC SP 2019–2023 |
| Cesárea (2) | `sinasc_cesarea` | SINASC SP 2019–2023 |
| Apgar 5 < 7 (1) | `sinasc_apgar5_baixo` | SINASC SP 2019–2023 |
| Óbito hospitalar em idosos por doença cardiovascular (2) | `sih_obito_idoso_cardiovascular` | SIH/SUS Sudeste 2011–2012 |
| Óbito hospitalar, todas as causas (9) | `sih_obito_hospitalar` | SIH/SUS ES 2011–2012, adultos |
| Permanência prolongada (1) | `sih_permanencia_prolongada` | SIH/SUS ES 2011–2012 |
| Internação de alto custo (1) | `sih_alto_custo` | SIH/SUS ES 2011–2012 |
| Óbito em internação por câncer do colo do útero (2) | `sih_obito_cancer_colo_utero` | SIH/SUS Sudeste 2011–2012 |
| Desfecho do tratamento da tuberculose (4) | `sinan_tb_abandono`, `sinan_tb_desfecho_desfavoravel` | SINAN-TB 2015–2022 |
| Óbito por leishmaniose visceral (1) | `sinan_lv_obito` | SINAN-LV 2007–2019 |
| Diagnóstico de arbovirose (3) | `sinan_chikungunya_confirmacao` | SINAN chikungunya 2016–2023 |
| Óbito por chikungunya em internados (1) | `sinan_chikungunya_obito` | SINAN chikungunya 2016–2023 |
| Confirmação de leptospirose (1) | `sinan_leptospirose_confirmacao` | SINAN leptospirose 2015–2024 |
| Incapacidade grau 2 no diagnóstico de hanseníase (1) | `sinan_hanseniase_incapacidade` | SINAN hanseníase 2015–2023 |
| Afastamento por transtorno mental relacionado ao trabalho (3) | `sinan_transtorno_mental_afastamento` | SINAN 2006–2022 |

O recorte de **tempo e lugar** é do benchmark, não do estudo de origem. O critério foi um tamanho
que roda em computador comum:

- SIH: um estado e dois anos;
- SINASC: um estado e cinco anos;
- dengue: dois anos.

A definição de desfecho e de população segue o estudo de origem.

## Grupos que ficaram fora, com o motivo

| Grupo (n) | Motivo |
|---|---|
| Óbito neonatal e infantil, SINASC + SIM (9) | Exige vínculo entre SINASC e SIM; a base pública não traz identificador comum confiável. **Decisão pendente.** |
| Confirmação de dengue (1 dos 3 de arbovirose) | O arquivo público de dengue (DENGBR) não traz os casos descartados (CLASSI_FIN = 5): a coorte confirmado vs. descartado sai com 100% de eventos. |
| Inquéritos transversais: PNS, PeNSE, PNAD (7) | Desfecho autorrelatado e simultâneo aos preditores, sem momento de predição; fora do escopo de predição clínica. |
| Painéis estaduais de COVID-19 (4) | Arquivos estaduais sem versão fixa; um deles (RegulaRN) não é público. |
| Registro hospitalar de câncer, RHC-INCA (2) | O download exige reCAPTCHA; não é baixável por script. |
| Tipo de violência notificada (2) | Classificação do tipo da própria notificação, não predição de desfecho. |
| Subtipo de AVC entre óbitos, SIM (1) | Classificação de causa de óbito, não predição. |
| Realização de Xpert (1) | Desfecho de acesso a exame, não de saúde do paciente. |
| Plataforma `lab-ai-prediction` (1) | Plataforma com 22 desfechos, sem tarefa definida; os desfechos dela já estão cobertos pelos grupos acima. |

## O que vale para todas as tarefas novas

- **Diagnóstico secundário da AIH:** fica fora das tarefas de SIH novas. Ele é preenchido na
  alta. A tarefa cardiovascular, anterior a esta derivação, ainda o usa (decisão pendente).
- **SINAN:**
  - entra só o que está na ficha de notificação;
  - ficam fora exames específicos, sinais de alarme, hospitalização, critério de confirmação,
    evolução e condutas.
- **SINASC:**
  - as tarefas de prematuridade, anomalia e cesárea usam só variáveis pré-parto;
  - a de Apgar soma as variáveis do parto e deixa de fora o peso;
  - a de cesárea deixa de fora o grupo de Robson e o campo de cesárea antes do trabalho de parto,
    que contêm o desfecho.
- **Alto custo:** o valor da AIH é tabelado pelo procedimento. Por isso o procedimento
  solicitado na admissão, um preditor legítimo, explica a maior parte do desfecho, e o AUROC
  é alto.
- **Limiares dos desfechos contínuos** (permanência p90, custo p95) são calculados no ano de
  treino (2011).
