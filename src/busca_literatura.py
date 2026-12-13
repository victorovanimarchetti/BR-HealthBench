"""Busca da literatura e de benchmarks (protocolo em docs/04_busca/01_protocolo.md).

Uso:
    python src/busca_literatura.py pubmed      # PubMed via E-utilities
    python src/busca_literatura.py github      # repositórios GitHub (precisa do gh autenticado)
    python src/busca_literatura.py hf          # datasets do Hugging Face
    python src/busca_literatura.py openml      # datasets do OpenML

A LILACS (portal BVS) é exportada pelo navegador, porque o portal bloqueia acesso automatizado;
o arquivo exportado fica em docs/04_busca/exports/ com a data no nome.
"""
import csv
import json
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
EXPORTS = RAIZ / "docs" / "04_busca" / "exports"
HOJE = date.today().isoformat()
DATA_FINAL = "2026/12/13"

PUBMED_QUERY = (
    '(Brazil[tiab] OR Brazil[mh] OR Brazilian[tiab] OR SIVEP[tiab] OR SINASC[tiab] OR SINAN[tiab]'
    ' OR DATASUS[tiab] OR "SIH-SUS"[tiab] OR "SIH/SUS"[tiab])'
    ' AND (predict*[tiab] OR prognos*[tiab] OR "machine learning"[tiab] OR "deep learning"[tiab]'
    ' OR "risk score"[tiab] OR score[ti] OR nomogram[tiab] OR "risk model"[tiab])'
    ' AND (AUC[tiab] OR AUROC[tiab] OR "area under"[tiab] OR "C-statistic"[tiab] OR "C statistic"[tiab]'
    ' OR "ROC"[tiab] OR "receiver operating"[tiab] OR "c-index"[tiab] OR discriminat*[tiab]'
    ' OR "ROC Curve"[mh])'
)
# Versão 1 (registrada antes de rodar, abandonada pelo desvio D1): nomes de sistema de informação
# AND predição AND AUROC; 157 registros e só 2 dos 17 estudos conhecidos recuperados.

SISTEMAS = ["SIVEP", "SIVEP-Gripe", "SINASC", "SINAN", "SIH-SUS", "SIHSUS", "DATASUS"]
TERMOS_DATASET = ["SIVEP", "SINASC", "SINAN", "DATASUS", "SIH SUS", "Brazil health", "SUS Brazil"]

EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"


def _get(url, tentativas=3):
    for i in range(tentativas):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "br-healthbench-search/1.0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception:
            if i == tentativas - 1:
                raise
            time.sleep(3)


def pubmed():
    params = {"db": "pubmed", "term": PUBMED_QUERY, "retmax": 10000, "datetype": "pdat",
              "mindate": "1900/01/01", "maxdate": DATA_FINAL, "retmode": "json"}
    res = json.loads(_get(EUTILS + "esearch.fcgi?" + urllib.parse.urlencode(params)))
    pmids = res["esearchresult"]["idlist"]
    print(f"PubMed: {res['esearchresult']['count']} registros")
    linhas = []
    for i in range(0, len(pmids), 200):
        lote = pmids[i:i + 200]
        xml = _get(EUTILS + "efetch.fcgi?" + urllib.parse.urlencode(
            {"db": "pubmed", "id": ",".join(lote), "retmode": "xml"}))
        for art in ET.fromstring(xml).findall(".//PubmedArticle"):
            pmid = art.findtext(".//PMID")
            titulo = "".join(art.find(".//ArticleTitle").itertext()) if art.find(".//ArticleTitle") is not None else ""
            resumo = " ".join("".join(a.itertext()) for a in art.findall(".//AbstractText"))
            ano = art.findtext(".//PubDate/Year") or (art.findtext(".//PubDate/MedlineDate") or "")[:4]
            revista = art.findtext(".//Journal/ISOAbbreviation") or ""
            doi = ""
            for aid in art.findall("./PubmedData/ArticleIdList/ArticleId"):
                if aid.get("IdType") == "doi":
                    doi = (aid.text or "").lower()
            autor = art.findtext(".//AuthorList/Author/LastName") or ""
            tipos = ";".join(t.text or "" for t in art.findall(".//PublicationType"))
            linhas.append({"fonte": "pubmed", "id": pmid, "doi": doi, "primeiro_autor": autor,
                           "ano": ano, "revista": revista, "titulo": titulo, "tipo": tipos,
                           "resumo": resumo})
        time.sleep(0.4)
    _grava(f"pubmed_{HOJE}.csv", linhas)
    (EXPORTS / f"pubmed_{HOJE}_query.txt").write_text(
        PUBMED_QUERY + f"\n\nData final: {DATA_FINAL}\nRodado em: {HOJE}\n"
        f"Registros: {res['esearchresult']['count']}\n", encoding="utf-8")


