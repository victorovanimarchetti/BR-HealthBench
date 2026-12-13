# Busca da literatura e de benchmarks: protocolo

> **Status:** registrado em 13/12/2026, **antes** de rodar qualquer busca. Substitui o levantamento
> não sistemático de `../01_levantamento.md` (17/10/2026), cujas buscas dedicadas não retornaram.
> Qualquer mudança depois de ver resultados entra como desvio datado no fim deste arquivo.

## Pergunta

Quais estudos revisados por pares previram um desfecho binário individual a partir de **dados
públicos brasileiros de saúde** e relataram discriminação (AUROC / estatística C), e quantos deles
têm **dataset público, código aberto e ausência de vazamento**? Existe algum benchmark de
predição sobre esses dados?

## Critérios de elegibilidade (definidos pelo Victor em 13/12/2026)

Um estudo **entra como comparador** se cumpre os quatro:

1. **Dado brasileiro.**
2. **Dataset público:** os arquivos usados podem ser baixados por qualquer pessoa, sem cadastro
   nem aceite de termos (DATASUS, portal de dados abertos do Ministério da Saúde, repositórios
   abertos). Linkage com identificador pessoal não reprodutível com arquivos públicos reprova.
3. **Código aberto:** link para código no artigo, no suplemento ou em repositório citado.
4. **Sem vazamento:** nenhum dos três abaixo:
   - (a) preditor registrado depois do momento da predição (UTI, ventilação, tempo de
     permanência, tempo até o desfecho, sinais colhidos no acompanhamento);
   - (b) preditor que faz parte da definição do desfecho;
   - (c) reamostragem, seleção de variáveis ou imputação ajustadas antes da separação treino/teste.

   **Não são vazamento** (decisão do Victor, 13/12/2026): escolher o modelo pelo desempenho no
   teste; não ter bootstrap ou intervalo de confiança; desempenho só aparente (registrado como
   tipo de validação); coorte restrita a casos encerrados (viés de seleção, registrado à parte).
   Nenhum julgamento já feito usou escolha pelo teste ou falta de bootstrap como vazamento.

**Triagem** (passo anterior aos quatro critérios): artigo original revisado por pares, desfecho
binário no nível do indivíduo, modelo preditivo ou escore, AUROC ou estatística C relatada, dado
brasileiro. Estudo só de fatores associados, sem AUROC, ou de previsão agregada (série temporal
de casos) sai na triagem. Preprints e anais entram na contagem, marcados à parte.

Cada estudo triado é classificado nos quatro critérios separadamente, para relatar quantos
falham em cada um. Também se registra: validação (aparente, aleatória, temporal, externa) e
sistema de informação usado.

## Fontes e strings

Sem limite de data inicial; data final 13/12/2026. Sem limite de idioma.

### PubMed (E-utilities, NCBI)

```
(SIVEP[tiab] OR "SIVEP-Gripe"[tiab] OR SINASC[tiab] OR SINAN[tiab] OR "SIH-SUS"[tiab]
 OR "SIH/SUS"[tiab] OR SIHSUS[tiab] OR DATASUS[tiab] OR "e-SUS"[tiab]
 OR "Hospital Information System"[tiab] OR "Live Birth Information System"[tiab]
 OR "Notifiable Diseases Information System"[tiab] OR "Mortality Information System"[tiab]
 OR "Brazilian Unified Health System"[tiab] OR "Sistema Unico de Saude"[tiab])
AND
(predict*[tiab] OR prognos*[tiab] OR "machine learning"[tiab] OR "deep learning"[tiab]
 OR "risk score"[tiab] OR "risk model"[tiab] OR nomogram[tiab] OR classifier*[tiab])
AND
(AUC[tiab] OR AUROC[tiab] OR "area under"[tiab] OR "C-statistic"[tiab] OR "C statistic"[tiab]
 OR "ROC curve"[tiab] OR "receiver operating"[tiab] OR "c-index"[tiab])
```

### LILACS (portal BVS, filtro base de dados = LILACS)

Mesma estrutura, com os termos em português e espanhol somados:

