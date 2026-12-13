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


# ---------- Ampliação (desvio D4) ----------
BR_BLOCO = ('(Brazil[tiab] OR Brazil[mh] OR Brazilian[tiab] OR SIVEP[tiab] OR SINASC[tiab] OR SINAN[tiab]'
            ' OR DATASUS[tiab] OR "SIH-SUS"[tiab] OR "SIH/SUS"[tiab])')
PR_BLOCO = ('(predict*[tiab] OR prognos*[tiab] OR "machine learning"[tiab] OR "deep learning"[tiab]'
            ' OR "risk score"[tiab] OR score[ti] OR nomogram[tiab] OR "risk model"[tiab])')
AU_BLOCO = ('(AUC[tiab] OR AUROC[tiab] OR "area under"[tiab] OR "C-statistic"[tiab] OR "C statistic"[tiab]'
            ' OR "ROC"[tiab] OR "receiver operating"[tiab] OR "c-index"[tiab] OR discriminat*[tiab]'
            ' OR "ROC Curve"[mh])')
SIS_BLOCO = ('(SIVEP[tiab] OR SINASC[tiab] OR SINAN[tiab] OR DATASUS[tiab] OR "SIH-SUS"[tiab]'
             ' OR "SIH/SUS"[tiab] OR SIHSUS[tiab] OR "e-SUS"[tiab] OR "Information System"[tiab]'
             ' OR "Sistema de Informacao"[tiab] OR notifiable[tiab] OR "surveillance system"[tiab]'
             ' OR "national database"[tiab] OR nationwide[tiab] OR "Unified Health System"[tiab]'
             ' OR OpenDataSUS[tiab] OR "public data"[tiab] OR "open data"[tiab] OR "publicly available"[tiab]'
             ' OR "secondary data"[tiab] OR registry[tiab] OR "Brazilian Ministry of Health"[tiab])')
EST_BLOCO = ('("Sao Paulo"[tiab] OR "Rio de Janeiro"[tiab] OR "Minas Gerais"[tiab] OR "Rio Grande do Sul"[tiab]'
             ' OR Bahia[tiab] OR Pernambuco[tiab] OR Parana[tiab] OR Ceara[tiab] OR Goias[tiab]'
             ' OR "Santa Catarina"[tiab] OR Amazonas[tiab] OR Para[tiab] OR "Espirito Santo"[tiab]'
             ' OR "Porto Alegre"[tiab] OR "Belo Horizonte"[tiab] OR Recife[tiab] OR Salvador[tiab]'
             ' OR Fortaleza[tiab] OR Curitiba[tiab] OR Brasilia[tiab] OR Manaus[tiab])')
PUBMED_AMPLIACAO = {
    "sem_discriminacao": f"{BR_BLOCO} AND {PR_BLOCO} AND {SIS_BLOCO} NOT {AU_BLOCO}",
    "estados_cidades": f"{EST_BLOCO} NOT {BR_BLOCO} AND {PR_BLOCO} AND {AU_BLOCO}",
}


def _pubmed_fetch(pmids):
    linhas = []
    for i in range(0, len(pmids), 200):
        xml = _get(EUTILS + "efetch.fcgi?" + urllib.parse.urlencode(
            {"db": "pubmed", "id": ",".join(pmids[i:i + 200]), "retmode": "xml"}))
        for art in ET.fromstring(xml).findall(".//PubmedArticle"):
            t = art.find(".//ArticleTitle")
            doi = ""
            for aid in art.findall("./PubmedData/ArticleIdList/ArticleId"):
                if aid.get("IdType") == "doi":
                    doi = (aid.text or "").lower()
            linhas.append({"fonte": "pubmed", "id": art.findtext(".//PMID"), "doi": doi,
                           "primeiro_autor": art.findtext(".//AuthorList/Author/LastName") or "",
                           "ano": art.findtext(".//PubDate/Year") or (art.findtext(".//PubDate/MedlineDate") or "")[:4],
                           "revista": art.findtext(".//Journal/ISOAbbreviation") or "",
                           "titulo": "".join(t.itertext()) if t is not None else "",
                           "tipo": ";".join(x.text or "" for x in art.findall(".//PublicationType")),
                           "resumo": " ".join("".join(a.itertext()) for a in art.findall(".//AbstractText"))})
        time.sleep(0.4)
    return linhas


