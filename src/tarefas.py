"""Tarefas do benchmark brasileiro de predicao clinica com dados publicos.

Cada tarefa e uma funcao que le os arquivos brutos (fora do repositorio) e devolve um
DataFrame com uma linha por paciente: as variaveis disponiveis no momento da predicao, a
coluna `outcome` (0/1) e a coluna `periodo` (usada so na validacao temporal, nunca como
preditor). Nenhuma variavel posterior ao momento da predicao entra (UTI, ventilacao, datas de
desfecho, tempo de internacao).

    python src/tarefas.py constroi [tarefa ...]   -> coortes/<tarefa>.parquet e resumo agregado
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
DADOS = Path(os.environ.get("BENCH_BR_DADOS", RAIZ / "../../../Labdaps_Dados/05_Dados_e_Modelos/Benchmark_Saude_BR")).resolve()
BRUTOS, COORTES = DADOS / "brutos", DADOS / "coortes"

REGIAO = {"RO": "N", "AC": "N", "AM": "N", "RR": "N", "PA": "N", "AP": "N", "TO": "N",
          "MA": "NE", "PI": "NE", "CE": "NE", "RN": "NE", "PB": "NE", "PE": "NE", "AL": "NE", "SE": "NE", "BA": "NE",
          "MG": "SE", "ES": "SE", "RJ": "SE", "SP": "SE", "PR": "S", "SC": "S", "RS": "S",
          "MS": "CO", "MT": "CO", "GO": "CO", "DF": "CO"}
COD_REGIAO = {"N": 1, "NE": 2, "SE": 3, "S": 4, "CO": 5}

# ----------------------------------------------------------------------------- SIVEP-Gripe

SIVEP_COMORB = ["CARDIOPATI", "HEMATOLOGI", "SIND_DOWN", "HEPATICA", "ASMA", "DIABETES", "NEUROLOGIC",
                "PNEUMOPATI", "IMUNODEPRE", "RENAL", "OBESIDADE", "PUERPERA"]
SIVEP_SINTOMAS = ["FEBRE", "TOSSE", "GARGANTA", "DISPNEIA", "DESC_RESP", "SATURACAO", "DIARREIA", "VOMITO",
                  "DOR_ABD", "FADIGA", "PERD_OLFT", "PERD_PALA"]


def _sim_nao(s: pd.Series) -> pd.Series:
    """1 = sim, 2 = nao, 9/vazio = desconhecido (NaN)."""
    v = pd.to_numeric(s, errors="coerce")
    return v.map({1: 1.0, 2: 0.0})


def _idade_anos(d: pd.DataFrame) -> pd.Series:
    n = pd.to_numeric(d["NU_IDADE_N"], errors="coerce")
    tp = pd.to_numeric(d["TP_IDADE"], errors="coerce")
    return np.where(tp == 3, n, np.where(tp.isin([1, 2]), 0.0, np.nan))


def _sivep(anos) -> pd.DataFrame:
    cols = (["DT_NOTIFIC", "DT_SIN_PRI", "DT_INTERNA", "SG_UF_NOT", "CS_SEXO", "NU_IDADE_N", "TP_IDADE", "CS_RACA",
             "CS_ESCOL_N", "CS_ZONA", "CS_GESTANT", "NOSOCOMIAL", "HOSPITAL", "PCR_SARS2", "CLASSI_FIN", "CRITERIO",
             "EVOLUCAO", "POS_PCRFLU", "VACINA", "VACINA_COV"] + SIVEP_COMORB + SIVEP_SINTOMAS)
    partes = []
    for a in anos:
        arq = BRUTOS / "sivep" / f"INFLUD{a % 100:02d}.parquet"
        import pyarrow.parquet as pq
        disp = set(pq.ParquetFile(arq).schema_arrow.names)
        d = pd.read_parquet(arq, columns=[c for c in cols if c in disp])
        for c in cols:
            if c not in d:
                d[c] = np.nan
        partes.append(d)
    return pd.concat(partes, ignore_index=True)


def _preditores_sivep(d: pd.DataFrame) -> pd.DataFrame:
    """Variaveis da notificacao disponiveis na admissao."""
    X = pd.DataFrame(index=d.index)
    X["idade"] = _idade_anos(d)
    X["sexo_masc"] = d["CS_SEXO"].astype(str).map({"M": 1.0, "F": 0.0})
    raca = pd.to_numeric(d["CS_RACA"], errors="coerce")
    X["raca"] = raca.where(raca.isin([1, 2, 3, 4, 5]))
    esc = pd.to_numeric(d["CS_ESCOL_N"], errors="coerce")
    X["escolaridade"] = esc.where(esc.isin([0, 1, 2, 3, 4]))
    X["regiao"] = d["SG_UF_NOT"].astype(str).map(REGIAO).map(COD_REGIAO)
    zona = pd.to_numeric(d["CS_ZONA"], errors="coerce")
    X["zona_urbana"] = zona.map({1: 1.0, 2: 0.0, 3: 1.0})
    X["nosocomial"] = _sim_nao(d["NOSOCOMIAL"])
    for c in SIVEP_COMORB + SIVEP_SINTOMAS:
        X[c.lower()] = _sim_nao(d[c])
    return X


def sivep_covid_obito(d0="2020-02-25", d1="2020-09-21") -> pd.DataFrame:
    """Obito hospitalar entre internados com RT-PCR positivo para SARS-CoV-2 (comparador:
    Baqui et al., Sci Rep 2021, XGBoost AUROC 0,813). Preditores da notificacao; sem UTI,
    ventilacao nem datas de desfecho."""
    d = _sivep([2020])
    dt = pd.to_datetime(d["DT_NOTIFIC"], errors="coerce")
    ev = pd.to_numeric(d["EVOLUCAO"], errors="coerce")
    m = ((pd.to_numeric(d["HOSPITAL"], errors="coerce") == 1) & (pd.to_numeric(d["PCR_SARS2"], errors="coerce") == 1)
         & ev.isin([1, 2, 3]) & (dt >= d0) & (dt <= d1))
    d = d[m]
    X = _preditores_sivep(d)
    X = X[X["idade"].between(0, 110)]
    X["outcome"] = ev.loc[X.index].isin([2, 3]).astype(int)
    X["periodo"] = pd.to_datetime(d.loc[X.index, "DT_NOTIFIC"]).dt.to_period("M").astype(str)
    return X.reset_index(drop=True)


def sivep_covid_obito_pediatrico() -> pd.DataFrame:
    """Obito hospitalar em menores de 20 anos internados com RT-PCR positivo, 16/02/2020 a
    29/05/2021 (comparador: Oliveira et al., J Pediatr 2022, validacao temporal C 0,750,
    com ventilacao entre os preditores). Validacao temporal: 2020 -> 2021."""
    d = _sivep([2020, 2021])
    dt = pd.to_datetime(d["DT_SIN_PRI"], errors="coerce")
    ev = pd.to_numeric(d["EVOLUCAO"], errors="coerce")
    m = ((pd.to_numeric(d["HOSPITAL"], errors="coerce") == 1) & (pd.to_numeric(d["PCR_SARS2"], errors="coerce") == 1)
         & ev.isin([1, 2, 3]) & (dt >= "2020-02-16") & (dt <= "2021-05-29"))
    d = d[m]
    X = _preditores_sivep(d)
    X = X[X["idade"].between(0, 19.999)]
    X["outcome"] = ev.loc[X.index].isin([2, 3]).astype(int)
    X["periodo"] = np.where(dt.loc[X.index] < "2021-01-01", "onda1_2020", "onda2_2021")
    return X.reset_index(drop=True)


def sivep_influenza_obito_2024() -> pd.DataFrame:
    """Obito entre casos de SRAG por influenza confirmados por RT-PCR em 2024, encerrados
    (comparador: Sardinha et al., Immunol Res 2026, AUROC aparente 0,81)."""
    d = _sivep([2024])
    ev = pd.to_numeric(d["EVOLUCAO"], errors="coerce")
    m = (pd.to_numeric(d["POS_PCRFLU"], errors="coerce") == 1) & ev.isin([1, 2, 3])
    d = d[m]
    X = _preditores_sivep(d)
    X["vacina_gripe"] = _sim_nao(d["VACINA"])
    X["vacina_covid"] = _sim_nao(d["VACINA_COV"])
    X = X[X["idade"].between(0, 110)]
    X["outcome"] = ev.loc[X.index].isin([2, 3]).astype(int)
    X["periodo"] = pd.to_datetime(d.loc[X.index, "DT_NOTIFIC"], errors="coerce").dt.to_period("M").astype(str)
    return X.reset_index(drop=True)


# ----------------------------------------------------------------------------- SINASC

SINASC_COLS = ["DTNASC", "PESO", "IDADEMAE", "ESTCIVMAE", "ESCMAE2010", "RACACORMAE", "QTDFILVIVO", "QTDFILMORT",
               "QTDGESTANT", "QTDPARTNOR", "QTDPARTCES", "GRAVIDEZ", "CONSPRENAT", "MESPRENAT", "CODMUNRES"]


def _num(s, validos=None, ign=(9, 99)):
    v = pd.to_numeric(s.replace({"": np.nan, "nan": np.nan, "None": np.nan}), errors="coerce")
    v = v.where(~v.isin(ign))
    return v.where(v.isin(validos)) if validos is not None else v


def sinasc_baixo_peso() -> pd.DataFrame:
    """Baixo peso ao nascer (< 2.500 g), nascidos vivos de maes residentes no estado de SP,
    2019-2023 (comparador: Almeida et al., Sao Paulo Med J 2026, AUROC 0,85 com variaveis do
    parto). Aqui so variaveis conhecidas ANTES do parto (dados da mae, historia obstetrica,
    gestacao multipla, pre-natal); idade gestacional, tipo de parto, Apgar e sexo ficam de fora.
    Validacao temporal: 2019-2022 -> 2023."""
    d = pd.read_parquet(BRUTOS / "sinasc" / "sinasc_sp.parquet")
    peso = _num(d["PESO"], ign=(9999,))
    d = d[peso.between(300, 6500)]
    return sinasc_baixo_peso_de(d).reset_index(drop=True)


def sinasc_baixo_peso_de(d: pd.DataFrame) -> pd.DataFrame:
    """Variaveis pre-parto, desfecho e periodo a partir das linhas validas do SINASC."""
    peso = _num(d["PESO"], ign=(9999,))
    X = pd.DataFrame(index=d.index)
    X["idade_mae"] = _num(d["IDADEMAE"], ign=(99,)).where(lambda v: v.between(10, 60))
    X["estado_civil"] = _num(d["ESTCIVMAE"], validos=[1, 2, 3, 4, 5])
    X["escolaridade"] = _num(d["ESCMAE2010"], validos=[0, 1, 2, 3, 4, 5])
    X["raca"] = _num(d["RACACORMAE"], validos=[1, 2, 3, 4, 5])
    for c in ["QTDFILVIVO", "QTDFILMORT", "QTDGESTANT", "QTDPARTNOR", "QTDPARTCES"]:
        X[c.lower()] = _num(d[c], ign=(99,)).where(lambda v: v.between(0, 30))
    X["gravidez_multipla"] = _num(d["GRAVIDEZ"], validos=[1, 2, 3]).map({1: 0.0, 2: 1.0, 3: 1.0})
    X["consultas_prenatal"] = _num(d["CONSPRENAT"], ign=(99,)).where(lambda v: v.between(0, 60))
    X["mes_inicio_prenatal"] = _num(d["MESPRENAT"], ign=(99,)).where(lambda v: v.between(1, 9))
    X["outcome"] = (peso < 2500).astype(int)
    X["periodo"] = d["ARQUIVO"].str[-4:]
    return X


def sinasc_baixo_peso_ao_nascer() -> pd.DataFrame:
    """Variante para comparacao direta com Almeida et al. (2026): as mesmas variaveis da
    tarefa pre-parto mais as conhecidas no parto que o comparador usou (semanas de gestacao,
    sexo do recem-nascido, anomalia congenita). Nao e predicao pre-parto; existe so para
    fechar a comparacao com o numero publicado."""
    d = pd.read_parquet(BRUTOS / "sinasc" / "sinasc_sp_parto.parquet")
    peso = _num(d["PESO"], ign=(9999,))
    d = d[peso.between(300, 6500)]
    X = sinasc_baixo_peso_de(d)
    X["semanas_gestacao"] = _num(d["SEMAGESTAC"], ign=(99,)).where(lambda v: v.between(20, 45))
    X["sexo_masc"] = d["SEXO"].astype(str).map({"1": 1.0, "M": 1.0, "2": 0.0, "F": 0.0})
    X["anomalia"] = _num(d["IDANOMAL"], validos=[1, 2]).map({1: 1.0, 2: 0.0})
    cols = [c for c in X.columns if c not in ("outcome", "periodo")] + ["outcome", "periodo"]
    return X[cols].reset_index(drop=True)


# ----------------------------------------------------------------------------- SIH/SUS

SIH_COLS = ["DIAG_PRINC", "DIAG_SECUN", "IDADE", "COD_IDADE", "SEXO", "CAR_INT", "MORTE", "RACA_COR",
            "DT_INTER", "COBRANCA", "DIAS_PERM", "UF_ZI", "MUNIC_RES", "IDENT"]
# grupos de diagnostico principal de Cordeiro & Martins (2018)
SIH_GRUPOS = {"hipertensiva": r"^I1[0-5]", "isquemica": r"^I2[0-5]", "icc": r"^I50", "avc": r"^I6[0-4]"}
# comorbidades pelo diagnostico secundario (unico campo no periodo): grupos de Charlson/Elixhauser
SIH_COMORB = {"diabetes": r"^E1[0-4]", "renal_cronica": r"^N1[89]", "dpoc": r"^J4[0-7]", "cancer": r"^C",
              "demencia": r"^(F0[0-3]|G30)", "hepatopatia": r"^K7[0-6]", "fa_arritmia": r"^I4[7-9]",
              "obesidade": r"^E66", "pneumonia": r"^J1[2-8]", "icc_sec": r"^I50", "insuf_renal_aguda": r"^N17"}


def sih_obito_idoso_cardiovascular() -> pd.DataFrame:
    """Obito hospitalar em internacoes de pacientes com 60 anos ou mais e diagnostico principal
    de doenca hipertensiva, isquemica do coracao, insuficiencia cardiaca ou AVC, regiao Sudeste,
    2011-2012 (comparador: Cordeiro & Martins, Rev Saude Publica 2018, modelo 1 C 0,720).
    Preditores conhecidos na admissao: idade, sexo, raca, grupo e codigo do diagnostico
    principal, carater da internacao, comorbidades pelo diagnostico secundario e UF. Tempo de
    permanencia e UTI ficam de fora. AIH tipo 1 (IDENT = 1); uma linha por AIH (a base publica
    nao identifica o paciente). Validacao temporal: 2011 -> 2012."""
    d = pd.read_parquet(BRUTOS / "sih" / "sih_sudeste_2011_2012.parquet")
    idade = _num(d["IDADE"], ign=())
    d = d[(d["IDENT"] == "1") & (d["COD_IDADE"] == "4") & (idade >= 60) & (idade <= 110)]
    dx = d["DIAG_PRINC"].str.strip().str.upper()
    grupo = pd.Series(np.nan, index=d.index)
    for i, (g, rx) in enumerate(SIH_GRUPOS.items(), 1):
        grupo[dx.str.match(rx)] = i
    d, dx, grupo = d[grupo.notna()], dx[grupo.notna()], grupo[grupo.notna()]
    X = pd.DataFrame(index=d.index)
    X["idade"] = _num(d["IDADE"], ign=())
    X["sexo_masc"] = d["SEXO"].map({"1": 1.0, "3": 0.0, "2": 0.0})
    X["raca"] = _num(d["RACA_COR"], validos=[1, 2, 3, 4, 5], ign=(99,))
    X["grupo_dx"] = grupo
    X["dx_cid"] = pd.to_numeric(dx.str[1:3], errors="coerce")  # numero do codigo CID-10 (I10 -> 10)
    X["urgencia"] = d["CAR_INT"].str.strip().map(lambda v: 0.0 if v in ("01", "1") else (1.0 if v not in ("", "nan") else np.nan))
    sec = d["DIAG_SECUN"].str.strip().str.upper().replace({"0000": "", "nan": ""})
    for c, rx in SIH_COMORB.items():
        X[c] = sec.str.match(rx).astype(float)
    X["tem_dx_secundario"] = (sec.str.len() >= 3).astype(float)
    X["uf"] = d["ARQUIVO"].str[2:4].map({"SP": 1, "RJ": 2, "MG": 3, "ES": 4}).astype(float)
    X["outcome"] = (d["MORTE"].str.strip() == "1").astype(int)
    X["periodo"] = "20" + d["ARQUIVO"].str[4:6]
    return X.reset_index(drop=True)


# ----------------------------------------------------------------------------- SINAN

def _idade_sinan(s: pd.Series) -> pd.Series:
    """NU_IDADE_N do SINAN: 1xxx horas, 2xxx dias, 3xxx meses, 4xxx anos."""
    v = pd.to_numeric(s, errors="coerce")
    u, n = v // 1000, v % 1000
    return np.select([u == 4, u == 3, u == 2, u == 1], [n, n / 12, n / 365.25, n / 8766.0], default=np.nan)


def _s(d, c):
    return d[c].astype(str).str.strip()


def sinan_tb_abandono(desfavoravel=False) -> pd.DataFrame:
    """Perda de seguimento (abandono) vs. cura no tratamento da TB pulmonar, SINAN-TB 2015-2022
    (comparador: Rodrigues et al., BMC Public Health 2024, AUROC 0,71-0,72 com subamostragem
    1:1 antes do split). Inclusao como o comparador: idade >= 18, forma pulmonar exclusiva,
    sem diagnostico pos-obito, sem populacoes especiais (rua, privados de liberdade,
    gestantes, imigrantes, profissionais de saude), sem resistencia (TRM ou TSA), encerramento
    cura ou abandono (inclui abandono primario). So caso novo (TRATAMENTO = 1), como
    recomendado no levantamento. Preditores da ficha de notificacao; nada do acompanhamento.
    Validacao temporal: 2015-2019 -> 2020-2022."""
    cols = ["NU_ANO", "SG_UF_NOT", "NU_IDADE_N", "CS_SEXO", "CS_GESTANT", "CS_RACA", "CS_ESCOL_N", "TRATAMENTO",
            "FORMA", "INSTITUCIO", "RAIOX_TORA", "AGRAVAIDS", "AGRAVALCOO", "AGRAVDIABE", "AGRAVDOENC", "AGRAVDROGA",
            "AGRAVTABAC", "BACILOSC_E", "HIV", "TEST_MOLEC", "TEST_SENSI", "POP_LIBER", "POP_RUA", "POP_SAUDE",
            "POP_IMIG", "BENEF_GOV", "SITUA_ENCE"]
    partes = [pd.read_csv(BRUTOS / "sinan_tb" / f"TUBEBR{a:02d}.csv.zip", usecols=lambda c: c in cols, dtype=str,
                          low_memory=False).assign(ANO_ARQUIVO=str(2000 + a)) for a in range(15, 23)]
    d = pd.concat(partes, ignore_index=True)
    idade = pd.Series(_idade_sinan(d["NU_IDADE_N"]), index=d.index)
    sit = pd.to_numeric(_s(d, "SITUA_ENCE"), errors="coerce")
    resist = (_s(d, "TEST_MOLEC") == "2") | _s(d, "TEST_SENSI").isin(["1", "2", "3", "4"])
    especial = ((_s(d, "POP_RUA") == "1") | (_s(d, "POP_LIBER") == "1") | (_s(d, "POP_SAUDE") == "1")
                | (_s(d, "POP_IMIG") == "1") | _s(d, "CS_GESTANT").isin(["1", "2", "3", "4"]))
    m = ((idade >= 18) & (_s(d, "FORMA") == "1") & (_s(d, "TRATAMENTO") == "1") & ~especial & ~resist
         & sit.isin([1, 2, 3, 9, 10] if desfavoravel else [1, 2, 10]))
    d, idade, sit = d[m], idade[m], sit[m]
    sn = lambda c: pd.to_numeric(_s(d, c), errors="coerce").map({1: 1.0, 2: 0.0})
    X = pd.DataFrame(index=d.index)
    X["idade"] = idade
    X["sexo_masc"] = _s(d, "CS_SEXO").map({"M": 1.0, "F": 0.0})
    X["raca"] = pd.to_numeric(_s(d, "CS_RACA"), errors="coerce").where(lambda v: v.isin([1, 2, 3, 4, 5]))
    X["escolaridade"] = pd.to_numeric(_s(d, "CS_ESCOL_N"), errors="coerce").where(lambda v: v.between(0, 8))
    X["regiao"] = _s(d, "SG_UF_NOT").map({k: COD_REGIAO[v] for k, v in REGIAO.items()} |
                                          dict(zip(["11", "12", "13", "14", "15", "16", "17", "21", "22", "23", "24", "25", "26",
                                                    "27", "28", "29", "31", "32", "33", "35", "41", "42", "43", "50", "51", "52", "53"],
                                                   [1] * 7 + [2] * 9 + [3] * 4 + [4] * 3 + [5] * 4)))
    X["institucionalizado"] = pd.to_numeric(_s(d, "INSTITUCIO"), errors="coerce").map({1: 0.0, 2: 1.0, 3: 1.0, 4: 1.0, 5: 1.0})
    X["raiox_suspeito"] = pd.to_numeric(_s(d, "RAIOX_TORA"), errors="coerce").map({1: 1.0, 2: 0.0, 3: 0.0})
    X["baciloscopia_positiva"] = pd.to_numeric(_s(d, "BACILOSC_E"), errors="coerce").map({1: 1.0, 2: 0.0})
    X["trm_detectavel"] = pd.to_numeric(_s(d, "TEST_MOLEC"), errors="coerce").map({1: 1.0, 3: 0.0})
    X["hiv_positivo"] = pd.to_numeric(_s(d, "HIV"), errors="coerce").map({1: 1.0, 2: 0.0})
    for c, nome in [("AGRAVAIDS", "aids"), ("AGRAVALCOO", "alcool"), ("AGRAVDIABE", "diabetes"),
                    ("AGRAVDOENC", "doenca_mental"), ("AGRAVDROGA", "drogas_ilicitas"), ("AGRAVTABAC", "tabagismo"),
                    ("BENEF_GOV", "beneficio_governo")]:
        X[nome] = sn(c)
    X["outcome"] = sit.isin([2, 3, 9, 10] if desfavoravel else [2, 10]).astype(int)
    X["periodo"] = d["ANO_ARQUIVO"]  # ano do arquivo do DATASUS (NU_ANO tem casos antigos reabertos)
    return X.reset_index(drop=True)


def sinan_lv_obito() -> pd.DataFrame:
    """Obito por leishmaniose visceral vs. cura, casos novos confirmados, SINAN 2007-2019
    (comparador: Coura-Vital et al., PLoS Negl Trop Dis 2014, escore de 14 pontos, validacao
    AUROC 0,78 em 2007-2011). Exclui obito por outra causa, abandono, transferencia e desfecho
    faltante, como o comparador. Preditores da ficha na suspeita clinica; sem droga, dose,
    falencia, datas de obito ou encerramento. Validacao temporal: 2007-2011 -> 2012-2019."""
    d = pd.read_parquet(BRUTOS / "sinan_lv" / "sinan_lv.parquet")
    ev = pd.to_numeric(_s(d, "EVOLUCAO"), errors="coerce")
    m = (_s(d, "CLASSI_FIN") == "1") & (_s(d, "ENTRADA") == "1") & ev.isin([1, 3])
    d, ev = d[m], ev[m]
    X = pd.DataFrame(index=d.index)
    X["idade"] = _idade_sinan(d["NU_IDADE_N"])
    X["sexo_masc"] = _s(d, "CS_SEXO").map({"M": 1.0, "F": 0.0})
    X["raca"] = pd.to_numeric(_s(d, "CS_RACA"), errors="coerce").where(lambda v: v.isin([1, 2, 3, 4, 5]))
    X["regiao"] = _s(d, "SG_UF_NOT").str[:1].map({"1": 1.0, "2": 2.0, "3": 3.0, "4": 4.0, "5": 5.0})
    for c, nome in [("FEBRE", "febre"), ("FRAQUEZA", "fraqueza"), ("EDEMA", "edema"), ("EMAGRA", "emagrecimento"),
                    ("TOSSE", "tosse_diarreia"), ("PALIDEZ", "palidez"), ("BACO", "esplenomegalia"),
                    ("INFECCIOSO", "quadro_infeccioso"), ("FEN_HEMORR", "hemorragia"), ("FIGADO", "hepatomegalia"),
                    ("ICTERICIA", "ictericia"), ("HIV", "coinfeccao_hiv")]:
        X[nome] = pd.to_numeric(_s(d, c), errors="coerce").map({1: 1.0, 2: 0.0})
    X["outcome"] = (ev == 3).astype(int)
    X["periodo"] = _s(d, "NU_ANO")
    return X[X["idade"].notna()].reset_index(drop=True)


def escore_coura_vital(X: pd.DataFrame) -> np.ndarray:
    """Escore de 14 pontos de Coura-Vital et al. (2014), sinais ausentes contam 0."""
    i = X["idade"]
    pontos_idade = np.select([i <= 0.5, i <= 1, i <= 19, i <= 50, i <= 65], [5, 2, 0, 2, 3], default=5)
    s = lambda c: X[c].fillna(0).to_numpy()
    return (pontos_idade + 3 * s("hemorragia") + s("esplenomegalia") + s("edema") + s("fraqueza") + s("ictericia")
            + s("coinfeccao_hiv") + s("quadro_infeccioso"))


TAREFAS = {
    "sinan_tb_abandono": sinan_tb_abandono,
    "sinan_lv_obito": sinan_lv_obito,
    "sinasc_baixo_peso": sinasc_baixo_peso,
    "sinasc_baixo_peso_ao_nascer": sinasc_baixo_peso_ao_nascer,
    "sih_obito_idoso_cardiovascular": sih_obito_idoso_cardiovascular,
    "sivep_covid_obito": sivep_covid_obito,
    "sivep_covid_obito_pediatrico": sivep_covid_obito_pediatrico,
    "sivep_influenza_obito_2024": sivep_influenza_obito_2024,
}


# ============================================================================= tarefas derivadas da revisao
# Cada tarefa abaixo corresponde a um grupo de estudos da revisao (docs/04_busca) que usou dado
# publico de nivel A; o comparador citado e o estudo ou repositorio que motivou a tarefa. A
# definicao segue o comparador quando ele nao vaza; onde vazava, a variavel saiu e isso esta
# dito na docstring.

UF_COD = dict(zip(["11", "12", "13", "14", "15", "16", "17", "21", "22", "23", "24", "25", "26", "27", "28", "29",
                   "31", "32", "33", "35", "41", "42", "43", "50", "51", "52", "53"],
                  [1] * 7 + [2] * 9 + [3] * 4 + [4] * 3 + [5] * 4))


def _sn(d, c, sim=1, nao=2):
    """Campo sim/nao do SINAN: 1 = sim, 2 = nao, resto = desconhecido."""
    return pd.to_numeric(_s(d, c), errors="coerce").map({sim: 1.0, nao: 0.0})


def _demografia_sinan(d) -> pd.DataFrame:
    X = pd.DataFrame(index=d.index)
    X["idade"] = _idade_sinan(d["NU_IDADE_N"])
    X["sexo_masc"] = _s(d, "CS_SEXO").map({"M": 1.0, "F": 0.0})
    X["raca"] = pd.to_numeric(_s(d, "CS_RACA"), errors="coerce").where(lambda v: v.isin([1, 2, 3, 4, 5]))
    X["escolaridade"] = pd.to_numeric(_s(d, "CS_ESCOL_N"), errors="coerce").where(lambda v: v.between(0, 8))
    X["regiao"] = _s(d, "SG_UF_NOT").map(UF_COD).astype(float)
    return X


def sivep_srag_obito() -> pd.DataFrame:
    """Obito entre internados por SRAG de qualquer etiologia, 2023, casos encerrados (cura ou
    obito). Grupo de 4 estudos/repositorios (ex.: victorhjk/SRAG-MLP_DeepLearning,
    odanielaugusto/sivep-gripe-fhe). Preditores da notificacao; sem resultado laboratorial,
    UTI, ventilacao nem datas de desfecho. Validacao temporal: jan-ago -> set-dez."""
    d = _sivep([2023])
    ev = pd.to_numeric(d["EVOLUCAO"], errors="coerce")
    d = d[(pd.to_numeric(d["HOSPITAL"], errors="coerce") == 1) & ev.isin([1, 2, 3])]
    X = _preditores_sivep(d)
    X["vacina_gripe"] = _sim_nao(d["VACINA"])
    X["vacina_covid"] = _sim_nao(d["VACINA_COV"])
    X = X[X["idade"].between(0, 110)]
    X["outcome"] = ev.loc[X.index].isin([2, 3]).astype(int)
    X["periodo"] = pd.to_datetime(d.loc[X.index, "DT_NOTIFIC"], errors="coerce").dt.to_period("M").astype(str)
    return X.reset_index(drop=True)


def _sinasc_completo():
    d = pd.read_parquet(BRUTOS / "sinasc" / "sinasc_sp_completo.parquet")
    for c in d.columns:
        d[c] = d[c].astype(str)
    return d


def sinasc_prematuridade() -> pd.DataFrame:
    """Nascimento prematuro (< 37 semanas), nascidos vivos de maes residentes em SP, 2019-2023
    (Flipe-TI/premature-birth-predict, carolinetianeze/TCC-MBA). So variaveis conhecidas antes
    do parto (as mesmas da tarefa de baixo peso). Validacao temporal: 2019-2022 -> 2023."""
    d = _sinasc_completo()
    sem = _num(d["SEMAGESTAC"], ign=(99,))
    d = d[sem.between(20, 45)]
    X = sinasc_baixo_peso_de(d)
    X["outcome"] = (_num(d["SEMAGESTAC"], ign=(99,)) < 37).astype(int)
    return X.reset_index(drop=True)


def sinasc_anomalia_congenita() -> pd.DataFrame:
    """Anomalia congenita registrada na declaracao de nascido vivo, SP 2019-2023 (KKoutou/
    GNAM-Boost, thiagocunha1617/projeto-ia-malformacao-congenita, Alexandra-Stabach/
    Dados_Massivos_TCC; Lilacs biblio-1705634). So variaveis pre-parto; idade gestacional, peso
    e Apgar ficam de fora. Validacao temporal: 2019-2022 -> 2023."""
    d = _sinasc_completo()
    an = _num(d["IDANOMAL"], validos=[1, 2])
    d = d[an.notna()]
    X = sinasc_baixo_peso_de(d)
    X["outcome"] = (_num(d["IDANOMAL"], validos=[1, 2]) == 1).astype(int)
    return X.reset_index(drop=True)


def sinasc_cesarea() -> pd.DataFrame:
    """Parto cesareo vs. vaginal, SP 2019-2023 (SBC 46992, GuilhermeMBS/datasus-cesarean-risk).
    Preditores pre-parto mais a apresentacao fetal. Ficam de fora o grupo de Robson e o campo
    'cesarea antes do trabalho de parto', que contem o desfecho. Validacao: 2019-2022 -> 2023."""
    d = _sinasc_completo()
    parto = _num(d["PARTO"], validos=[1, 2])
    d = d[parto.notna()]
    X = sinasc_baixo_peso_de(d)
    pres = _num(d["TPAPRESENT"], validos=[1, 2, 3])
    X.insert(X.columns.get_loc("outcome"), "apresentacao", pres)
    X["outcome"] = (_num(d["PARTO"], validos=[1, 2]) == 2).astype(int)
    return X.reset_index(drop=True)


def sinasc_apgar5_baixo() -> pd.DataFrame:
    """Apgar no 5o minuto < 7, SP 2019-2023 (ReinaldoManoelFreitas/laura-health-ai). Predicao
    no nascimento: pre-parto mais semanas de gestacao, sexo, apresentacao, tipo de parto e
    inducao do trabalho de parto; peso e anomalia ficam de fora. Validacao: 2019-2022 -> 2023."""
    d = _sinasc_completo()
    ap = _num(d["APGAR5"], ign=(99,)).where(lambda v: v.between(0, 10))
    d = d[ap.notna()]
    X = sinasc_baixo_peso_de(d)
    i = X.columns.get_loc("outcome")
    for nome, v in [("semanas_gestacao", _num(d["SEMAGESTAC"], ign=(99,)).where(lambda v: v.between(20, 45))),
                    ("sexo_masc", d["SEXO"].map({"1": 1.0, "M": 1.0, "2": 0.0, "F": 0.0})),
                    ("apresentacao", _num(d["TPAPRESENT"], validos=[1, 2, 3])),
                    ("cesarea", _num(d["PARTO"], validos=[1, 2]).map({1: 0.0, 2: 1.0})),
                    ("trabalho_parto_induzido", _num(d["STTRABPART"], validos=[1, 2, 3]).map({1: 1.0, 2: 0.0, 3: 0.0}))]:
        X.insert(i, nome, v)
        i += 1
    X["outcome"] = (_num(d["APGAR5"], ign=(99,)) < 7).astype(int)
    return X.reset_index(drop=True)


# SIH: Espirito Santo 2011-2012, todas as AIH tipo 1 de adultos. Diagnostico secundario fica de
# fora de proposito (e preenchido na alta; ver a nota de vazamento da tarefa cardiovascular).
def _sih_es():
    d = pd.read_parquet(BRUTOS / "sih" / "sih_es_2011_2012.parquet")
    for c in d.columns:
        d[c] = d[c].astype(str).str.strip()
    idade = _num(d["IDADE"], ign=())
    return d[(d["IDENT"] == "1") & (d["COD_IDADE"] == "4") & idade.between(18, 110)]


def _preditores_sih(d) -> pd.DataFrame:
    X = pd.DataFrame(index=d.index)
    X["idade"] = _num(d["IDADE"], ign=())
    X["sexo_masc"] = d["SEXO"].map({"1": 1.0, "3": 0.0, "2": 0.0})
    X["raca"] = _num(d["RACA_COR"], validos=[1, 2, 3, 4, 5], ign=(99,))
    dx = d["DIAG_PRINC"].str.upper()
    X["capitulo_cid"] = dx.str[0].map({l: i for i, l in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ")}).astype(float)
    X["dx_codigo"] = X["capitulo_cid"] * 100 + pd.to_numeric(dx.str[1:3], errors="coerce")  # numerico: so as arvores usam bem
    X["urgencia"] = d["CAR_INT"].map(lambda v: 0.0 if v in ("01", "1") else (1.0 if v not in ("", "nan") else np.nan))
    X["especialidade_leito"] = _num(d["ESPEC"], ign=())
    proc = d["PROC_SOLIC"].str.zfill(10)
    X["proc_grupo"] = pd.to_numeric(proc.str[:2], errors="coerce")
    X["proc_subgrupo"] = pd.to_numeric(proc.str[:4], errors="coerce")
    X["natureza_hospital"] = _num(d["NATUREZA"], ign=())
    X["gestao_municipal"] = d["GESTAO"].map({"1": 0.0, "2": 1.0})
    X["periodo"] = "20" + d["ARQUIVO"].str[4:6]
    return X


def _fecha(X, y):
    X = X.copy()
    p = X.pop("periodo")
    X["outcome"] = y.astype(int)
    X["periodo"] = p
    return X.reset_index(drop=True)


def sih_obito_hospitalar() -> pd.DataFrame:
    """Obito hospitalar em internacoes de adultos, todas as causas, Espirito Santo 2011-2012
    (9 estudos/repositorios: Martins 2010, pubmed 38422249, isalenert/Previsao-Mortalidade-SUS,
    yihongz/triagem-baixo-risco-sus, entre outros). Preditores da admissao: idade, sexo, raca,
    diagnostico principal, carater, especialidade do leito, procedimento solicitado e tipo do
    hospital. Validacao temporal: 2011 -> 2012."""
    d = _sih_es()
    return _fecha(_preditores_sih(d), d["MORTE"] == "1")


def sih_permanencia_prolongada() -> pd.DataFrame:
    """Permanencia acima do percentil 90 de 2011 entre adultos que sairam vivos, ES 2011-2012
    (alsfangelo/tcc-permanencia-hospitalar-datasus, que usou o p90 do treino). Mesmos
    preditores da admissao. Validacao temporal: 2011 -> 2012."""
    d = _sih_es()
    d = d[d["MORTE"] != "1"]
    dias = _num(d["DIAS_PERM"], ign=())
    p90 = dias[d["ARQUIVO"].str[4:6] == "11"].quantile(0.9)
    return _fecha(_preditores_sih(d), dias > p90)


def sih_alto_custo() -> pd.DataFrame:
    """Internacao de alto custo (valor total em dolar no percentil 95 de 2011 ou acima), adultos,
    ES 2011-2012 (gustavocunhaa/preditor-sus-alto-custo). Mesmos preditores da admissao.
    Validacao temporal: 2011 -> 2012."""
    d = _sih_es()
    us = pd.to_numeric(d["US_TOT"], errors="coerce")
    p95 = us[d["ARQUIVO"].str[4:6] == "11"].quantile(0.95)
    d, us = d[us.notna()], us[us.notna()]
    return _fecha(_preditores_sih(d), us >= p95)


def sih_obito_cancer_colo_utero() -> pd.DataFrame:
    """Obito hospitalar em internacoes por cancer do colo do utero (C53), Sudeste 2011-2012
    (pubmed 43021136, Audency/Predict-cervical-cancer-). Preditores da admissao disponiveis no
    arquivo do Sudeste: idade, raca, subcategoria do C53, carater da internacao e UF.
    Validacao temporal: 2011 -> 2012."""
    d = pd.read_parquet(BRUTOS / "sih" / "sih_sudeste_2011_2012.parquet",
                        columns=["DIAG_PRINC", "IDENT", "COD_IDADE", "IDADE", "RACA_COR", "CAR_INT", "MORTE", "ARQUIVO"])
    d = d[d["DIAG_PRINC"].str.strip().str.upper().str.startswith("C53")]
    dx = d["DIAG_PRINC"].str.strip().str.upper()
    idade = _num(d["IDADE"], ign=())
    m = (d["IDENT"] == "1") & (d["COD_IDADE"] == "4") & idade.between(18, 110) & dx.str.startswith("C53")
    d, dx = d[m], dx[m]
    X = pd.DataFrame(index=d.index)
    X["idade"] = _num(d["IDADE"], ign=())
    X["raca"] = _num(d["RACA_COR"], validos=[1, 2, 3, 4, 5], ign=(99,))
    X["subcategoria"] = pd.to_numeric(dx.str[3:4], errors="coerce")
    X["urgencia"] = d["CAR_INT"].str.strip().map(lambda v: 0.0 if v in ("01", "1") else (1.0 if v not in ("", "nan") else np.nan))
    X["uf"] = d["ARQUIVO"].str[2:4].map({"SP": 1, "RJ": 2, "MG": 3, "ES": 4}).astype(float)
    X["periodo"] = "20" + d["ARQUIVO"].str[4:6]
    return _fecha(X, d["MORTE"].str.strip() == "1")


ARB_SINTOMAS = ["FEBRE", "MIALGIA", "CEFALEIA", "EXANTEMA", "VOMITO", "NAUSEA", "DOR_COSTAS", "CONJUNTVIT", "ARTRITE",
                "ARTRALGIA", "PETEQUIA_N", "LEUCOPENIA", "LACO", "DOR_RETRO", "DIABETES", "HEMATOLOG", "HEPATOPAT",
                "RENAL", "HIPERTENSA", "ACIDO_PEPT", "AUTO_IMUNE"]


def _arbo(d) -> pd.DataFrame:
    X = _demografia_sinan(d)
    X["gestante"] = _s(d, "CS_GESTANT").isin(["1", "2", "3", "4"]).astype(float)
    X["mes_notificacao"] = pd.to_datetime(_s(d, "DT_NOTIFIC"), errors="coerce").dt.month.astype(float)
    for c in ARB_SINTOMAS:
        X[c.lower()] = _sn(d, c)
    return X


def _carrega_sinan(pasta):
    d = pd.read_parquet(BRUTOS / pasta / f"{pasta}.parquet")
    return d


def sinan_dengue_confirmacao() -> pd.DataFrame:
    """FORA DO BENCHMARK: o arquivo publico de dengue do DATASUS (DENGBR) nao traz os casos
    descartados (CLASSI_FIN = 5), so provaveis, confirmados e inconclusivos; a coorte sai com
    100% de eventos. Mantida aqui so para documentar a tentativa.

    Dengue confirmada vs. descartada entre notificacoes encerradas por criterio
    laboratorial, Brasil 2018-2019 (pubmed 38862945). Preditores da ficha na notificacao:
    demografia, mes, sinais e sintomas, comorbidades e prova do laco; sem exames especificos,
    sinais de alarme, hospitalizacao nem evolucao. Validacao temporal: 2018 -> 2019."""
    d = _carrega_sinan("sinan_deng")
    cl = pd.to_numeric(_s(d, "CLASSI_FIN"), errors="coerce")
    d = d[(_s(d, "CRITERIO") == "1") & cl.isin([5, 10, 11, 12])]
    X = _arbo(d)
    X["periodo"] = "20" + d["ARQUIVO"].str[-2:]
    return _fecha(X[X["idade"].notna()], pd.to_numeric(_s(d, "CLASSI_FIN"), errors="coerce").loc[X["idade"].notna()] != 5)


def sinan_chikungunya_confirmacao() -> pd.DataFrame:
    """Chikungunya confirmada vs. descartada entre notificacoes encerradas por criterio
    laboratorial, Brasil 2016-2023 (pubmed 42051709; PPR1023438 compara dengue e chikungunya).
    Mesmos preditores da tarefa de dengue. Validacao temporal: 2016-2020 -> 2021-2023."""
    d = _carrega_sinan("sinan_chik")
    cl = pd.to_numeric(_s(d, "CLASSI_FIN"), errors="coerce")
    d = d[(_s(d, "CRITERIO") == "1") & cl.isin([5, 13])]
    X = _arbo(d)
    X["periodo"] = "20" + d["ARQUIVO"].str[-2:]
    ok = X["idade"].notna()
    return _fecha(X[ok], (pd.to_numeric(_s(d, "CLASSI_FIN"), errors="coerce") == 13)[ok])


def sinan_chikungunya_obito() -> pd.DataFrame:
    """Obito por chikungunya vs. cura entre casos confirmados que foram hospitalizados, Brasil
    2016-2023 (PietroGolfeto/DataSUS-Chikungunya-ML). Obito por outra causa e em investigacao
    ficam de fora. Preditores da notificacao. Validacao temporal: 2016-2020 -> 2021-2023."""
    d = _carrega_sinan("sinan_chik")
    ev = pd.to_numeric(_s(d, "EVOLUCAO"), errors="coerce")
    d = d[(_s(d, "CLASSI_FIN") == "13") & (_s(d, "HOSPITALIZ") == "1") & ev.isin([1, 2])]
    X = _arbo(d)
    X["periodo"] = "20" + d["ARQUIVO"].str[-2:]
    ok = X["idade"].notna()
    return _fecha(X[ok], (pd.to_numeric(_s(d, "EVOLUCAO"), errors="coerce") == 2)[ok])


def sinan_leptospirose_confirmacao() -> pd.DataFrame:
    """Leptospirose confirmada vs. descartada entre casos suspeitos notificados, Brasil
    2015-2024 (SBC 46802). Preditores da ficha: demografia, exposicoes de risco nos 30 dias
    anteriores e sinais clinicos; sem exames, hospitalizacao, criterio nem evolucao.
    Validacao temporal: 2015-2021 -> 2022-2024."""
    d = _carrega_sinan("sinan_lept")
    cl = _s(d, "CLASSI_FIN")
    d = d[cl.isin(["1", "2"])]
    X = _demografia_sinan(d)
    X["mes_notificacao"] = pd.to_datetime(_s(d, "DT_NOTIFIC"), errors="coerce").dt.month.astype(float)
    for c in ["ANT_CB_LAM", "ANT_CB_CRI", "ANT_CB_CAI", "ANT_CB_FOS", "ANT_CB_SIN", "ANT_CB_PLA", "ANT_CB_COR",
              "ANT_CB_ROE", "ANT_CB_GRA", "ANT_CB_TER", "ANT_CB_LIX", "ANT_CB_OUT", "ANT_HUMANO", "ANT_ANIMAI",
              "CLI_FEBRE", "CLI_MIALGI", "CLI_CEFALE", "CLI_PROST", "CLI_CONGES", "CLI_PANTUR", "CLI_VOMITO",
              "CLI_DIARRE", "CLI_ICTERI", "CLI_RENAL", "CLI_RESPIR", "CLI_CARDIA", "CLI_HEMOPU", "CLI_HEMORR",
              "CLI_MENING"]:
        X[c.lower()] = _sn(d, c)
    X["periodo"] = "20" + d["ARQUIVO"].str[-2:]
    ok = X["idade"].notna()
    return _fecha(X[ok], (_s(d, "CLASSI_FIN") == "1")[ok])


def sinan_hanseniase_incapacidade() -> pd.DataFrame:
    """Grau 2 de incapacidade fisica no diagnostico (marcador de diagnostico tardio) entre
    casos novos avaliados, Brasil 2015-2023 (pubmed 40423361). Preditores do diagnostico:
    demografia, numero de lesoes, nervos afetados, forma clinica, classificacao operacional,
    modo de deteccao e baciloscopia. Validacao temporal: 2015-2020 -> 2021-2023."""
    d = _carrega_sinan("sinan_hans")
    av = pd.to_numeric(_s(d, "AVALIA_N"), errors="coerce")
    d = d[(_s(d, "MODOENTR") == "1") & av.isin([0, 1, 2])]
    X = _demografia_sinan(d)
    X["n_lesoes"] = pd.to_numeric(_s(d, "NU_LESOES"), errors="coerce").where(lambda v: v.between(0, 500))
    X["n_nervos"] = pd.to_numeric(_s(d, "NERVOSAFET"), errors="coerce").where(lambda v: v.between(0, 50))
    X["forma_clinica"] = pd.to_numeric(_s(d, "FORMACLINI"), errors="coerce").where(lambda v: v.isin([1, 2, 3, 4, 5]))
    X["multibacilar"] = pd.to_numeric(_s(d, "CLASSOPERA"), errors="coerce").map({1: 0.0, 2: 1.0})
    X["modo_deteccao"] = pd.to_numeric(_s(d, "MODODETECT"), errors="coerce").where(lambda v: v.isin([1, 2, 3, 4, 5]))
    X["baciloscopia"] = pd.to_numeric(_s(d, "BACILOSCOP"), errors="coerce").where(lambda v: v.isin([1, 2, 3]))
    X["periodo"] = "20" + d["ARQUIVO"].str[-2:]
    ok = X["idade"].notna()
    return _fecha(X[ok], (pd.to_numeric(_s(d, "AVALIA_N"), errors="coerce") == 2)[ok])


def sinan_transtorno_mental_afastamento() -> pd.DataFrame:
    """Afastamento do trabalho entre notificacoes de transtorno mental relacionado ao trabalho,
    Brasil 2006-2022 (pubmed 42800406, PPR1137044, SBC 42779). Preditores da notificacao:
    demografia, situacao no mercado de trabalho, tempo na ocupacao, terceirizacao, grupo do
    diagnostico (CID F) e uso de alcool, psicofarmacos, drogas e tabaco. Ficam de fora as
    demais condutas (CAT, encaminhamento ao CAPS, afastamento do agente) e a evolucao.
    Validacao temporal: 2006-2018 -> 2019-2022."""
    d = _carrega_sinan("sinan_ment")
    d = d[_s(d, "AFAST_TRAB").isin(["1", "2"])]
    X = _demografia_sinan(d)
    X["situacao_trabalho"] = pd.to_numeric(_s(d, "SIT_TRAB"), errors="coerce").where(lambda v: v.between(1, 10))
    n, tp = pd.to_numeric(_s(d, "NUTEMPO"), errors="coerce"), pd.to_numeric(_s(d, "TPTEMPO"), errors="coerce")
    X["anos_na_ocupacao"] = np.select([tp == 4, tp == 3, tp == 2, tp == 1], [n, n / 12, n / 365.25, n / 8766.0],
                                      default=np.nan)
    X["terceirizado"] = _sn(d, "TERCEIRIZA")
    X["grupo_cid_f"] = pd.to_numeric(_s(d, "DIAG_ESP").str.upper().str.extract(r"^F(\d)")[0], errors="coerce")
    for c, nome in [("ALCOOL", "alcool"), ("PSICO_FARM", "psicofarmaco"), ("DROGAS", "drogas"), ("FUMA", "tabaco")]:
        X[nome] = _sn(d, c)
    X["periodo"] = "20" + d["ARQUIVO"].str[-2:]
    ok = X["idade"].notna()
    return _fecha(X[ok], (_s(d, "AFAST_TRAB") == "1")[ok])


def sinan_tb_desfecho_desfavoravel() -> pd.DataFrame:
    """Desfecho desfavoravel (abandono, abandono primario, obito por TB ou falencia) vs. cura,
    mesma coorte e preditores da tarefa de abandono (pubmed 41360481, PPR1078619). Obito por
    outra causa, transferencia, mudanca de diagnostico e TB resistente ficam de fora.
    Validacao temporal: 2015-2019 -> 2020-2022."""
    return sinan_tb_abandono(desfavoravel=True)


TAREFAS.update({
    "sinan_tb_desfecho_desfavoravel": sinan_tb_desfecho_desfavoravel,
    "sivep_srag_obito": sivep_srag_obito,
    "sinasc_prematuridade": sinasc_prematuridade,
    "sinasc_anomalia_congenita": sinasc_anomalia_congenita,
    "sinasc_cesarea": sinasc_cesarea,
    "sinasc_apgar5_baixo": sinasc_apgar5_baixo,
    "sih_obito_hospitalar": sih_obito_hospitalar,
    "sih_permanencia_prolongada": sih_permanencia_prolongada,
    "sih_alto_custo": sih_alto_custo,
    "sih_obito_cancer_colo_utero": sih_obito_cancer_colo_utero,
    "sinan_chikungunya_confirmacao": sinan_chikungunya_confirmacao,
    "sinan_chikungunya_obito": sinan_chikungunya_obito,
    "sinan_leptospirose_confirmacao": sinan_leptospirose_confirmacao,
    "sinan_hanseniase_incapacidade": sinan_hanseniase_incapacidade,
    "sinan_transtorno_mental_afastamento": sinan_transtorno_mental_afastamento,
})


# ============================================================================= particoes e pre-processamento
# Parte da definicao da tarefa, igual para qualquer modelo: quem usa o benchmark recebe a matriz
# pronta de cada particao e so troca o modelo. Toda transformacao e ajustada no treino da
# particao e aplicada ao teste.

CATEGORICAS = {"raca", "escolaridade", "regiao", "estado_civil", "grupo_dx", "dx_cid", "uf", "capitulo_cid",
               "especialidade_leito", "proc_grupo", "natureza_hospital", "apresentacao", "forma_clinica",
               "modo_deteccao", "baciloscopia", "situacao_trabalho", "grupo_cid_f", "subcategoria"}
# corte temporal por tarefa: periodos >= corte vao para o teste
CORTE = {"sinan_tb_abandono": "2020", "sinan_lv_obito": "2012", "sivep_covid_obito": "2020-08",
         "sivep_covid_obito_pediatrico": "onda2_2021", "sivep_influenza_obito_2024": "2024-07",
         "sinasc_baixo_peso": "2023", "sinasc_baixo_peso_ao_nascer": "2023", "sih_obito_idoso_cardiovascular": "2012",
         "sivep_srag_obito": "2023-09", "sinasc_prematuridade": "2023", "sinasc_anomalia_congenita": "2023",
         "sinasc_cesarea": "2023", "sinasc_apgar5_baixo": "2023", "sih_obito_hospitalar": "2012",
         "sih_permanencia_prolongada": "2012", "sih_alto_custo": "2012", "sih_obito_cancer_colo_utero": "2012",
         "sinan_chikungunya_confirmacao": "2021", "sinan_chikungunya_obito": "2021",
         "sinan_leptospirose_confirmacao": "2022", "sinan_hanseniase_incapacidade": "2021",
         "sinan_transtorno_mental_afastamento": "2019", "sinan_tb_desfecho_desfavoravel": "2020"}
N_DOBRAS = 5


def particoes(nome: str, c: pd.DataFrame | None = None):
    """Particoes fixas da tarefa: ('cv', k) para k = 0..4 (estratificada, semente 0) e
    ('temporal', 0). Devolve {(protocolo, k): mascara_booleana_do_teste}."""
    c = carrega(nome) if c is None else c
    y = c["outcome"].to_numpy()
    rng = np.random.default_rng(0)
    dobra = np.empty(len(y), int)
    for g in (np.where(y == 1)[0], np.where(y == 0)[0]):
        dobra[rng.permutation(g)] = np.arange(len(g)) % N_DOBRAS
    P = {("cv", k): dobra == k for k in range(N_DOBRAS)}
    if nome in CORTE:
        P[("temporal", 0)] = (c["periodo"] >= CORTE[nome]).to_numpy()
    return P


def _ajusta_transformacao(Xtr: pd.DataFrame):
    """Categoricas: uma coluna por nivel visto no treino, mais faltante. Numericas: mediana do
    treino no faltante, indicador de faltante (se houve faltante no treino) e padronizacao."""
    regras = []
    for col in Xtr.columns:
        v = Xtr[col]
        if col in CATEGORICAS:
            regras.append((col, "cat", sorted(v.dropna().unique())))
        else:
            med = v.median()
            med = 0.0 if pd.isna(med) else float(med)
            m, dp = v.mean(), v.std()
            m = med if pd.isna(m) else float(m)
            dp = 1.0 if (pd.isna(dp) or dp == 0) else float(dp)
            regras.append((col, "num", (med, m, dp, bool(v.isna().any()))))
    return regras


def _aplica_transformacao(X: pd.DataFrame, regras) -> pd.DataFrame:
    out = {}
    for col, tipo, par in regras:
        v = X[col]
        if tipo == "cat":
            for nivel in par:
                out[f"{col}={nivel:g}"] = (v == nivel).astype(np.float32)
            out[f"{col}=faltante"] = v.isna().astype(np.float32)
        else:
            med, m, dp, ind = par
            out[col] = ((v.fillna(med) - m) / dp).astype(np.float32)
            if ind:
                out[f"{col}_faltante"] = v.isna().astype(np.float32)
    return pd.DataFrame(out, index=X.index)


def prepara(nome: str, protocolo: str = "temporal", dobra: int = 0, c: pd.DataFrame | None = None):
    """Matriz pronta para o modelo: (X_treino, y_treino, X_teste, y_teste), com o
    pre-processamento fixo do benchmark ajustado so no treino da particao.

        Xtr, ytr, Xte, yte = prepara("sinan_lv_obito", "cv", 0)
    """
    c = carrega(nome) if c is None else c
    te = particoes(nome, c)[(protocolo, dobra)]
    X = c.drop(columns=["outcome", "periodo"])
    y = c["outcome"].to_numpy()
    regras = _ajusta_transformacao(X[~te])
    return _aplica_transformacao(X[~te], regras), y[~te], _aplica_transformacao(X[te], regras), y[te]


def constroi(nomes=None) -> pd.DataFrame:
    COORTES.mkdir(parents=True, exist_ok=True)
    resumo = []
    for nome in nomes or TAREFAS:
        c = TAREFAS[nome]()
        c.to_parquet(COORTES / f"{nome}.parquet", index=False)
        X = c.drop(columns=["outcome", "periodo"])
        resumo.append({"tarefa": nome, "pacientes": len(c), "eventos": int(c["outcome"].sum()),
                       "taxa_%": round(100 * c["outcome"].mean(), 1), "preditores": X.shape[1],
                       "faltante_%": round(100 * X.isna().mean().mean(), 1)})
    return pd.DataFrame(resumo)


def carrega(nome: str) -> pd.DataFrame:
    return pd.read_parquet(COORTES / f"{nome}.parquet")


if __name__ == "__main__":
    if sys.argv[1] == "constroi":
        print(constroi(sys.argv[2:] or None).to_string(index=False))
