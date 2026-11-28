# Open Source Agent Skills

A collection of open-source AI agent skills compatible with [skills.sh](https://skills.sh) and standard agent skill loaders.

## Install

```bash
npx skills add abhiraj-bambhore/ieee-conference-paper-skill
```

Or install the specific skill directly:

```bash
npx skills add abhiraj-bambhore/ieee-conference-paper-skill --skill ieee-conference-paper
```

## Available Skills

### [`ieee-conference-paper`](./ieee-conference-paper)

Write, format, humanize, and validate IEEE conference papers (`IEEEtran`, two-column, max 6 pages) from title to compiled PDF with verified citations.

- **11-stage gated workflow**:

  | Stage | Step | What happens |
  |---|---|---|
  | 0 | **Intake** | Collect title, conference/CFP, review mode, page size, and output format |
  | 1 | **Research Harvest** | Search, benchmark, and verify 15–25 real references into `references.bib` |
  | 2 | **Authors** | Format 3-per-row author block (or anonymize for double-blind review) |
  | 3 | **Abstract** | Draft 150–250 word 4-move summary (problem, gap, approach, results) |
  | 4 | **Index Terms** | Select 4–8 alphabetical IEEE taxonomy keywords |
  | 5 | **Introduction** | Context, problem gap, concrete contributions, and paper organization |
  | 6 | **Related Work / Literature Survey** | Thematic clusters with headline results and gap statement |
  | 7 | **Methodology** | System design, vector diagrams, and numbered equations |
  | 8 | **Experimental Study & Results** | Setup, real-data tables/plots, baseline comparisons, and limitations |
  | 9 | **Conclusion** | Key findings with numbers, limitations, and future work |
  | 10–11 | **References & Validation** | Verify DOIs/arXiv IDs, compile LaTeX, and validate every PDF page |
- **Built-in scripts**:
  - `scripts/verify_refs.py` — Crossref & arXiv verification (prevents fabricated citations).
  - `scripts/validate_ieee.py` — Page-by-page IEEE PDF format validator (margins, fonts, columns, captions, references).
  - `scripts/section_stats.py` — Word count and 6-page budget estimator.
  - `scripts/build.sh` — `pdflatex` + `bibtex` build loop.
- **Style calibration**: Drop reference papers into `sample-papers/` locally to calibrate section naming, word budgets, and writing rhythm without copying any content.
- **Double-blind & camera-ready support**: Supports anonymous review drafts as well as final camera-ready checks (IEEE PDF eXpress & eCF).

## Official IEEE Resources

- [IEEE Conference Paper Templates](https://www.ieee.org/conferences/publishing/templates.html) — Official LaTeX (`IEEEtran`) and Word conference templates
- [IEEE Template Selector](https://template-selector.ieee.org/) — Find the exact template for your target conference
- [IEEE Conference Author Center](https://conferences.ieeeauthorcenter.ieee.org/) — Official formatting, submission, and PDF eXpress guidelines
- [IEEE Xplore](https://ieeexplore.ieee.org/) — Explore published IEEE conference proceedings and papers

## License

[MIT](./LICENSE)