def pubmed_ampliacao():
    for nome, q in PUBMED_AMPLIACAO.items():
        params = {"db": "pubmed", "term": q, "retmax": 10000, "datetype": "pdat",
                  "mindate": "1900/01/01", "maxdate": DATA_FINAL, "retmode": "json"}
        res = json.loads(_get(EUTILS + "esearch.fcgi?" + urllib.parse.urlencode(params)))["esearchresult"]
        print(f"PubMed {nome}: {res['count']}")
        linhas = _pubmed_fetch(res["idlist"])
        for l in linhas:
            l["bloco"] = nome
        _grava(f"pubmed_ampliacao_{nome}_{HOJE}.csv", linhas)
        (EXPORTS / f"pubmed_ampliacao_{nome}_{HOJE}_query.txt").write_text(
            q + f"\n\nData final: {DATA_FINAL}\nRodado em: {HOJE}\nRegistros: {res['count']}\n", encoding="utf-8")
        time.sleep(1)


ARXIV_QUERY = ('(all:Brazil OR all:Brazilian OR all:DATASUS OR all:SIVEP OR all:SINASC OR all:SINAN'
               ' OR all:"SIH-SUS" OR all:"Unified Health System")'
               ' AND (all:prediction OR all:predict OR all:predicting OR all:prognosis OR all:prognostic'
               ' OR all:"machine learning" OR all:"deep learning" OR all:classifier OR all:"risk score")'
               ' AND (all:health OR all:mortality OR all:patients OR all:hospital OR all:disease'
               ' OR all:clinical OR all:births OR all:COVID OR all:tuberculosis OR all:dengue)')


def arxiv():
    linhas, inicio = [], 0
    ns = {"a": "http://www.w3.org/2005/Atom"}
    while True:
        url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
            {"search_query": ARXIV_QUERY, "start": inicio, "max_results": 200})
        entradas = ET.fromstring(_get(url)).findall("a:entry", ns)
        for e in entradas:
            linhas.append({"fonte": "arxiv", "id": e.findtext("a:id", namespaces=ns).split("/abs/")[-1],
                           "doi": (e.findtext("{http://arxiv.org/schemas/atom}doi") or "").lower(),
                           "primeiro_autor": (e.findtext("a:author/a:name", namespaces=ns) or "").split()[-1:][0] if e.findtext("a:author/a:name", namespaces=ns) else "",
                           "ano": (e.findtext("a:published", namespaces=ns) or "")[:4],
                           "revista": "arXiv", "titulo": " ".join((e.findtext("a:title", namespaces=ns) or "").split()),
                           "tipo": "preprint",
                           "resumo": " ".join((e.findtext("a:summary", namespaces=ns) or "").split())})
        if len(entradas) < 200:
            break
        inicio += 200
        time.sleep(3)
    print(f"arXiv: {len(linhas)}")
    _grava(f"arxiv_{HOJE}.csv", linhas)
    (EXPORTS / f"arxiv_{HOJE}_query.txt").write_text(ARXIV_QUERY + f"\nRodado em: {HOJE}\nRegistros: {len(linhas)}\n", encoding="utf-8")


EPMC_QUERY = ('SRC:PPR AND (Brazil OR Brazilian OR DATASUS OR SIVEP OR SINASC OR SINAN OR "SIH-SUS" OR "SIH/SUS")'
              ' AND (predict* OR prognos* OR "machine learning" OR "deep learning" OR "risk score" OR nomogram'
              ' OR "risk model")'
              ' AND (AUC OR AUROC OR "area under" OR "C-statistic" OR "C statistic" OR ROC'
              ' OR "receiver operating" OR "c-index" OR discriminat*)'
              ' AND FIRST_PDATE:[1900-01-01 TO 2026-12-13]')


