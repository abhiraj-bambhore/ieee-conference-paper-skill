# IEEE conference format spec (IEEEtran, conference mode)

## Contents
1. Source of truth and caveats
2. Page and columns
3. Fonts and sizes
4. Front matter (title, authors, abstract, index terms)
5. Headings
6. Figures, tables, equations
7. References
8. PDF requirements
9. Layout hygiene
10. Validator check to fix
11. Word (.docx) mapping

## 1. Source of truth and caveats
- The official LaTeX class is `IEEEtran` with the `[conference,letterpaper]` option (use `[conference,a4paper]` only when the CFP specifies A4). The US Letter numbers below were **measured from a PDF compiled with IEEEtran 1.8b**. The Word-template and A4 numbers come from IEEE's published conference template as recalled when this skill was written and were **not measured here**; if the conference is strict, check them against the current IEEE template. Where the Word template and the LaTeX class differ slightly (side margins 0.625 in vs about 0.67 in, gutter 0.25 in vs about 0.17 in), both are accepted by IEEE PDF eXpress. Never change class dimensions to "match" the other one.
- A conference-specific template or CFP always overrides this file. If the user supplies one, read it first and list the differences you will follow.
- Page limits, copyright blocks and any "camera-ready" extras come from the conference, not from IEEE. Ask for the CFP link once, and use the 6-page default if there is none.
- "Hybrid" conferences only change attendance mode. The paper format is identical.

## 2. Page and columns
| Item | US Letter (default) | A4 (`[conference,a4paper]`) |
|---|---|---|
| Page | 8.5 x 11 in (612 x 792 pt) | 210 x 297 mm (8.27 x 11.69 in) |
| Top margin (text starts) | about 0.75 in | 19 mm (0.75 in) |
| Bottom margin | about 1.0 in | 43 mm (LaTeX `IEEEtran`) / ~1.0 in (Word A4) |
| Left / right | about 0.65–0.67 in (LaTeX), 0.625 in (Word) | 14.32 mm (0.56–0.63 in) |
| Columns | 2, each 3.50 in (252 pt, 88.9 mm) | 2, each ~3.45 in (248 pt, 87.5 mm) |
| Gutter | about 0.17 in (LaTeX), 0.25 in (Word) | 6.35 mm (0.25 in Word) / ~0.17 in (LaTeX) |
| Full-width width | 7.16 in (LaTeX) | about 7.1 in |

Text is fully justified. The title block, author block and full-width figures span both columns. Maximum length is the conference limit (default 6 pages including references and figures).

## 3. Fonts, sizes, and spacing (Letter, measured)
| Element | Font | Size |
|---|---|---|
| Body text | Times (Nimbus Roman 9 in TeX Live; Times New Roman in Word) | 10 pt, single spacing (~11–12 pt line leading) |
| Title | Times | 24 pt (measured 23.9), centered |
| Author names | Times | 11 pt |
| Affiliation, city, email | Times italic | 9–10 pt |
| Abstract text | Times bold | 9 pt, label "Abstract—" bold italic (em-dash, no space after) |
| Index Terms | Times bold | 9 pt, label "Index Terms—" bold italic (em-dash, no space after) |
| Section headings | Times small caps, centered | 10 pt capital, 8 pt small |
| Subsection headings | Times italic, left | 10 pt |
| Figure and table captions | Times | 8 pt |
| References | Times | 8 pt |
| Footnotes | Times | 8 pt |

Paragraph spacing: **0 pt before and after** (no blank line between paragraphs), with a first-line indent of **about 0.17 in** (`1 em` in `IEEEtran`). Section and subsection spacing is controlled automatically by `IEEEtran` — never insert manual `\vspace` or blank lines. All fonts must be embedded, with no Type 3 fonts. Math uses Computer Modern or Times-compatible math; text in figures may use other embedded fonts.

## 4. Front matter
- Title: sentence-case style with major words capitalized, no trailing period, no abbreviations unless universal, avoid formulas.
- Authors: no academic titles (Dr., Prof.), no job titles. Each author block holds name, department, institution, city and country, email. Up to **three blocks per row**; at most six authors (two rows). For 1–3 authors use one row; for 4–6 use two rows. Use the `\authorcell` macro in `assets/IEEEtran_template.tex` (equal widths, centered, 6 pt between rows). When all authors share the same department and institution, a shared `\IEEEauthorblockA` block below all names is acceptable.
- Abstract: one paragraph of 150–250 words, no citations, no equations, no figure references, abbreviations spelled out. The LaTeX environment `\begin{abstract}` typesets the “Abstract—” em-dash label automatically; never type the label manually.
- Index Terms: 4–8 terms, alphabetical, comma-separated, ends with a period. Typeset in `\begin{IEEEkeywords}`; prints as “Index Terms—” automatically.
## 5. Headings
- Level 1: `I. INTRODUCTION` centered small caps, Roman numerals. `ACKNOWLEDGMENT` and `REFERENCES` are unnumbered.
- Level 2: `A. Subsection` italic, left aligned, capital letters restarting in each section. Subsections routinely run A through F or beyond within a single Methodology or Experiments section in a 6-page paper; this is correct.
- Level 3: `1) Run-in heading.` italic, run into the paragraph.
- Never leave a heading as the last line of a column. Never use more than three levels in six pages.

