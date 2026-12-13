# Busca da literatura e de benchmarks: resultado

> **Status (13/12/2026):** PubMed, GitHub, Hugging Face e OpenML concluídos. **LILACS pendente:**
> o portal da BVS bloqueia navegador automatizado; a exportação tem de ser feita pelo Victor (string
> em `01_protocolo.md`, desvio D1). Kaggle não foi buscado: a busca de datasets exige conta.
> Triagem e leitura feitas por assistente de IA (revisor único), com conferência por amostra dos
> julgamentos de vazamento dos estudos com dado público. Os números abaixo mudam quando a LILACS entrar.

## Fluxo (PubMed, até 13/12/2026)

| Etapa | n |
|---|---|
| Registros identificados | 1.589 |
| Excluídos por título e resumo | 883 (586 não preditivos; 131 imagem, sinal ou texto; 74 desfecho agregado; 27 não originais; 27 desfecho não binário; 22 fora do Brasil; 12 sem discriminação; 4 sem motivo anotado) |
| Estudos de predição individual com dado brasileiro | 706 |
| Dado claramente não público pelo resumo | 631 |
| Lidos no texto completo (dado público ou incerto) | 75 registros |
| Inelegíveis no texto completo | 7 (dado não de saúde 2; ponto de corte de índice isolado 3; sem modelo ou sem valor de AUROC 2) |
| Duplicata (preprint do mesmo estudo) | 1 |
| **Estudos avaliados nos quatro critérios** | **67** (52 com texto completo, 15 só pelo resumo) |

## Os quatro critérios (67 estudos)

| Critério | Cumprem |
|---|---|
| Dado brasileiro de saúde | 67 |
| Dataset público, baixável sem cadastro nem aceite de termos | 26 |
| Código aberto (link no artigo ou suplemento) | 7 |
| Dado público **e** código aberto | 3 |
| **Os quatro (dado público, código aberto, sem vazamento)** | **0** |

Entre os 26 com dado público: vazamento em 16, incerto em 7, ausente em 3 (Schilling 2024,
Gubert 2010, Ge 2026, nenhum com código). Validação: só aparente em 9, aleatória em 14, temporal
em 3, externa em nenhum. Nos 67: aparente 22, aleatória 37, temporal 6, externa 1.

**Os três com dado público e código:**

| Estudo | Base | Vazamento | Por quê |
|---|---|---|---|
| Baqui 2021, *Sci Rep* | SIVEP-Gripe 2020 | **incerto** | Sem UTI nem ventilação, mas a variável de carga hospitalar conta as internações da semana da admissão, incluindo as posteriores ao paciente; o arquivo de 2020 é reescrito retroativamente e o extrato usado não é recuperável |
| Rodrigues 2024, *BMC Public Health* | SINAN-TB | sim (c) | Subamostragem 1:1 na base inteira antes da divisão treino/teste; teste balanceado |
| Lages dos Santos 2025, *PeerJ Comput Sci* | SIVEP-Gripe, <18 anos | sim (a, c) | "Time for outcome" entre os preditores; seleção de variáveis na base inteira |

**Dados que parecem públicos e não são:** SB Brasil 2023 (formulário de pedido), Registro
Hospitalar de Câncer da FOSP (cadastro), ELSI-Brasil e ENANI-2019 (pedido), FAPESP COVID-19 Data
Sharing e Kaggle (cadastro), linkage SINASC–SIM feito por secretarias com identificador.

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

- `02_triagem.csv`: os 1.589 registros, com decisão por resumo e, para os 75 lidos, os quatro
  critérios e as justificativas.
- `02_triagem_github.csv`: 331 repositórios classificados.
- `exports/`: exports brutos com data.