def preprints():
    linhas, cursor = [], "*"
    while True:
        url = "https://www.ebi.ac.uk/europepmc/webservices/rest/search?" + urllib.parse.urlencode(
            {"query": EPMC_QUERY, "format": "json", "resultType": "core", "pageSize": 1000, "cursorMark": cursor})
        res = json.loads(_get(url))
        for r in res.get("resultList", {}).get("result", []):
            linhas.append({"fonte": "preprint", "id": r.get("id"), "doi": (r.get("doi") or "").lower(),
                           "primeiro_autor": (r.get("authorString") or "").split(",")[0].split(" ")[0],
                           "ano": r.get("pubYear", ""), "revista": (r.get("bookOrReportDetails") or {}).get("publisher", "") or r.get("source", ""),
                           "titulo": r.get("title", ""), "tipo": "preprint", "resumo": r.get("abstractText", "")})
        nxt = res.get("nextCursorMark")
        if not nxt or nxt == cursor or not res.get("resultList", {}).get("result"):
            break
        cursor = nxt
    print(f"Preprints (Europe PMC, PPR): {len(linhas)} de {res.get('hitCount')}")
    _grava(f"preprints_{HOJE}.csv", linhas)
    (EXPORTS / f"preprints_{HOJE}_query.txt").write_text(EPMC_QUERY + f"\nRodado em: {HOJE}\nRegistros: {len(linhas)}\n", encoding="utf-8")


SBC_EVENTOS = ["sbcas", "kdmile", "bracis", "sbbd", "eniac"]
SBC_TERMOS = ["SIVEP", "SINASC", "SINAN", "SIH", "DATASUS", "OpenDataSUS", "SUS", "SIM mortalidade",
              "e-SUS", "dados abertos saúde", "Brasil", "brasileiro", "Brazil", "Brazilian"]


def sbc():
    import html as _h
    import re
    vistos = {}
    for ev in SBC_EVENTOS:
        for termo in SBC_TERMOS:
            pagina = 1
            while True:
                url = (f"https://sol.sbc.org.br/index.php/{ev}/search/search?"
                       + urllib.parse.urlencode({"query": termo, "searchPage": pagina}))
                try:
                    h = _get(url).decode("utf-8", "replace")
                except Exception as e:
                    print(f"  falhou {ev} {termo} p{pagina}: {e}")
                    break
                achados = re.findall(r'<a href="(https://sol\.sbc\.org\.br/index\.php/' + ev + r'/article/view/\d+)"[^>]*>\s*(.*?)\s*</a>', h, re.S)
                novos = 0
                for u, t in achados:
                    t = " ".join(_h.unescape(re.sub(r"<[^>]+>", "", t)).split())
                    if u not in vistos:
                        vistos[u] = {"fonte": "sbc", "id": u, "evento": ev, "titulo": t, "consultas": []}
                        novos += 1
                    vistos[u]["consultas"].append(termo)
                if 'class="next"' not in h or not achados:
                    break
                pagina += 1
                time.sleep(1)
            time.sleep(1)
    # resumo e ano de cada artigo, pelas meta tags
    for v in vistos.values():
        try:
            h = _get(v["id"]).decode("utf-8", "replace")
            meta = lambda n: (re.search(r'<meta name="' + re.escape(n) + r'"[^>]*?content="([^"]*)"', h) or [None, ""])[1]
            v["resumo"] = _h.unescape(meta("DC.Description"))
            v["ano"] = meta("citation_date")[:4]
            v["doi"] = meta("citation_doi").lower()
            v["primeiro_autor"] = meta("citation_author").split(",")[0]
            v["revista"] = meta("citation_conference_title") or v["evento"]
        except Exception:
            v["resumo"] = ""
        time.sleep(0.5)
    linhas = [{**v, "consultas": " | ".join(v["consultas"])} for v in vistos.values()]
    print(f"SBC OpenLib: {len(linhas)} artigos distintos")
    _grava(f"sbc_{HOJE}.csv", linhas)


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
    {"pubmed": pubmed, "github": github, "hf": hf, "openml": openml,
     "pubmed_ampliacao": pubmed_ampliacao, "arxiv": arxiv, "preprints": preprints, "sbc": sbc}[sys.argv[1]]()
