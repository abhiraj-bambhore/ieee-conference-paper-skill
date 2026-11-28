#!/usr/bin/env python3
"""Per-section words, figures, tables and a rough page projection for an IEEEtran .tex file.

Usage: python section_stats.py paper/main.tex [--bib paper/references.bib] [--words-per-page 1000] [--limit 6]

The projection is a planning aid (about +/- 0.5 page). The compiled PDF and validate_ieee.py are the authority.
"""
import argparse, re, sys

DEFAULT_BUDGET = {  # fraction of a page, from SKILL.md
    "front": 0.45, "introduction": 0.6, "related": 0.7, "method": 1.1, "experiment": 1.45,
    "conclusion": 0.2, "references": 0.8,
}


def strip_tex(t):
    t = re.sub(r"(?m)(?<!\\)%.*$", "", t)
    t = re.sub(r"\\begin\{(figure|table)\*?\}.*?\\end\{\1\*?\}", " ", t, flags=re.S)
    t = re.sub(r"\\begin\{(equation|align|eqnarray)\*?\}.*?\\end\{\1\*?\}", " ", t, flags=re.S)
    t = re.sub(r"\$[^$]*\$", " X ", t)
    t = re.sub(r"\\cite\w*\{[^}]*\}", " [1] ", t)
    t = re.sub(r"\\(label|ref|eqref)\{[^}]*\}", " 1 ", t)
    t = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?", " ", t)
    t = re.sub(r"[{}~\\]", " ", t)
    return t


def words(t):
    return len(re.findall(r"[A-Za-z0-9\u00C0-\u024F][\w\-\u00C0-\u024F'.]*", strip_tex(t)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tex"); ap.add_argument("--bib")
    ap.add_argument("--words-per-page", type=float, default=1000.0)
    ap.add_argument("--limit", type=float, default=6.0)
    a = ap.parse_args()
    tex = open(a.tex, errors="ignore").read()
    body = tex.split("\\begin{document}", 1)[-1]

    abstract = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", body, re.S)
    abs_words = words(abstract.group(1)) if abstract else 0

    parts = re.split(r"\\section\*?\{([^}]*)\}", body)
    secs = []
    for i in range(1, len(parts), 2):
        name, text = parts[i], parts[i + 1]
        text = text.split("\\bibliographystyle")[0].split("\\begin{thebibliography}")[0]
        secs.append({
            "name": name, "words": words(text),
            "figs": len(re.findall(r"\\begin\{figure\*?\}", text)), "figs_wide": len(re.findall(r"\\begin\{figure\*\}", text)),
            "tabs": len(re.findall(r"\\begin\{table\*?\}", text)), "eqs": len(re.findall(r"\\begin\{(equation|align)", text)),
            "cites": len(re.findall(r"\\cite\w*\{", text)), "subs": len(re.findall(r"\\subsection", text)),
        })

    nrefs = 0
    if a.bib:
        try:
            nrefs = len(re.findall(r"(?m)^@\w+\s*\{", open(a.bib, errors="ignore").read()))
        except OSError:
            pass

    def pages_for(s):
        p = s["words"] / a.words_per_page
        p += (s["figs"] - s["figs_wide"]) * 0.15 + s["figs_wide"] * 0.29 + s["tabs"] * 0.11 + s["eqs"] * 0.02 + s["subs"] * 0.01
        return p

    front = 0.40 + abs_words / a.words_per_page
    total = front
    print(f"{'Section':32s}{'words':>7s}{'figs':>6s}{'tabs':>6s}{'eqs':>5s}{'cites':>7s}{'~pages':>8s}")
    print(f"{'Title, authors, abstract (%d w)' % abs_words:32s}{abs_words:7d}{'':6s}{'':6s}{'':5s}{'':7s}{front:8.2f}")
    for s in secs:
        pg = pages_for(s); total += pg
        print(f"{s['name'][:31]:32s}{s['words']:7d}{s['figs']:6d}{s['tabs']:6d}{s['eqs']:5d}{s['cites']:7d}{pg:8.2f}")
    refs_pg = nrefs * 0.035
    total += refs_pg
    print(f"{'References (%d entries)' % nrefs:32s}{'':7s}{'':6s}{'':6s}{'':5s}{'':7s}{refs_pg:8.2f}")
    print(f"\nProjected total: {total:.2f} pages (limit {a.limit:g}).")
    if total > a.limit:
        print(f"OVER by {total - a.limit:.2f} page: trim related work, shrink figures to column width, merge tables, tighten the introduction.")
    elif total > a.limit - 0.3:
        print("Close to the limit: leave about 0.3 page of slack for layout changes.")
    else:
        print(f"Room left: about {a.limit - total:.2f} page.")


if __name__ == "__main__":
    main()
