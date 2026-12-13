# Busca da literatura e de benchmarks: resultado

> **Status (13/12/2026):** busca concluída em duas rodadas. A primeira rodada cobriu PubMed, LILACS,
> GitHub (triagem), Hugging Face e OpenML. A ampliação (desvio D4 do protocolo) cobriu PubMed sem
> exigir AUROC no resumo, PubMed por estado e cidade, arXiv, preprints (Europe PMC), anais da SBC
> e o GitHub como base própria. Kaggle não foi buscado, porque a busca de datasets exige conta.
> A triagem e a leitura foram feitas por assistente de IA, como revisor único. Os 41 estudos com
> dado público ou com cadastro da primeira rodada tiveram conferência cega por um segundo agente.
> **Decisões pendentes do Victor:** abaixo, em "Para decidir".

## Resposta curta

**Literatura (107 estudos avaliados):** nenhum estudo tem dado público sem cadastro, código aberto
e ausência de vazamento ao mesmo tempo. Se o dado com cadastro gratuito também contar como
público, um estudo cumpre os três: Dorn 2021, *PeerJ Comput Sci* (dados da FAPESP). Ele tem uma
ressalva: a AUROC foi calculada sobre predições 0/1 e só aparece em figura.

**GitHub como base própria (126 repositórios avaliados pelo código):** 16 repositórios cumprem os
critérios. Nenhum tem artigo revisado por pares identificado: são TCC, trabalho de disciplina,
projeto de portfólio ou manuscrito não publicado.

## Fluxo

| Etapa | 1ª rodada (PubMed + LILACS) | Ampliação | Total |
|---|---|---|---|
| Registros identificados | 2.700 | 2.957 | 5.657 |
| Duplicatas removidas | 293 | 92 | 385 |
| Triados por título e resumo | 2.407 | 2.865 | 5.272 |
| Predição individual com dado brasileiro de saúde | 765 | 106 | 871 |
| Lidos no texto completo (dado público, com cadastro ou incerto) | 83 | 52 | 135 |
| Inelegíveis ou duplicatas de estudo no texto completo | 9 | 19 | 28 |
| **Estudos avaliados nos critérios** | **74** | **33** | **107** |

Composição da ampliação:

| Fonte | Identificados | Novos após duplicatas | Incluídos na triagem |
|---|---|---|---|
| PubMed sem AUROC no resumo | 830 | 829 | 1.239 PubMed no total; 35 incluídos |
| PubMed por estado ou cidade | 410 | 410 | (ver linha acima) |
| arXiv | 154 | 150 | 3 |
| Preprints (Europe PMC) | 1.207 | 1.120 | 46 |
| Anais da SBC (SBCAS, KDMiLe, BRACIS, SBBD, ENIAC) | 356 | 356 | 22 |

Nas duas linhas do PubMed, os incluídos aparecem juntos: 35 entre os 1.239 registros novos.

O bloco de estados e cidades foi triado duas vezes. Na primeira triagem, os registros que não
escreviam "Brasil" foram excluídos como "fora do Brasil", o que anulava o propósito do bloco. Na
segunda, 124 dos 138 registros que restaram no lote foram de fato de fora do Brasil: "para-aortic",
El Salvador, México. Os anais da SBC não foram deduplicados contra o PubMed.

Os 19 que caíram no texto completo da ampliação:

| Motivo | Estudos |
|---|---|
| Sem valor de AUROC | 15 |
| Desfecho não binário | 2 |
| Fora do Brasil | 1 |
| Dado não de saúde | 1 |

## Os critérios na literatura (107 estudos)

| Critério | 1ª rodada (74) | Ampliação (33) | Total (107) |
|---|---|---|---|
| Dado público sem cadastro (nível A) | 28 | 19 | 47 |
| Dado com cadastro gratuito ou aceite de termos (nível B) | 12 | 5 | 17 |
| A e código aberto | 3 | 0 | 3 |
| A, código aberto e sem vazamento | 0 | 0 | **0** |
| A ou B e código aberto | 6 | 3 | 9 |
| A ou B, código aberto e sem vazamento | 0 | 1 | **1** |

