# Section guides

Word budgets below are defaults for a six-page, two-column IEEEtran paper with 20-25 references (about 1,000-1,100 words per page of pure text). Replace them with the Stage 1 benchmark averages when you have them.

## Contents
1. Humanizing rules (apply to every section)
2. Abstract
3. Index Terms
4. Introduction
5. Literature survey
6. Method and diagrams
7. Experiments and results
8. Conclusion
9. Suggestion bank
10. Final read-through

## 1. Humanizing rules

Goal: prose that reads like a domain researcher wrote it. Clearer, more specific, more natural. Not an attempt to disguise AI assistance.

Do:
- Vary sentence length. Mix a short claim with a longer sentence that carries the detail.
- Replace generic claims with concrete nouns and numbers ("reduced peak load by 14.2% on the 96-home testbed" instead of "significantly improved performance").
- Use active voice and "we" where IEEE style allows ("We propose...", "We evaluate...").
- Hedge in proportion to evidence: "suggests", "is consistent with", "in our setting", and state limits plainly.
- Keep one term per concept throughout (do not alternate "agent", "node" and "actor" for the same thing).
- Define every abbreviation at first use, in the abstract and again in the body.
- Start paragraphs with the point, not with a throat-clearing opener.
- If the user gives a writing sample, match its rhythm and vocabulary.

Cut or rewrite:
- Stock openers: "In today's rapidly evolving...", "In recent years, ... has gained significant attention", "plays a crucial/pivotal role", "it is worth noting that".
- Overused words: delve, leverage, harness, robust (unless it is a technical term), seamless, holistic, novel (unless truly novel and shown), comprehensive, cutting-edge, game-changing, paradigm shift.
- Chains of "Furthermore", "Moreover", "Additionally" at the start of consecutive sentences.
- A triplet in every list ("fast, scalable, and efficient") and a triplet of contributions when there are really two.
- Em dashes used as decoration; use commas, parentheses or a new sentence.
- Paragraphs that all have the same length and shape (claim, three supporting sentences, tidy wrap-up sentence).
- Summary sentences that repeat the paragraph ("In summary, ...") inside short sections.
- Claims with no evidence: "outperforms state-of-the-art" without the number, baseline and metric.

Before/after examples:
- Before: "In today's rapidly evolving computing landscape, edge processing plays a crucial role."
  After: "Roadside cameras at busy intersections generate gigabytes of video per hour, yet most deployments still upload raw frames to a central server over constrained links."
- Before: "Our novel framework significantly outperforms existing approaches."
  After: "Our framework lowers median inference latency from 42 to 29 ms against the best of the four baselines."

Humanizing never changes facts, numbers, citations or meaning. Never paraphrase a source heavily to evade plagiarism detection; cite it and write about it in your own words.

## 2. Abstract (150-250 words, default 180-230)

Four moves, in order, one or two sentences each:
1. Problem: who has what difficulty, in concrete terms.
2. Existing work and its gap: what current approaches do and what they cannot.
3. Approach: what we built or did, in one sentence of specifics (method name, key idea).
4. Results: the headline numbers on the real experiment, and what they mean.

Rules: single paragraph; no citations, equations, figures or undefined abbreviations; no "this paper" more than once; begin directly. IEEEtran renders the label "Abstract---" itself.

Variants to offer: (a) compact, results-forward; (b) narrative, problem-forward. Same facts, different rhythm.

Template (fill from real material):
"[Problem in concrete terms]. [What existing approaches do] but [specific gap]. We [approach: method, key idea, setting]. On [dataset/testbed], [headline result with numbers and baseline]. [One sentence on what this enables or its limit]."

## 3. Index Terms (4-8)
Alphabetical, comma-separated, ends with a period. Use IEEE taxonomy terms where they exist plus 2-3 specific terms from pool papers. Singular or plural consistently. No abbreviations that are not standard.

## 4. Introduction (3-4 paragraphs, 450-600 words)
1. Context and importance. A concrete fact or scenario, then the field's current direction, with 1-3 citations.
2. The problem and the gap. What exactly fails or is missing, supported by 2-4 citations showing existing approaches and where they stop.
3. The proposed solution and contributions. One paragraph, ending with 2-3 contributions as a numbered inline list: "(i) ..., (ii) ..., (iii) ...".
4. Organization. One to three sentences naming sections by Roman numeral: "Section II reviews related work. Section III describes..."

Cite at the end of the clause, before the period. Do not copy the abstract; the introduction adds the why.

## 5. Literature survey (500-700 words)
Order the paragraphs by cluster and cite in first-appearance order. For each work or small group:
- start with the author: "Kumar et al. [4] proposed...", "In [5], Zhang et al. ...", "Lee and Park [6] studied...";
- one sentence on the method, one on the headline result (exact numbers from the pool notes), one on the limitation;
- connect papers with a short logical link ("Building on this, ..."), not a list.

End the section with 2-3 sentences stating the gap that this paper addresses. A compact comparison table (Work, Method, Dataset, Metric, Limitation) can replace a long paragraph. Do not use bullets in the body. Spacing: normal paragraph spacing, no blank lines added by hand.

## 6. Method and diagrams (900-1,200 words plus figures)
- Open with a one-paragraph overview that cites the architecture figure.
- Describe each component in the order data flows through it.
- Every figure: vector if possible, labelled blocks, directional arrows, one font family, text at least 6-7 pt at final size, grayscale-safe, width of one column (3.5 in) or the page (7.16 in).
- Caption below: "Fig. 1. Overview of the proposed system." One sentence, no more than two lines.
- Explanation in the running text: 2-4 lines that cite "Fig. 1" (write "Figure 1" only at the start of a sentence).
- Equations: numbered at the right margin (1), introduced by a sentence, with every symbol defined directly after.
- Pseudocode only when the procedure is not obvious from text; keep it under 12 lines.

## 7. Experiments and results (800-1,100 words plus figures and tables)
Subsections: A. Setup (dataset or testbed, hardware, hyperparameters, metrics, baselines, number of runs and seeds); B. Results (tables and plots, one claim per figure); C. Discussion and limitations.
- Use only the user's real data, or output of code the user runs here. If there is none, say so and leave `[RESULT: ...]` placeholders. Do not fabricate numbers, confidence intervals or ablations.
- Report variance or confidence where the user has multiple runs.
- Graphs: labelled axes with units, legend, line styles that differ in grayscale, 300 dpi minimum or vector. Tables: caption above, "TABLE I", horizontal rules only, units in headers, best result in bold.
- Every figure and table must be cited in the text before it appears.
- Discuss why the result happened, and one honest limitation.

## 8. Conclusion (2 paragraphs, 150-220 words)
1. What was done and what was found, with the specific numbers.
2. Limitations and concrete future work.
No new claims, no new citations, no restating the whole abstract.

## 9. Suggestion bank (pick 2-3 that apply when presenting a section)
- Replace the vague claim in sentence N with the measured number.
- Cut the opener in paragraph 1; start with the concrete scenario.
- Merge paragraphs 2 and 3 to save about N lines.
- This paragraph cites only older work; add a post-2022 reference from the pool.
- Define the abbreviation at first use.
- The contribution list has overlapping items; merge items (ii) and (iii).
- Figure N is too small to read at column width; enlarge labels or switch to page width.
- Add the baseline name and the metric next to the improvement figure.
- Move the comparison to a table to save about N lines.

## 10. Final read-through
Read the full paper once for: consistent terminology, abbreviations defined once, units spaced ("5 ms"), "Fig." and "TABLE" numbering, equation references, every claim backed by a citation or a result, no placeholder text left, no orphaned headings. Then hand over to the validator.
