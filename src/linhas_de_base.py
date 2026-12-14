"""Linhas de base do benchmark: regressao logistica e XGBoost sobre a matriz pronta de cada
particao (`tarefas.prepara`), nos dois protocolos fixos. Os modelos sao exemplos; a tarefa,
as particoes e o pre-processamento sao do benchmark.

  cv        validacao cruzada estratificada 5 vezes (semente 0); IC 95% do AUROC pela
            variancia entre dobras com a correcao de Nadeau e Bengio (k = 5, teste/treino = 1/4)
  temporal  treino nos periodos anteriores ao corte da tarefa, teste nos posteriores; IC 95% do
            AUROC por bootstrap (1.000 reamostragens do conjunto de teste)

    python src/linhas_de_base.py [tarefa ...]   -> resultados/linhas_de_base.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb
from scipy import stats
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score

import tarefas as T

RES = T.RAIZ / "resultados"
XGB = {"objective": "binary:logistic", "eta": 0.05, "max_depth": 4, "min_child_weight": 5,
       "subsample": 0.8, "colsample_bytree": 0.8, "lambda": 1.0, "nthread": 4, "verbosity": 0, "seed": 0}


def _xgb(Xtr, ytr, Xte):
    """XGBoost com numero de arvores escolhido em holdout interno de 20% (parada antecipada)."""
    rng = np.random.default_rng(0)
    idx = rng.permutation(len(ytr))
    corte = int(0.8 * len(idx))
    tr, va = idx[:corte], idx[corte:]
    dtr = xgb.DMatrix(Xtr[tr], label=ytr[tr])
    dva = xgb.DMatrix(Xtr[va], label=ytr[va])
    b = xgb.train({**XGB, "eval_metric": "logloss"}, dtr, 2000, evals=[(dva, "va")],
                  early_stopping_rounds=50, verbose_eval=False)
    n = b.best_iteration + 1
    final = xgb.train(XGB, xgb.DMatrix(Xtr, label=ytr), n)
    return final.predict(xgb.DMatrix(Xte)), n


def _metricas(y, p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    lg = np.log(p / (1 - p))
    slope = LogisticRegression(C=1e6).fit(lg[:, None], y).coef_[0, 0]
    return {"auroc": roc_auc_score(y, p), "auprc": average_precision_score(y, p),
            "brier": float(np.mean((p - y) ** 2)), "slope": float(slope)}


def _ajusta(Xtr, ytr, Xte):
    """Os dois modelos recebem a mesma matriz, pronta pelo pre-processamento da tarefa."""
    A, B = Xtr.to_numpy(np.float32), Xte.to_numpy(np.float32)
    lr = LogisticRegression(max_iter=2000, C=1.0).fit(A, ytr)
    p_xgb, _ = _xgb(A, ytr, B)
    return {"logistica": lr.predict_proba(B)[:, 1], "xgboost": p_xgb}


def avalia(nome: str) -> pd.DataFrame:
    c = T.carrega(nome)
    linhas, por = [], {}
    for (protocolo, k), te in T.particoes(nome, c).items():
        Xtr, ytr, Xte, yte = T.prepara(nome, protocolo, k, c)
        preds = _ajusta(Xtr, ytr, Xte)
        if nome == "sinan_lv_obito":  # escore publicado, sem ajuste, sobre as variaveis cruas do teste
            esc = T.escore_coura_vital(c[te]).astype(float)
            preds["escore_coura_vital"] = (esc + 0.5) / 15.0  # escala 0-1 so para as metricas; AUROC nao muda
        for m, p in preds.items():
            por.setdefault((protocolo, m), []).append((_metricas(yte, p), yte, p, len(ytr), len(yte)))
    for (protocolo, m), lst in por.items():
        df = pd.DataFrame([r[0] for r in lst])
        if protocolo == "cv":
            meia = stats.t.ppf(0.975, 4) * np.sqrt(df["auroc"].var(ddof=1) * (1 / 5 + 1 / 4))
            li, ls = df["auroc"].mean() - meia, df["auroc"].mean() + meia
        else:  # bootstrap do conjunto de teste temporal
            _, yt, p, _, _ = lst[0]
            rng, boot = np.random.default_rng(1), []
            for _ in range(1000):
                i = rng.integers(0, len(yt), len(yt))
                if 0 < yt[i].sum() < len(i):
                    boot.append(roc_auc_score(yt[i], p[i]))
            li, ls = np.percentile(boot, 2.5), np.percentile(boot, 97.5)
        linhas.append({"tarefa": nome, "protocolo": protocolo, "modelo": m, **df.mean().to_dict(),
                       "auroc_li": li, "auroc_ls": ls, "n_treino": lst[0][3], "n_teste": lst[0][4]})
    return pd.DataFrame(linhas)


if __name__ == "__main__":
    RES.mkdir(parents=True, exist_ok=True)
    nomes = sys.argv[1:] or list(T.TAREFAS)
    tabs = [avalia(n) for n in nomes]
    novo = pd.concat(tabs, ignore_index=True)
    arq = RES / "linhas_de_base.csv"
    if arq.exists():
        antigo = pd.read_csv(arq)
        novo = pd.concat([antigo[~antigo["tarefa"].isin(nomes)], novo], ignore_index=True)
    novo.to_csv(arq, index=False)
    print(novo.round(3).to_string(index=False))