## 5a. Running headers and footers
- **Submitted conference drafts must have NO running headers, footers, or page numbers.** `IEEEtran` in `conference` mode leaves them blank by default.
- Conference headers (e.g., `"20XX IEEE International Conference..."`), ISBN/copyright footers, and `"Authorized licensed use limited to..."` watermarks seen in published IEEE Xplore PDFs are injected by the publisher after acceptance — never add them to a draft unless the conference CFP explicitly provides camera-ready copyright text.

## 6. Figures, tables, equations
- Figures: caption below, "Fig. 1." with Arabic numerals, 8 pt, centered when one line. Cite as "Fig. 1" (write "Figure 1" only at the start of a sentence). Place near first mention, never more than one page away. Width: one column (3.5 in) or full width (7.16 in), nothing in between.
- Raster images 300 dpi or more at printed size; vector PDF preferred. Text inside figures at least 6-7 pt at printed size. Must be readable in grayscale.
- **Matplotlib users:** set `plt.rcParams["pdf.fonttype"] = 42` before saving PDFs; the default creates Type 3 fonts that IEEE PDF eXpress rejects.
- Tables: caption above, "TABLE I" (Roman numerals) with the title in small caps below it, 8 pt. Horizontal rules only (booktabs), no vertical rules. Cite as "Table I".
- Equations: centered, numbered (1) flush right, referenced as "(1)". Define every symbol right after the equation.
- Units: a space between number and unit ("5 ms", "3.2 kW"). SI units preferred.
- Abbreviations: define at first use ("federated learning (FL)"). Common ones such as IEEE, AC, DC need no definition.

## 7. References
- Heading `REFERENCES` (unnumbered), 8 pt, numbered [1], [2] in order of first citation. IEEE style via `IEEEtran.bst`.
- At least 15 for a six-page paper (20-25 typical). Primary sources preferred. Every entry cited, every citation listed.
- Cite as "[1]", "[2], [3]", "[4]-[6]"; sentence-initial use is "Kumar et al. [4]" or "In [4]," not "[4] shows".
- See `references/citation-guide.md` for BibTeX patterns.

## 8. PDF requirements
- All fonts embedded; no Type 3; PDF/A not required. Compatible with IEEE PDF eXpress (the tool most conferences use to check files).
- No headers, footers or page numbers in the submitted PDF unless the conference says otherwise.
- A first-page copyright or ISBN block appears only when the conference supplies the text.
- File size modest; images downsampled to about 300 dpi, not more.

## 9. Layout hygiene
- Balance the last page's two columns if possible; do not leave the last page nearly empty or ending mid-heading.
- No widows or orphans at column tops and bottoms; no stranded headings.
- Fix overfull lines by rewording, not by squeezing spacing. Do not use negative `\vspace`, `\geometry`, `\setlength` of text dimensions, `titlesec`, `times` package overrides or changed font sizes. They get papers rejected.
- Straight quotes in LaTeX source: write ``text'' not "text".
- Long URLs: `\url{}` from `url`/`hyperref` with line breaking; or shorten.

## 10. Validator check to fix
| Check | Typical fix |
|---|---|
| pages | Trim text (see page budget in SKILL.md), shrink figures to column width, merge tables. Never shrink fonts or margins. |
| fonts-type3 | Re-export figures with embedded outline fonts (Matplotlib `pdf.fonttype 42`, Inkscape "text to path"), or convert with `gs -dPDFSETTINGS=/prepress`. |
| fonts-embedded | Re-save figure PDFs with embedded fonts; recompile. |
| image-dpi | Re-export at 300 dpi at the printed size, or use vector PDF. |
| image-overflow / image-width | Use `\columnwidth` or `\textwidth` (with `figure*`); fix `\includegraphics[width=...]`. |
| margins / columns | Remove geometry packages or wide boxes/tables; use `table*` for wide tables. |
| header-footer | Remove `\pagestyle` or fancyhdr; IEEEtran's default has none. |
| abstract-length | Rewrite to 150-250 words. |
| index-terms | 4-8 terms, alphabetical, end with a period. |
| section-numbering / first-section | Use `\section{}` for numbered sections; Introduction must be first. |
| citation-order / all-references-cited | Use `\cite` in order of first mention; remove unused `.bib` entries or cite them. |
| reference-count | Add verified references from the pool (see research protocol). |
| figure-numbering / table-numbering | Captions come from `\caption`; do not number by hand. |
| figure-referenced / table-referenced | Add a sentence citing "Fig. N" or "Table N" before the float. |
| stranded-heading | Reword the preceding paragraph or move a float so the heading travels with its text. Forced page breaks only as a last resort. |
| last-page-balance | Trim or add a few lines so columns end near the same height; or use IEEE's own method: `\IEEEtriggeratref{N}` plus `\IEEEtriggercmd{\enlargethispage{-5in}}` in the preamble. |
| text-hygiene | Fix quotes, spacing before units, `Fig.` usage, "et al."; delete placeholders. |
| tex-layout-hacks | Remove the override; reword or trim content instead. |

## 11. Word (.docx) mapping
If the user needs Word: use IEEE's official Word template if available, or recreate it: Letter, margins top 0.75 in, bottom 1 in, left/right 0.625 in, two columns of 3.5 in with 0.25 in gutter (title and authors in a one-column section above), Times New Roman 10 pt body justified, same sizes as section 3, captions and references 8 pt, no headers or footers. Export to PDF with fonts embedded, then run the validator on the PDF (it accepts both gutter widths).
