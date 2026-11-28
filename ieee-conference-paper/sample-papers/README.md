# Sample Papers

Place your IEEE conference papers in this directory.

The agent will read them to learn your formatting patterns, writing style, section structure, figure conventions, table styles, citation density, and sentence rhythm — without using any of their content in generated output.

## How to use

1. Drop one or more IEEE conference papers here as PDF, `.tex`, or both.
2. Tell the agent: "Learn from the papers in `sample-papers/`."
3. The agent will analyse them and extract:
   - **Layout patterns** — how the author block, section headings, figures and tables are arranged.
   - **Writing style** — sentence length distribution, active/passive ratio, hedge phrases, transition words.
   - **Citation density** — references per page, citation placement patterns.
   - **Figure and table conventions** — caption style, numbering, axis label format.
   - **Abstract structure** — which of the four moves (problem / gap / approach / result) are present and in what order.
   - **Page budget split** — how the author distributes content across sections.
4. The extracted patterns guide every section draft and formatting decision for your paper. No content from these papers appears in your paper.

## Privacy note

Papers placed here stay on your machine. Nothing is uploaded. The agent reads them locally, the same way it reads any other file in your workspace.

## Supported formats

| Format | What is extracted |
|---|---|
| `.pdf` | Layout, font sizes, column widths, figure placement (via `pdfplumber`) |
| `.tex` | Full structure: macros, environments, BibTeX keys, comment patterns |
| `.tex` + `.bib` | As above, plus citation style and reference field completeness |

## Naming

Any filename is fine. If you have multiple papers, name them so you can tell them apart:

```
sample-papers/
  paper-venue-year.pdf
  paper-venue-year.tex
  paper-venue-year.bib
```
