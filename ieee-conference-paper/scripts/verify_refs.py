#!/usr/bin/env python3
"""Check that every entry in a BibTeX file is a real publication (Crossref + arXiv).

Usage:
  python verify_refs.py references.bib [--mailto you@example.org] [--offline] [--json out.json]

For each entry: look up the DOI on Crossref (or the arXiv id on arXiv), compare title, first-author
surname and year, and report OK / MISMATCH / NOT FOUND / NO-ID. Entries without an identifier are
searched by title on Crossref and any match is shown as a suggestion, never silently accepted.
Needs internet access (api.crossref.org, export.arxiv.org). --offline only checks required fields.
Exit code: 0 all OK, 1 mismatches or not found, 2 network problems.
"""
import argparse, difflib, json, re, sys, time, urllib.parse, urllib.request, urllib.error
import xml.etree.ElementTree as ET

REQUIRED = {
    "article": ["author", "title", "journal", "year"],
    "inproceedings": ["author", "title", "booktitle", "year"],
    "book": ["author", "title", "publisher", "year"],
    "misc": ["title", "year"],
    "techreport": ["author", "title", "institution", "year"],
}


def parse_bib(text):
    entries = []
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", text):
        kind, key, start = m.group(1).lower(), m.group(2), m.end()
        depth, i = 1, start
        while i < len(text) and depth:
            depth += {"{": 1, "}": -1}.get(text[i], 0)
            i += 1
        body = text[start:i - 1]
        fields = {}
        for fm in re.finditer(r"(\w+)\s*=\s*", body):
            name, j = fm.group(1).lower(), fm.end()
            if j >= len(body): continue
            if body[j] == "{":
                d, k = 1, j + 1
                while k < len(body) and d:
                    d += {"{": 1, "}": -1}.get(body[k], 0)
                    k += 1
                val = body[j + 1:k - 1]
            elif body[j] == '"':
                k = body.index('"', j + 1)
                val = body[j + 1:k]
            else:
                val = re.match(r"[^,\n]*", body[j:]).group(0)
            fields.setdefault(name, re.sub(r"\s+", " ", val).strip())
        if kind not in ("comment", "string", "preamble"):
            entries.append({"key": key, "type": kind, "fields": fields})
    return entries


def norm(s):
    s = re.sub(r"\\[a-zA-Z]+|[{}$\\]", "", s or "")
    return re.sub(r"[^a-z0-9 ]", "", s.lower()).strip()


def sim(a, b):
    return difflib.SequenceMatcher(None, norm(a), norm(b)).ratio()


def first_surname(authors):
    if not authors: return ""
    first = re.split(r"\s+and\s+", authors)[0]
    if "," in first: return norm(first.split(",")[0])
    return norm(first.split()[-1]) if first.split() else ""