O "sem vazamento" segue a definição do protocolo. Escolher o modelo pelo teste, não ter bootstrap e
ter desempenho só aparente não contam como vazamento.

Entre os 47 com dado A, o vazamento ficou assim:

| Vazamento | 1ª rodada | Ampliação | Total |
|---|---|---|---|
| Sim | 16 | 8 | 24 |
| Incerto | 11 | 6 | 17 |
| Não | 1 | 5 | 6 |

Nenhum dos 6 sem vazamento tem código aberto:

- tuberculose no SINAN, PubMed 41360481;
- escore de óbito por leishmaniose visceral, Coura-Vital 2014, PubMed 25503575;
- óbito de prematuros com SINASC e SIM, SBCAS;
- GLICODATA, preprint;
- dengue contra chikungunya, preprint 1023438 (ver o aviso abaixo);
- um estudo da primeira rodada, depois da conferência.

**A ou B, código aberto e sem vazamento: Dorn 2021.** O estudo prevê positividade de PCR para
COVID-19 a partir do hemograma, com dados da FAPESP COVID-19 Data Sharing. O código está em
`sbcblab/sampling-covid`. A divisão 70/30 vem antes de qualquer reamostragem, e o teste mantém a
prevalência natural. As tabelas processadas estão no próprio repositório e baixam sem cadastro.

**Os três com dado A e código, todos da 1ª rodada:**

| Estudo | Base | Vazamento | Por quê |
|---|---|---|---|
| Baqui 2021, *Sci Rep* | SIVEP-Gripe 2020 (extrato de 21/09/2020) | **incerto** (decisão do Victor, 13/12/2026) | Alvo: óbito contra cura (`EVOLUCAO`) em internados com RT-PCR positivo e desfecho fechado. O artigo não declara momento da predição: é um estudo de comparação de fatores de risco, e "admissão" é inferência. A carga hospitalar (`Overload`) conta os internados da unidade na semana da notificação, inclusive os posteriores ao paciente, e só entre casos já encerrados; quem morre encerra antes. Sem UTI nem ventilação |
| Rodrigues 2024, *BMC Public Health* | SINAN-TB | sim (c) | Subamostragem 1:1 na base inteira antes da divisão; o teste fica balanceado |
| Lages dos Santos 2025, *PeerJ Comput Sci* | SIVEP-Gripe, menores de 18 anos | sim (a, c) | "Time for outcome" entra entre os preditores; seleção de variáveis feita na base inteira |

**Autoria própria:** o preprint 1023438 (dengue contra chikungunya, SINAN Norte, Research Square
2025) é do Victor.

- **Cumpre:** dado A, ausência de vazamento (conferida no código) e validação temporal, com AUROC
  de 0,78.
- **Não cumpre:** código aberto. O repositório `victorovanimarchetti/dengchiknorth` é privado. O
  primeiro avaliador o abriu porque o `gh` está autenticado na conta do Victor.
- **Se o repositório ficar público,** o estudo passa a cumprir os critérios, marcado como autoria
  própria e como preprint sem revisão por pares.

**Dados que parecem públicos e não são:**

- **Exigem pedido:** SB Brasil 2023 (formulário de pedido), SABE e ENANI-2019.
- **Sistema restrito:** TB-WEB, sistema estadual.
- **Linkage com identificador:** SINASC–SIM feito por secretarias.
- **Acesso credenciado:** BRATECA no PhysioNet, com treinamento e aprovação. Por isso fica fora do
  nível B.

## GitHub como base própria (126 repositórios)

Foram avaliados os repositórios classificados como estudo preditivo, código de artigo ou plataforma
na triagem por README. O julgamento veio da leitura do código.

**Elegíveis:** 53. **Não elegíveis:** 73.

| Motivo de exclusão | Repositórios |
|---|---|
| Desfecho agregado ou previsão de série temporal | 27 |
| Sem código de modelo | 14 |
| Desfecho não binário | 11 |
| Sem AUROC | 10 |
| Só descritivo | 7 |
| Outros motivos (fora do Brasil, plataforma, não preditivo, dado simulado) | 4 |

