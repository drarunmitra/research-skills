"""Check that references exist, using PubMed and Crossref. Standard library only.

Usage:
    python -I check_refs.py refs.csv ref_check.csv

refs.csv columns (header required):
    key,author,title,year,volume,page,journal
One row per distinct reference. Collect them from every AI run first and
de-duplicate. Use the first page only (for example e103, not e103-e120).

What it checks: that a record with the same title exists in PubMed (found by
journal + volume + first page, then confirmed by title; title search is the
fallback), and, when Crossref returns a hit whose title AND journal match, the
DOI. It does NOT check that the paper supports the sentence it was cited for.
Read the paper for that.

Why the journal check: Crossref often returns look-alike items (a news piece
with the same title, a different journal). A title match alone gave wrong DOIs
for four of thirteen real papers in a test, so a DOI is recorded only when the
journal also matches.

Output columns: key, journal_as_cited, year_as_cited, volume_as_cited,
first_page_as_cited, crossref_title_similarity, crossref_title, doi,
crossref_year, crossref_volume, crossref_pages, year_match, volume_match,
first_page_match, pubmed_ids, exists_title_match.
A reference marked NO MATCH needs a manual search before you call it fabricated:
the citation may be garbled, not invented. Grey literature (reports) cannot be
checked this way: put the word "grey" in the journal column and it is skipped.
"""
import csv
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from difflib import SequenceMatcher

UA = {"User-Agent": "reference-existence-check/1.0"}
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r)


def norm(s):
    s = (s or "").lower().replace("β", "beta")
    return re.sub(r"[^a-z0-9 ]+", " ", s)


def sim(a, b):
    return SequenceMatcher(None, norm(a), norm(b)).ratio()


def crossref(author, title):
    q = urllib.parse.urlencode({"query.bibliographic": f"{title} {author}", "rows": 3})
    items = get("https://api.crossref.org/works?" + q)["message"]["items"]
    best = None
    for it in items:
        t = (it.get("title") or [""])[0]
        s = sim(t, title)
        if best is None or s > best[0]:
            yr = (it.get("issued", {}).get("date-parts") or [[None]])[0][0]
            cont = " ".join(it.get("container-title") or []) + " " + " ".join(it.get("short-container-title") or [])
            best = (s, t, it.get("DOI", ""), yr, it.get("volume", ""),
                    it.get("page", "") or it.get("article-number", ""), cont)
    return best or (0.0, "", "", "", "", "", "")


def _summaries(ids):
    return get(EUTILS + "esummary.fcgi?db=pubmed&retmode=json&id=" + ",".join(ids))["result"]


def pubmed(title, journal, vol, page, year):
    if not (journal and vol and page):
        return []
    term = urllib.parse.quote(f'"{journal}"[Journal] AND {vol}[Volume] AND {page}[Page]')
    ids = get(EUTILS + f"esearch.fcgi?db=pubmed&retmode=json&term={term}")["esearchresult"].get("idlist", [])
    if ids:
        summ = _summaries(ids)
        hit = [i for i in ids if sim(summ[i].get("title", ""), title) >= 0.8]
        if hit:
            return hit
    term = urllib.parse.quote(" ".join(title.split()[:12]) + "[Title]")
    ids = get(EUTILS + f"esearch.fcgi?db=pubmed&retmode=json&term={term}")["esearchresult"].get("idlist", [])
    if not ids:
        return []
    summ = _summaries(ids)
    return [i for i in ids if sim(summ[i].get("title", ""), title) >= 0.8 and str(year) in summ[i].get("pubdate", "")]


def main(src, dst):
    rows = []
    with open(src, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            key, author, title, year, vol, page, journal = (r[k].strip() for k in
                ("key", "author", "title", "year", "volume", "page", "journal"))
            grey = "grey" in journal.lower()
            try:
                s, t, doi, cyr, cvol, cpage, cont = crossref(author, title)
            except Exception as e:
                s, t, doi, cyr, cvol, cpage, cont = "ERR", str(e), "", "", "", "", ""
            time.sleep(0.4)
            try:
                pm = [] if grey else pubmed(title, journal, vol, page, year)
            except Exception as e:
                pm = ["ERR:" + str(e)]
            time.sleep(0.4)
            j0 = norm(journal).split()[0] if norm(journal).split() else ""
            ok = isinstance(s, float) and s >= 0.85 and (sim(cont, journal) >= 0.35 or (j0 and j0 in norm(cont)))
            if not ok:
                t = doi = cyr = cvol = cpage = ""
            exists = "not checked (grey literature)" if grey else ("yes" if (ok or pm) else "NO MATCH")
            rows.append({
                "key": key, "journal_as_cited": journal, "year_as_cited": year,
                "volume_as_cited": vol, "first_page_as_cited": page,
                "crossref_title_similarity": round(s, 2) if isinstance(s, float) else s,
                "crossref_title": t, "doi": doi, "crossref_year": cyr,
                "crossref_volume": cvol, "crossref_pages": cpage,
                "year_match": (str(cyr) == str(year)) if ok else "",
                "volume_match": (cvol == vol) if ok and vol else "",
                "first_page_match": (str(cpage).split("-")[0] == page) if ok and page else "",
                "pubmed_ids": ";".join(pm), "exists_title_match": exists,
            })
            print(key, exists, rows[-1]["doi"])
    with open(dst, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("wrote", dst)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