def github():
    # Cada nome de sistema sozinho, no nome, descrição e README; a triagem separa benchmark de
    # código de artigo, biblioteca de acesso e análise descritiva. (Combinar com "benchmark" ou
    # "prediction" exige os dois termos e devolve quase nada.)
    vistos = {}
    for q in SISTEMAS + ["DATASUS benchmark", "SUS Brazil machine learning"]:
        out = subprocess.run(["gh", "search", "repos", q, "--match", "name,description,readme",
                              "--limit", "1000", "--json",
                              "fullName,description,url,stargazersCount,updatedAt"],
                             capture_output=True, text=True, encoding="utf-8")
        if out.returncode != 0:
            raise RuntimeError(f"gh falhou em '{q}': {out.stderr}")
        res = json.loads(out.stdout or "[]")
        print(f"  {q}: {len(res)}")
        for r in res:
            vistos.setdefault(r["fullName"], {**r, "consultas": []})["consultas"].append(q)
        time.sleep(15)
    linhas = [{"fonte": "github", "id": k, "titulo": v.get("description") or "", "url": v["url"],
               "estrelas": v["stargazersCount"], "atualizado": v["updatedAt"],
               "consultas": " | ".join(v["consultas"])} for k, v in sorted(vistos.items())]
    print(f"GitHub: {len(linhas)} repositórios distintos")
    _grava(f"github_{HOJE}.csv", linhas)


def hf():
    vistos = {}
    for t in TERMOS_DATASET:
        url = "https://huggingface.co/api/datasets?" + urllib.parse.urlencode({"search": t, "limit": 100})
        for d in json.loads(_get(url)):
            vistos.setdefault(d["id"], {"fonte": "huggingface", "id": d["id"], "consultas": []})["consultas"].append(t)
    linhas = [{**v, "consultas": " | ".join(v["consultas"])} for v in vistos.values()]
    print(f"Hugging Face: {len(linhas)} datasets")
    _grava(f"huggingface_{HOJE}.csv", linhas)


def openml():
    vistos = {}
    for t in TERMOS_DATASET:
        url = "https://www.openml.org/api/v1/json/data/list/data_name/" + urllib.parse.quote(t.split()[0])
        try:
            dados = json.loads(_get(url)).get("data", {}).get("dataset", [])
        except Exception:
            dados = []  # o OpenML devolve 412 quando não há resultado
        for d in dados:
            vistos.setdefault(d["did"], {"fonte": "openml", "id": d["did"], "titulo": d["name"], "consultas": []})["consultas"].append(t)
    linhas = [{**v, "consultas": " | ".join(v["consultas"])} for v in vistos.values()]
    print(f"OpenML (nome do dataset): {len(linhas)} datasets")
    _grava(f"openml_{HOJE}.csv", linhas)


def _grava(nome, linhas):
    EXPORTS.mkdir(parents=True, exist_ok=True)
    caminho = EXPORTS / nome
    campos = list(linhas[0].keys()) if linhas else ["fonte", "id"]
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(linhas)
    print(f"  -> {caminho.relative_to(RAIZ)}")


if __name__ == "__main__":
    {"pubmed": pubmed, "github": github, "hf": hf, "openml": openml}[sys.argv[1]]()