def get(url, mailto):
    req = urllib.request.Request(url, headers={"User-Agent": f"ieee-conference-paper-skill/1.0 (mailto:{mailto or 'none@example.org'})"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8", "replace")


def crossref_by_doi(doi, mailto):
    data = json.loads(get("https://api.crossref.org/works/" + urllib.parse.quote(doi), mailto))["message"]
    return crossref_norm(data)


def crossref_norm(d):
    year = None
    for k in ("issued", "published-print", "published-online"):
        if d.get(k, {}).get("date-parts", [[None]])[0][0]:
            year = d[k]["date-parts"][0][0]; break
    authors = d.get("author", [])
    return {"title": (d.get("title") or [""])[0], "year": year, "surname": norm(authors[0].get("family", "")) if authors else "",
            "doi": d.get("DOI"), "venue": (d.get("container-title") or [""])[0]}


def crossref_search(title, mailto):
    url = "https://api.crossref.org/works?rows=1&query.bibliographic=" + urllib.parse.quote(title)
    items = json.loads(get(url, mailto))["message"].get("items", [])
    return crossref_norm(items[0]) if items else None


def arxiv_by_id(aid, mailto):
    xml = get("https://export.arxiv.org/api/query?id_list=" + urllib.parse.quote(aid), mailto)
    ns = {"a": "http://www.w3.org/2005/Atom"}
    e = ET.fromstring(xml).find("a:entry", ns)
    if e is None or e.find("a:title", ns) is None or "Error" in (e.find("a:title", ns).text or ""):
        return None
    au = e.find("a:author/a:name", ns)
    return {"title": re.sub(r"\s+", " ", e.find("a:title", ns).text).strip(), "year": int(e.find("a:published", ns).text[:4]),
            "surname": norm(au.text.split()[-1]) if au is not None else "", "doi": None, "venue": "arXiv"}


def check(entry, mailto, offline):
    f = entry["fields"]
    missing = [r for r in REQUIRED.get(entry["type"], ["title", "year"]) if not f.get(r)]
    if missing:
        return "INCOMPLETE", f"missing fields: {', '.join(missing)}"
    if offline:
        return "OK-OFFLINE", "fields present (not verified online)"
    doi = f.get("doi", "").replace("https://doi.org/", "").strip()
    arx = re.search(r"arxiv:?\s*(\d{4}\.\d{4,5}|[a-z\-]+/\d{7})", " ".join(f.get(k, "") for k in ("howpublished", "eprint", "note", "journal")), re.I)
    try:
        if doi:
            rec = crossref_by_doi(doi, mailto)
        elif arx:
            rec = arxiv_by_id(arx.group(1), mailto)
        else:
            rec = crossref_search(f["title"], mailto)
            if rec and sim(rec["title"], f["title"]) >= 0.9:
                return "NO-ID", f"no DOI in entry; closest Crossref match is '{rec['title'][:70]}' doi:{rec['doi']} (add the DOI after checking it is the same paper)"
            return "NOT FOUND", "no DOI/arXiv id and no confident title match; confirm the paper exists or remove it"
    except urllib.error.HTTPError as e:
        return ("NOT FOUND", f"identifier does not resolve (HTTP {e.code})") if e.code == 404 else ("ERROR", f"HTTP {e.code}")
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        return "ERROR", f"network problem: {e}"
    if rec is None:
        return "NOT FOUND", "identifier returned nothing"
    problems = []
    s = sim(rec["title"], f["title"])
    if s < 0.85: problems.append(f"title differs (similarity {s:.2f}): registry says '{rec['title'][:70]}'")
    try:
        if rec["year"] and abs(int(re.search(r"\d{4}", f["year"]).group(0)) - int(rec["year"])) > 1:
            problems.append(f"year {f['year']} vs registry {rec['year']}")
    except (AttributeError, ValueError):
        pass
    fs = first_surname(f.get("author", ""))
    if fs and rec["surname"] and fs != rec["surname"] and fs not in rec["surname"] and rec["surname"] not in fs:
        problems.append(f"first author '{fs}' vs registry '{rec['surname']}'")
    return ("MISMATCH", "; ".join(problems)) if problems else ("OK", f"matches {rec['venue'][:40] or 'registry'} {rec['year']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("bib"); ap.add_argument("--mailto", default=""); ap.add_argument("--offline", action="store_true"); ap.add_argument("--json")
    a = ap.parse_args()
    entries = parse_bib(open(a.bib, errors="ignore").read())
    if not entries:
        sys.exit("No BibTeX entries found.")
    results, net_err, bad = [], 0, 0
    for e in entries:
        status, msg = check(e, a.mailto, a.offline)
        results.append({"key": e["key"], "status": status, "message": msg})
        print(f"[{status:10s}] {e['key']}: {msg}")
        net_err += status == "ERROR"; bad += status in ("MISMATCH", "NOT FOUND", "INCOMPLETE")
        if not a.offline: time.sleep(0.15)
    print(f"\n{len(entries)} entries: " + ", ".join(f"{s} {sum(r['status'] == s for r in results)}" for s in sorted({r['status'] for r in results})))
    if a.json: json.dump(results, open(a.json, "w"), indent=2)
    sys.exit(1 if bad else 2 if net_err else 0)


if __name__ == "__main__":
    main()
