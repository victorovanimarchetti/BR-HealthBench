"""Converte os .dbc do DATASUS em Parquet, so com as colunas usadas pelas tarefas.

    python dbc_para_parquet.py <pasta_dbc> <saida.parquet> COL1,COL2,... [PADRAO_GLOB]

Le o .dbc com `pyreaddbc` (Linux/WSL) ou, se ele nao estiver instalado, com `datasus-dbc`
(tem wheel para Windows ate o Python 3.12). Os .dbf temporarios vao para a pasta da saida.
Imprime so contagens.
"""
import os
import sys
import tempfile
from pathlib import Path

import pandas as pd
from dbfread import DBF

try:
    from pyreaddbc import dbc2dbf
except ImportError:  # Windows
    from datasus_dbc import decompress as dbc2dbf


def converte(pasta: Path, saida: Path, cols, padrao="*.dbc"):
    partes = []
    for arq in sorted(pasta.glob(padrao)):
        with tempfile.TemporaryDirectory(dir=saida.parent) as tmp:
            dbf = os.path.join(tmp, arq.stem + ".dbf")
            dbc2dbf(str(arq), dbf)
            tab = DBF(dbf, encoding="latin-1", char_decode_errors="replace")
            usar = [c for c in cols if c in tab.field_names]
            d = pd.DataFrame(({c: r[c] for c in usar} for r in tab), columns=usar)
        d = d.astype(str).astype("string[pyarrow]")  # string do Arrow: cabe na memoria com milhoes de linhas
        d["ARQUIVO"] = pd.Series(arq.stem, index=d.index, dtype="string[pyarrow]")
        partes.append(d)
        print(arq.name, len(d), flush=True)
    pd.concat(partes, ignore_index=True).to_parquet(saida, index=False)
    print("total", sum(len(p) for p in partes))


if __name__ == "__main__":
    converte(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3].split(","), *(sys.argv[4:5] or []))