Entre os 53 elegíveis: dado A em 44, B em 1, não público em 8; vazamento em 26, incerto em 6,
ausente em 21.

**Cumprem os critérios: 16 repositórios.** Todos têm dado A. Os dois que não contam não estão nesse
número:

- `daniellybx/r-machine-learning-proepi`: material de curso, com AUROC de 0,52;
- `pedro-arruda09/tb-abandono-transportabilidade`: cópia do repositório da UFRPE.

| Repositório | Desfecho e base | Validação | AUROC | Publicação |
|---|---|---|---|---|
| `yihongz/triagem-baixo-risco-sus` | óbito hospitalar, SIH (Norte de Minas) | temporal, pré-registrada | 0,898 | TCC |
| `CIDA-UFRPE/tb-abandono-transportabilidade` | abandono do tratamento de TB, SINAN | externa (PA × RS) e temporal | 0,70–0,76 | artigo UFRPE sem revista citada; DOI Zenodo |
| `marcosFigueredo/srag_influenza` | óbito na SRAG por influenza, SIVEP | temporal (teste 2022) | resultados não versionados | manuscrito |
| `victorhjk/SRAG-MLP_DeepLearning` | óbito na SRAG, SIVEP | temporal (teste 2023) | 0,868 | relatório acadêmico |
| `victormmarcos/zela-ml` | óbito na SRAG, SIVEP (SP) | temporal (teste 2025) | 0,87 | trabalho de disciplina |
| `odanielaugusto/sivep-gripe-fhe` | óbito na SRAG em adultos, SIVEP | temporal (teste 2025) | 0,68–0,69 | manuscrito próprio |
| `Rafaelfms/TCC_SRAG_Modelos` | óbito na SRAG por COVID, SIVEP | aleatória e temporal | 0,71 | TCC |
| `dgaliatsatos2010/RCAST-C` | óbito na SRAG por COVID, SIVEP (SES-RJ) | externa por hospital | 0,71 | manuscrito |
| `edneismendes/neonatal-mortality-prediction` | óbito neonatal, SINASC + SIM | temporal e externa | 0,966–0,969 | réplica de artigo |
| `CledsonSilvaAraujo/mortalidade-neonatal-rj` | óbito neonatal, SINASC + SIM (RJ) | temporal | 0,964; 0,891 só com variáveis pré-parto | disciplina |
| `gabrielborralhogomes/predicao-morte-neonatal` | óbito neonatal, SINASC + SIM (MA) | validação cruzada | 0,916; 0,709 só com variáveis pré-parto | curso |
| `felipebp/monitoramento_neonatal` | óbito neonatal, SINASC + SIM (CE) | aleatória | 0,962 | portfólio |
| `alinebm2022/infant-mortality-prediction` | óbito infantil, SINASC + SIM (RJ) | aleatória | não versionada | portfólio |
| `KKoutou/GNAM-Boost` | anomalia congênita, SINASC 2024 | aleatória | 0,729 | prova de conceito |
| `Neeveszr/sinasc-risco-peso` | baixo peso, SINASC SP, só preditores do pré-natal | aleatória | 0,641 | TCC |
| `riquelmyhsilva/low-birth-weight-prediction-jundiai` | baixo peso, 1ª consulta de pré-natal | temporal | 0,567 | TCC |

**Ressalva comum aos cinco de óbito neonatal e infantil com linkage SINASC–SIM:** peso, idade da
mãe e semanas de gestação são ao mesmo tempo chaves da ligação e preditores. O desfecho depende de
o linkage dar certo, e um join por chaves não únicas pode duplicar nascimentos entre treino e
teste. Isso não se encaixa nos tipos (a)–(c) do protocolo.

**No limite:**

- `KKoutou/Covid_simulation_GNAMBOOST`: usa a letalidade das 4 semanas anteriores do hospital,
  calculada sobre a base inteira.
- `alsfangelo/tcc-permanencia-hospitalar-datasus`: o grupo de procedimento só é definitivo na alta.
- `MarcusMikael/sistema-sinasc` e `Nick2406/projeto-ml-sinasc`: usam o total de consultas de
  pré-natal, que só fecha no parto.
