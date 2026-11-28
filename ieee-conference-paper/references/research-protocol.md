# Research protocol (Stage 1)

Goal: a verified pool of 15-25 real papers, a benchmark of 10-20 published IEEE conference papers, and a clean `references.bib`. Do all of this autonomously; show the user only the final compact pool table.

## Contents
1. Derive queries
2. Search and select
3. Verify every paper
4. Extract notes for each pool paper
5. Benchmark the format and length
6. Build references.bib
7. Show the pool

## 1. Derive queries
From the title, write 4-6 short queries (1-6 words each), each different in angle:
- core topic ("edge caching low-latency streaming")
- method ("graph neural network traffic prediction")
- application domain ("sensor network anomaly detection")
- dataset or benchmark ("dataset name + task")
- survey or review ("survey <topic>")
- a foundational concept the topic builds on

If the topic is unfamiliar, run one broad query first and learn the vocabulary before the others.

## 2. Search and select
Use web search (and web fetch to open pages). Prefer, in order: IEEE Xplore, ACM Digital Library, Springer, Elsevier, arXiv (with DOI or arXiv id), Semantic Scholar, publisher pages. Aim for:
- at least 20 candidates, keep 15-25;
- about 70% from the last five years, plus 2-3 foundational or survey works;
- at least half from IEEE or ACM venues when the topic allows;
- a spread of methods, not twenty variants of one idea;
- no predatory-journal or unverifiable sources.

When more than one search result could match what you are looking for, open the pages and decide by the most specific details (method name, dataset, numbers), not by the first plausible hit.

## 3. Verify every paper
A paper enters the pool only after you have seen it on a real page (publisher, Xplore, arXiv, or Crossref) and confirmed all of: title, full author list, venue, year, and DOI or arXiv id. Then run `scripts/verify_refs.py references.bib`, which queries Crossref and arXiv and flags mismatches. If the sandbox has no internet access to those hosts, the script reports `ERROR` for every entry; in that case open each DOI or arXiv page with web fetch and compare title, authors, venue and year by hand, and say in the pool table which entries were verified that way. If a paper cannot be confirmed, drop it and replace it. Never fill in a missing field from memory.

## 4. Extract notes for each pool paper
Keep these notes in `.ieee-state.json` (not in the paper):
- citation key (`lastname2024keyword`)
- one-sentence contribution
- method
- dataset or setting
- headline result (copy the exact number and metric from the page)
- stated limitation
- which paper section it will support (intro / related work / method / results)

Use these notes, not your memory, when writing the paper. Paraphrase fully; do not mirror the source's sentences. Direct quotes are rare and under 15 words.

## 5. Benchmark the format and length
Open 10-20 published IEEE conference papers on the same or a neighbouring topic (full text where accessible; otherwise the abstract page plus a few open-access ones). Record in a short table the average and range of:
- abstract word count and how it is structured (problem, gap, approach, results)
- introduction paragraphs
- related-work length and style (grouped by theme or by chronology)
- figures, tables, equations
- results subsections
- conclusion length
- reference count
- how results are reported (tables, plots, which metrics)

Use the averages to set word budgets in the section guide. If a paper cannot be opened in full text, say how many you could actually inspect and base the averages only on those.

## 6. Build references.bib
Create one BibTeX entry per pool paper using `references/citation-guide.md`. Use `@inproceedings` for conference papers, `@article` for journals, `@misc` for arXiv-only or web, `@book`, `@techreport`, `@standard`-style via `@misc` with `howpublished`. Include `doi` whenever one exists. Abbreviate first names to initials as IEEE style requires (`IEEEtran.bst` does this if you give full names).

## 7. Show the pool
One table: `#`, first author and year, venue, one-line contribution, why it is in the pool. Ask one question: approve, or name the papers to swap. Do not paste long summaries.