```
(SIVEP OR "SIVEP-Gripe" OR SINASC OR SINAN OR "SIH-SUS" OR "SIH/SUS" OR SIHSUS OR DATASUS
 OR "e-SUS" OR "Sistema de Informações Hospitalares" OR "Sistema de Informações sobre Nascidos Vivos"
 OR "Sistema de Informação de Agravos de Notificação" OR "Sistema de Informações sobre Mortalidade"
 OR "Hospital Information System" OR "Notifiable Diseases Information System")
AND
(predi* OR prognos* OR "machine learning" OR "aprendizado de máquina" OR "aprendizagem de máquina"
 OR "deep learning" OR "escore de risco" OR "risk score" OR nomograma OR nomogram OR classific*)
AND
(AUC OR AUROC OR "área sob a curva" OR "area under" OR "curva ROC" OR "ROC curve"
 OR "estatística C" OR "C-statistic" OR "receiver operating")
```

### Benchmarks e código

- **GitHub** (`gh search repos` e `gh search code` não; só repositórios): cada termo de sistema
  (SIVEP, SINASC, SINAN, SIH-SUS, DATASUS) combinado com `benchmark`, `prediction`,
  `machine learning`. Lista completa dos termos no script.
- **Hugging Face** (API de datasets), **OpenML** (API de datasets), **Kaggle** (busca de
  datasets na página pública): termos SIVEP, SINASC, SINAN, DATASUS, SIH, Brazil health.
- Um repositório conta como **benchmark** se fixa tarefas, coortes, partições e linhas de base.
  Biblioteca de acesso, espelho de dados ou código de um artigo só não contam.

## Triagem e extração

- Um revisor (assistente de IA, sob supervisão do Victor), em duas fases: título e resumo, depois
  texto completo. Motivo de exclusão anotado em cada registro. Revisor único é limitação declarada.
- Duplicatas entre PubMed e LILACS removidas por DOI, depois por título normalizado.
- Busca por referências cruzadas: os estudos do levantamento de 17/10/2026 que não aparecerem na
  busca são anotados à parte ("outras fontes"), sem entrar nas contagens principais.
- Contagens no formato do fluxograma PRISMA 2020.

## Arquivos

| Arquivo | O que é |
|---|---|
| `01_protocolo.md` | Este protocolo |
| `../../src/busca_literatura.py` | Roda as buscas e grava os exports |
| `exports/` | Exports brutos de cada fonte, com data |
| `02_triagem.csv` | Um registro por linha: fonte, decisão, motivo, quatro critérios |
| `03_resultado.md` | Fluxograma, contagens e lista dos estudos que cumprem os quatro critérios |

## Desvios

**D1 (13/12/2026, depois de rodar a string do PubMed, antes de qualquer triagem).** A string
registrada acima (nomes de sistema AND predição AND AUROC) devolveu 157 registros e recuperou 8 de
17 estudos conhecidos do levantamento de 17/10/2026: muitos resumos não nomeiam o sistema de
informação. (Na hora da decisão contei 2 de 17, por um erro no script que lia o DOI das
referências em vez do DOI do artigo; a recontagem correta, por PMID, dá 8 de 17. A decisão de
ampliar a string não muda: 8 de 17 continua baixo.) O bloco de dados passou a ser "Brasil OU nome de sistema", e o bloco de
discriminação ganhou "ROC", `discriminat*` e o descritor MeSH "ROC Curve". A nova string devolveu
1.589 registros e recuperou 13 dos 17. Os 4 não recuperados não citam discriminação no resumo
(Coura-Vital 2014, Leung 2022, Cini Oliveira 2021, Pinto 2016); dois deles não são estudos de
predição. O teste com os 17 estudos conhecidos não estava no protocolo. O critério "dataset
público" passa a ser aplicado só na triagem, já que a busca não o restringe. O export da versão
1 não foi guardado; a contagem está aqui.

**D2 (13/12/2026).** O script gravava no export o DOI da primeira referência citada quando o
artigo não tinha DOI próprio na posição esperada (588 dos 1.589 registros). Corrigido para ler só
`PubmedData/ArticleIdList`; o export foi regravado com os mesmos 1.589 PMIDs. A triagem usou
título e resumo, que não mudaram. String em uso no PubMed:

```
(Brazil[tiab] OR Brazil[mh] OR Brazilian[tiab] OR SIVEP[tiab] OR SINASC[tiab] OR SINAN[tiab]
 OR DATASUS[tiab] OR "SIH-SUS"[tiab] OR "SIH/SUS"[tiab])
AND (predict*[tiab] OR prognos*[tiab] OR "machine learning"[tiab] OR "deep learning"[tiab]
 OR "risk score"[tiab] OR score[ti] OR nomogram[tiab] OR "risk model"[tiab])
AND (AUC[tiab] OR AUROC[tiab] OR "area under"[tiab] OR "C-statistic"[tiab] OR "C statistic"[tiab]
 OR "ROC"[tiab] OR "receiver operating"[tiab] OR "c-index"[tiab] OR discriminat*[tiab]
 OR "ROC Curve"[mh])
```

