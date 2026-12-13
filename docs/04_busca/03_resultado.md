# Busca da literatura e de benchmarks: resultado

> **Status (13/12/2026):** PubMed, LILACS, GitHub, Hugging Face e OpenML concluídos. Kaggle não foi
> buscado (a busca de datasets exige conta). A LILACS foi exportada pelo Victor no portal da BVS: o
> export trouxe todas as bases da BVS (3.994 registros) e o filtro "LILACS" foi aplicado no arquivo
> (1.111 registros). Triagem e leitura feitas por assistente de IA (revisor único), com conferência
> por amostra dos julgamentos de vazamento dos estudos com dado público.
> **Pendente de decisão:** ampliar a string do PubMed com estudos que não citam a AUROC no resumo
> (cerca de 830 registros) e resumos que citam só estado ou cidade (cerca de 410).

## Fluxo (até 13/12/2026)

| Etapa | PubMed | LILACS | Total |
|---|---|---|---|
| Registros identificados | 1.589 | 1.111 | 2.700 |
| Duplicatas removidas (DOI 208, título 85) | — | 293 | 293 |
| Triados por título e resumo | 1.589 | 818 | 2.407 |
| Excluídos por título e resumo | 883 | 759 | 1.642 |
| Estudos de predição individual com dado brasileiro | 706 | 59 | 765 |
| Dado claramente não público pelo resumo | 631 | 51 | 682 |
| Lidos no texto completo (dado público ou incerto) | 75 | 8 | 83 |
| Inelegíveis no texto completo | 7 | 0 | 7 |
| Duplicatas de estudo (preprint; tese do mesmo estudo) | 1 | 1 | 2 |
| **Estudos avaliados nos quatro critérios** | **67** | **7** | **74** |

Motivos de exclusão no PubMed: 586 não preditivos; 131 imagem, sinal ou texto; 74 desfecho
agregado; 27 não originais; 27 desfecho não binário; 22 fora do Brasil; 12 sem discriminação; 4 sem
motivo anotado. Inelegíveis no texto completo: dado não de saúde 2; ponto de corte de índice
isolado 3; sem modelo ou sem valor de AUROC 2. Dos 74, 59 lidos no texto completo e 15 só pelo
resumo (paywall).

## Os quatro critérios (74 estudos)

| Critério | Cumprem |
|---|---|
| Dado brasileiro de saúde | 74 |
| Dataset público, baixável sem cadastro nem aceite de termos | 28 |
| Código aberto (link no artigo, tese ou suplemento) | 9 |
| Dado público **e** código aberto | 3 |
| **Os quatro (dado público, código aberto, sem vazamento)** | **0** |

Entre os 28 com dado público: vazamento em 17, incerto em 7, ausente em 4 (Schilling 2024,
Gubert 2010, Ge 2026 e um estudo de óbito de idosos por COVID-19 em Pernambuco, 2021; nenhum com
código). Validação: só aparente em 9, aleatória em 16, temporal em 3, externa em nenhum. Nos 74:
aparente 24, aleatória 42, temporal 6, externa 1, não informada 1.

**Os três com dado público e código:**

| Estudo | Base | Vazamento | Por quê |
|---|---|---|---|
| Baqui 2021, *Sci Rep* | SIVEP-Gripe 2020 | **incerto** | Sem UTI nem ventilação, mas a variável de carga hospitalar conta as internações da semana da admissão, incluindo as posteriores ao paciente; o arquivo de 2020 é reescrito retroativamente e o extrato usado não é recuperável |
| Rodrigues 2024, *BMC Public Health* | SINAN-TB | sim (c) | Subamostragem 1:1 na base inteira antes da divisão treino/teste; teste balanceado |
| Lages dos Santos 2025, *PeerJ Comput Sci* (e tese, UFMG 2024) | SIVEP-Gripe, <18 anos | sim (a, c) | "Time for outcome" entre os preditores; seleção de variáveis na base inteira |

Com código, mas dado não público: meningite no SINAN-SP (CSV com campos fora do arquivo público),
inquérito UMD-CTIS (acordo de uso), registro de câncer da FOSP (cadastro), dataset do Einstein no
Kaggle (conta), coorte SABE (pedido), triagem de COVID-19 da Secretaria de Vitória (cópia
anonimizada no GitHub; imputação antes da divisão, então reprovaria por vazamento de qualquer modo).

**Dados que parecem públicos e não são:** SB Brasil 2023 (formulário de pedido), Registro
Hospitalar de Câncer da FOSP (cadastro), ELSI-Brasil, SABE e ENANI-2019 (pedido), FAPESP COVID-19
Data Sharing e Kaggle (cadastro), TB-WEB (sistema estadual restrito), linkage SINASC–SIM feito por
secretarias com identificador.

## Os comparadores do BR-HealthBench à luz da busca

| Tarefa | Comparador | Achado da busca |
|---|---|---|
| COVID-19 adultos | Baqui 2021 | dado público, código, vazamento incerto (carga hospitalar) |
| COVID-19 <20 anos | Oliveira 2022 | sem código; imputação possivelmente conjunta (incerto) |
| Influenza 2024 | Sardinha 2026 | vazamento (a): oseltamivir no modelo final; só aparente |
| Baixo peso | Almeida 2026 | vazamento (a) para uso pré-parto: idade gestacional e anomalia do parto |
| Óbito idosos cardiovascular | Cordeiro 2018 | vazamento (a): comorbidades do diagnóstico secundário, codificado na alta; só aparente |
| Abandono TB | Rodrigues 2024 | vazamento (c): subamostragem antes da divisão |
| Óbito leishmaniose | Coura-Vital 2014 | não recuperado pela string (o resumo não cita AUROC); no levantamento de 17/10, sinais registrados na investigação |

**Atenção:** a tarefa `sih_obito_idoso_cardiovascular` do próprio benchmark usa `DIAG_SECUN`
(`src/tarefas.py`, linhas 199–228), o mesmo campo pelo qual Cordeiro 2018 foi classificado com
vazamento. Decisão pendente do Victor: retirar o campo e rodar de novo, ou manter e declarar.

## Benchmarks e código

- **GitHub:** 3.374 repositórios distintos com os nomes dos sistemas (nome, descrição ou README);
  331 triados por palavra-chave e README. Nenhum benchmark de predição além do BR-HealthBench. O
  mais próximo é `fabianofilho/lab-ai-prediction` (LABDAPS): plataforma com 22 desfechos do DATASUS
  em pipeline único, sem partições fixas nem resultados de linha de base. 15 repositórios são código
  de artigo; 2 deles com artigo revisado por pares confirmado. `Deeplearn-PeD/Epibench` avalia
  agentes de IA em tarefas de epidemiologia, não modelos de predição.
- **Hugging Face:** 35 datasets pelos termos; só espelhos de SINASC, SIM e SIVEP-malária, nenhum
  benchmark.
- **OpenML:** nenhum dataset com esses nomes.

## Arquivos

- `02_triagem.csv`: os 1.589 registros do PubMed, com decisão por resumo e, para os 75 lidos, os
  quatro critérios e as justificativas.
- `02_triagem_lilacs.csv`: os 1.111 registros da LILACS, com a marca de duplicata do PubMed, a
  decisão por resumo e, para os 8 lidos, os quatro critérios.
- `02_triagem_github.csv`: 331 repositórios classificados.
- `exports/`: exports brutos com data.
