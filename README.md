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

- **11-stage gated workflow**: Intake → Literature harvest & BibTeX verification → Author block → Abstract → Index Terms → Introduction → Related Work / Literature Survey → Methodology → Experimental Study / Results and Discussion → Conclusion → References & PDF validation.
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