- `ReinaldoManoelFreitas/laura-health-ai`: duplica nascimentos no join.
- `FENG1567/acute-pancreatitis-cross-system-transportability`: foi desenvolvido no NRD dos EUA, que
  é restrito; só a validação externa usa o SIH público.

A visibilidade dos 16 repositórios e do repositório de Baqui foi conferida: todos públicos.

**Benchmarks:**

- **GitHub:** nenhum benchmark de predição além do BR-HealthBench. O mais próximo é
  `fabianofilho/lab-ai-prediction` (LABDAPS): 22 desfechos do DATASUS num pipeline único, sem
  partições fixas e sem linhas de base. `Deeplearn-PeD/Epibench` avalia agentes, não modelos.
- **Hugging Face:** só espelhos de SINASC, SIM e SIVEP-malária.
- **OpenML:** nada.

## Conferência cega (41 estudos com dado A ou B, 1ª rodada)

| Julgamento | Concordância |
|---|---|
| Código aberto | 38 de 41 |
| Vazamento | 30 de 41 (73%) |

- **Regra de adjudicação:** quando os dois julgamentos de vazamento divergem, o estudo fica como
  "incerto". As exceções são os casos em que um revisor cita evidência que não admite dúvida.
- **Silva 2023:** obesidade (IMC ≥ 30) com peso e altura como entrada. Ficou vazamento do tipo (b).
- **Xu 2026:** vacinação na infância com preditores medidos aos 50 anos ou mais. Ficou vazamento do
  tipo (a).
- **Banerjee 2020:** a conferência encontrou link de código, e ele foi incorporado.

## Os comparadores do BR-HealthBench à luz da busca

| Tarefa | Comparador | Achado |
|---|---|---|
| COVID-19 adultos | Baqui 2021 | dado A, código, vazamento incerto: carga hospitalar com internações posteriores e só casos encerrados; sem momento da predição declarado |
| COVID-19 menores de 20 anos | Oliveira 2022 | sem código; imputação possivelmente conjunta (incerto) |
| Influenza 2024 | Sardinha 2026 | vazamento (a): oseltamivir no modelo final; desempenho só aparente |
| Baixo peso | Almeida 2026 | vazamento (a) para uso antes do parto: idade gestacional e anomalia registradas no parto |
| Óbito de idosos, cardiovascular | Cordeiro 2018 | vazamento (a): diagnóstico secundário codificado na alta; desempenho só aparente |
| Abandono de TB | Rodrigues 2024 | vazamento (c): subamostragem antes da divisão |
| Óbito por leishmaniose | Coura-Vital 2014 | recuperado na ampliação: dado A, sem vazamento, sem código, AUROC 0,78 |

**Atenção:** a tarefa `sih_obito_idoso_cardiovascular` do benchmark usa `DIAG_SECUN`
(`src/tarefas.py`), o mesmo campo pelo qual Cordeiro 2018 foi classificado com vazamento.

## Para decidir

1. **Repositório `dengchiknorth`:** tornar público ou manter privado.
2. **Linkage SINASC–SIM** com as chaves usadas como preditores: tratar como vazamento ou como
   ressalva.
3. **Tarefa SIH do benchmark com `DIAG_SECUN`:** retirar o campo e rodar de novo, ou declarar.

## Arquivos

- `02_triagem.csv`: os 1.589 registros do PubMed da 1ª rodada, com a decisão por resumo e, para os
  75 lidos, os critérios e as justificativas.
- `02_triagem_lilacs.csv`: os 1.111 registros da LILACS, com a marca de duplicata do PubMed, a
  decisão por resumo e os critérios dos 8 lidos.
- `02_triagem_ampliacao.csv`: os 2.865 registros da ampliação (PubMed, arXiv, preprints e SBC), com
  a triagem e o texto completo dos 52 lidos (colunas `tc_`).
- `02_triagem_github.csv`: 331 repositórios classificados pelo README.
- `02_avaliacao_github.csv`: os 126 repositórios avaliados pelo código.
- `02_conferencia_cega.csv`: o segundo julgamento dos 41 estudos.
- `exports/`: exports brutos com data e a query de cada base.