A LILACS recebe a mesma mudança: bloco de dados "Brasil OU nome de sistema". String em uso na
LILACS (portal BVS, campo padrão, filtro "Base de dados = LILACS"):

```
(brasil OR brazil OR brasileiro OR brasileira OR brazilian OR SIVEP OR SINASC OR SINAN OR DATASUS
 OR "SIH-SUS" OR "SIH/SUS" OR SIHSUS)
AND (predi* OR prognos* OR "machine learning" OR "aprendizado de máquina" OR "aprendizagem de máquina"
 OR "aprendizaje automático" OR "deep learning" OR escore OR score OR nomograma OR nomogram
 OR "modelo de risco" OR "risk model")
AND (AUC OR AUROC OR "área sob a curva" OR "area under" OR "área bajo la curva" OR "curva ROC"
 OR ROC OR "estatística C" OR "C-statistic" OR "receiver operating" OR discrimina*)
```

A exportação é feita pelo Victor no navegador dele (o portal bloqueia acesso automatizado).

**D3 (13/12/2026).** O export da BVS veio com todas as bases (3.994 registros), sem o filtro de
base aplicado no portal. O filtro "LILACS" foi aplicado no arquivo, pelo campo DB do RIS (1.111
registros). O arquivo bruto está em `exports/bvs_todas_bases_2026-12-13.ris`.


**D4 (13/12/2026, depois de ver o resultado de PubMed e LILACS, por decisão do Victor).** Com zero
estudos cumprindo os quatro critérios, a busca foi ampliada:

1. **PubMed, dois blocos novos:** (i) Brasil + predição + menção a sistema de informação ou dado
   público/secundário, **sem** exigir discriminação no resumo; (ii) estados e capitais brasileiras,
   sem a palavra Brasil, + predição + discriminação. Strings no script (`pubmed_ampliacao`).
2. **Novas bases:** arXiv (API), medRxiv e outros preprints (Europe PMC, fonte PPR) e anais da
   SBC (SBC OpenLib: SBCAS, KDMiLe, BRACIS, SBBD), com os mesmos três blocos.
3. **GitHub como base própria:** cada repositório é um registro. Entra se for análise de predição
   binária individual com dado brasileiro **de saúde** e calcular AUROC, mesmo sem artigo
   publicado (marcado à parte). Código aberto é automático; dado público e vazamento são julgados
   pelo código.
4. **Dado público em dois níveis:** (A) baixável sem cadastro nem aceite de termos (definição
   original); (B) baixável por qualquer pessoa mediante cadastro gratuito ou aceite de termos
   (Kaggle, FAPESP COVID-19 Data Sharing, FOSP, PhysioNet aberto). Dado "sob pedido", com aprovação
   de projeto, continua não público. Tem de ser dado de saúde. Os dois níveis são relatados.
5. **Conferência:** amostra dos julgamentos "sem código" e "com vazamento" relida por outro agente,
   sem acesso ao julgamento anterior.

### D5 — Execução da ampliação (13/12/2026)

- **Bloco de estados e cidades triado duas vezes.** A primeira triagem excluiu como "fora do
  Brasil" os resumos sem a palavra Brasil, o que anula o bloco. Os 138 registros desse lote foram
  triados de novo com a regra correta.
- **Acesso credenciado não é nível B.** Dados do PhysioNet que exigem treinamento e aprovação (por
  exemplo, BRATECA) ficam como não públicos. Nível B é só cadastro gratuito ou aceite de termos.
- **Visibilidade do repositório.** Os agentes usam o `gh` autenticado na conta do Victor e enxergam
  repositórios privados dele. Código aberto passa a exigir `visibility = public`, conferido para
  todo repositório que cumpre os critérios.
- **Adjudicação da conferência cega.** Quando os dois julgamentos de vazamento divergem, o estudo
  fica "incerto". A exceção é quando um dos revisores cita evidência inequívoca.
- **Autoria própria.** Estudo do Victor que apareça na busca é marcado como autoria própria.
- **Não são vazamento** (reforço da decisão de 13/12): escolher o modelo pelo teste e ajustar
  hiperparâmetros numa amostra que se sobrepõe à validação cruzada.

