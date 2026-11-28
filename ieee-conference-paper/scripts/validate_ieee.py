#!/usr/bin/env python3
"""Validate a compiled IEEE conference-paper PDF against the IEEEtran conference format.

Usage:
  python validate_ieee.py main.pdf [--tex main.tex] [--bib references.bib]
         [--paper-size letter|a4] [--max-pages 6] [--min-refs 15] [--min-dpi 300]
         [--json out.json] [--report report.md]

Exit code 0 = no FAIL, 1 = at least one FAIL. WARN means "look at it".
Requires: pdfplumber, pypdf. Heuristic checks are marked (heuristic).
"""
import argparse, collections, json, os, re, statistics, sys

try:
    import pdfplumber
    from pypdf import PdfReader
except ImportError:
    sys.exit("Install dependencies first: pip install pdfplumber pypdf")

PT = 72.0
SIZES = {"letter": (612.0, 792.0), "a4": (595.3, 841.9)}
# Allowed text window (points) for each paper size: (left, right_inset, top, bottom_inset)
WINDOW = {"letter": (43.0, 43.0, 46.0, 65.0), "a4": (38.0, 38.0, 50.0, 65.0)}
COL_W_BY_SIZE = {"letter": 252.0, "a4": 248.0}  # 3.50 in (Letter), ~3.45 in (A4)
COL_W = 252.0            # 3.5 in default for heuristic checks
TIMES_RE = re.compile(r"times|nimbusrom|termes|liberationserif|txfonts|stix|ptserif", re.I)
MATH_RE = re.compile(r"^(cm|msam|msbm|lm|mathematicalpi|symbol|stix|txmi|txsy|rsfs|euex|eufm|eusm|wasy)", re.I)
ROMAN = ["I","II","III","IV","V","VI","VII","VIII","IX","X","XI","XII"]


class Report:
    def __init__(self):
        self.items = []
    def add(self, status, check, msg, page=None):
        self.items.append({"status": status, "check": check, "page": page, "message": msg})
    def ok(self, check, msg, page=None): self.add("PASS", check, msg, page)
    def warn(self, check, msg, page=None): self.add("WARN", check, msg, page)
    def fail(self, check, msg, page=None): self.add("FAIL", check, msg, page)
    def counts(self):
        c = collections.Counter(i["status"] for i in self.items)
        return c["PASS"], c["WARN"], c["FAIL"]


def fix_sc(t):
    """Undo small-caps spacing: 'I NTRODUCTION' -> 'INTRODUCTION', 'T ABLE I' -> 'TABLE I'."""
    t = t.strip()
    shaped = re.fullmatch(r"((I|II|III|IV|V|VI|VII|VIII|IX|X|XI|XII)\.\s*)?[A-Z][A-Z0-9 ,\-/&:()]+", t) or re.match(r"^T ?ABLE\s", t)
    if shaped:
        t = re.sub(r"\b([A-Z]) (?=[A-Z]{2,})", r"\1", t)
    return t


def group_lines(words, tol=2.5):
    """Group pdfplumber words into lines; returns list of dicts sorted top->bottom."""
    lines = []
    for w in sorted(words, key=lambda w: (round(w["top"]), w["x0"])):
        for ln in lines:
            if abs(ln["top"] - w["top"]) <= tol:
                ln["words"].append(w)
                break
        else:
            lines.append({"top": w["top"], "words": [w]})
    out = []
    for ln in lines:
        ws = sorted(ln["words"], key=lambda w: w["x0"])
        out.append({
            "top": min(w["top"] for w in ws), "bottom": max(w["bottom"] for w in ws),
            "x0": ws[0]["x0"], "x1": max(w["x1"] for w in ws),
            "text": " ".join(w["text"] for w in ws), "words": ws,
        })
    return sorted(out, key=lambda l: l["top"])


def page_columns(page, first_page):
    """Split a page into title block lines (page 1), left column lines, right column lines."""
    mid = page.width / 2
    words = page.extract_words(keep_blank_chars=False, use_text_flow=False, extra_attrs=["size"])
    head_cut = None
    if first_page:
        for w in words:
            if w["text"].lower().startswith("abstract"):
                head_cut = w["top"] - 4
                break
    head, left, right, span = [], [], [], []
    for w in words:
        if head_cut is not None and w["top"] < head_cut:
            head.append(w)
        elif w["x0"] < mid - 3 and w["x1"] > mid + 3:
            span.append(w)
        elif w["x0"] < mid - 3:
            left.append(w)
        else:
            right.append(w)
    return group_lines(head), group_lines(left), group_lines(right), group_lines(span)


def walk_fonts(res, seen, out):
    if res is None:
        return
    try:
        res = res.get_object()
    except Exception:
        return
    fonts = res.get("/Font")
    if fonts:
        for _, f in fonts.get_object().items():
            f = f.get_object()
            if id(f) in seen: continue
            seen.add(id(f))
            sub = str(f.get("/Subtype", ""))
            base = str(f.get("/BaseFont", "?")).lstrip("/")
            embedded = sub == "/Type3"
            desc = f.get("/FontDescriptor")
            if desc is None and "/DescendantFonts" in f:
                d = f["/DescendantFonts"].get_object()[0].get_object()
                desc = d.get("/FontDescriptor")
            if desc is not None:
                desc = desc.get_object()
                embedded = embedded or any(k in desc for k in ("/FontFile", "/FontFile2", "/FontFile3"))
            out[base] = {"type": sub, "embedded": embedded}
    xo = res.get("/XObject")
    if xo:
        for _, x in xo.get_object().items():
            x = x.get_object()
            if x.get("/Subtype") == "/Form":
                walk_fonts(x.get("/Resources"), seen, out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--tex"); ap.add_argument("--bib")
    ap.add_argument("--paper-size", default="letter", choices=["letter", "a4"])
    ap.add_argument("--max-pages", type=int, default=6)
    ap.add_argument("--min-refs", type=int, default=15)
    ap.add_argument("--min-dpi", type=int, default=300)
    ap.add_argument("--json"); ap.add_argument("--report")
    a = ap.parse_args()
    R = Report()
    pw, ph = SIZES[a.paper_size]
    wl, wr, wt, wb = WINDOW[a.paper_size]
    col_target = COL_W_BY_SIZE[a.paper_size]
    col_tol = 5 if a.paper_size == "letter" else 7

    pdf = pdfplumber.open(a.pdf)
    n = len(pdf.pages)

    # ---- page count and size
    (R.ok if n <= a.max_pages else R.fail)("pages", f"{n} page(s), limit {a.max_pages}")
    for i, p in enumerate(pdf.pages, 1):
        if abs(p.width - pw) > 2 or abs(p.height - ph) > 2:
            R.fail("page-size", f"{p.width:.0f}x{p.height:.0f} pt, expected {a.paper_size} {pw:.0f}x{ph:.0f}", i)
    if not any(x["check"] == "page-size" for x in R.items):
        R.ok("page-size", f"all pages {a.paper_size}")

    # ---- fonts (embedding, Type 3)
    fonts = {}
    reader = PdfReader(a.pdf)
    seen = set()
    for pg in reader.pages:
        walk_fonts(pg.get("/Resources"), seen, fonts)
    bad = [f for f, v in fonts.items() if not v["embedded"]]
    t3 = [f for f, v in fonts.items() if v["type"] == "/Type3"]
    (R.fail if bad else R.ok)("fonts-embedded", f"not embedded: {', '.join(bad)}" if bad else f"all {len(fonts)} fonts embedded")
    (R.fail if t3 else R.ok)("fonts-type3", f"Type 3 fonts: {', '.join(t3)} (IEEE PDF eXpress rejects them; use vector PDF figures with embedded outline fonts)" if t3 else "no Type 3 fonts")

    # ---- per-page geometry, columns, header/footer, stranded headings
    all_chars = []
    page_data = []
    for i, p in enumerate(pdf.pages, 1):
        chars = p.chars
        all_chars += [(c["fontname"].split("+")[-1], round(c["size"], 1), i, c["text"]) for c in chars]
        if not chars:
            R.warn("blank-page", "page has no text", i); page_data.append(None); continue
        x0 = min(c["x0"] for c in chars); x1 = max(c["x1"] for c in chars)
        top = min(c["top"] for c in chars); bot = max(c["bottom"] for c in chars)
        problems = []
        if x0 < wl - 1: problems.append(f"text starts {x0:.1f} pt from left (min {wl:.0f})")
        if x1 > p.width - wr + 1: problems.append(f"text ends {p.width - x1:.1f} pt from right edge (min {wr:.0f})")
        if top < wt: problems.append(f"text begins {top:.1f} pt from top (min {wt:.0f})")
        if bot > p.height - wb + 4: problems.append(f"text ends {p.height - bot:.1f} pt from bottom (min {wb:.0f})")
        (R.fail if problems else R.ok)("margins", "; ".join(problems) if problems else f"text box {x0:.0f}-{x1:.0f} x {top:.0f}-{bot:.0f} pt within margins", i)

        head, left, right, span = page_columns(p, i == 1)
        # header / footer / page number
        hf = [l for l in head + left + right if l["bottom"] < 40 or l["top"] > p.height - 52]
        pn = [l for l in hf if re.fullmatch(r"\d{1,3}", l["text"].strip())]
        if pn or hf:
            R.fail("header-footer", "text in header/footer zone (page numbers or running heads are not allowed): " + "; ".join(l["text"][:40] for l in hf[:3]), i)
        # columns
        if i >= 1 and left and right:
            L0 = statistics.quantiles([w["x0"] for l in left for w in l["words"]], n=20)[0] if len(left) > 3 else left[0]["x0"]
            R0 = statistics.quantiles([w["x0"] for l in right for w in l["words"]], n=20)[0] if len(right) > 3 else right[0]["x0"]
            L1 = max(l["x1"] for l in left); R1 = max(l["x1"] for l in right)
            wl_, wr_ = L1 - L0, R1 - R0
            gutter = R0 - L1
            msgs = []
            if abs(wl_ - col_target) > col_tol: msgs.append(f"left column width {wl_/PT:.2f} in (want {col_target/PT:.2f})")
            if abs(wr_ - col_target) > col_tol: msgs.append(f"right column width {wr_/PT:.2f} in (want {col_target/PT:.2f})")
            if not (6 <= gutter <= 21): msgs.append(f"gutter {gutter/PT:.2f} in (want 0.17-0.25)")
            (R.fail if msgs else R.ok)("columns", "; ".join(msgs) if msgs else f"2 columns, {wl_/PT:.2f} in and {wr_/PT:.2f} in, gutter {gutter/PT:.2f} in", i)
        elif i > 1 and left and not right and i < n:
            R.fail("columns", "single column detected on a middle page", i)
        # justification (heuristic)
        if len(left) > 8:
            L1 = max(l["x1"] for l in left)
            full = [l for l in left if len(l["words"]) >= 7 and not re.match(r"^\[\d+\]", l["text"])]
            if full:
                share = sum(1 for l in full if abs(l["x1"] - L1) <= 3) / len(full)
                if share < 0.55:
                    R.warn("justified", f"only {share:.0%} of long lines reach the column edge; is the text fully justified? (heuristic)", i)
        page_data.append({"head": head, "left": left, "right": right, "span": span, "page": p})

    # ---- stranded headings and widows (heuristic) using column order
    heading_re = re.compile(r"^(I|II|III|IV|V|VI|VII|VIII|IX|X)\.\s*[A-Z]")
    for i, d in enumerate(page_data, 1):
        if not d: continue
        for colname in ("left", "right"):
            col = d[colname]
            if not col: continue
            for k, l in enumerate(col):
                is_head = bool(heading_re.match(fix_sc(l["text"]))) or fix_sc(l["text"]) == "REFERENCES"
                if is_head and k == len(col) - 1 and not (i == n and colname == "right"):
                    R.fail("stranded-heading", f"heading '{l['text'][:40]}' is the last line of the {colname} column", i)
        # widow: first line of the right column (or left col on later pages) is a very short line
        for colname, prev in (("right", "left"), ("left", None)):
            col = d[colname]
            if col and (colname == "right" or i > 1):
                l = col[0]
                if (l["x1"] - l["x0"]) < 0.3 * COL_W and 2 <= len(l["words"]) <= 4 and len(re.findall(r"[A-Za-z]", l["text"])) >= 3 and not heading_re.match(fix_sc(l["text"])) and not re.match(r"^(Fig|T ?ABLE|\[)", l["text"]):
                    R.warn("widow", f"column starts with a short line '{l['text'][:40]}' (possible widow) (heuristic)", i)
    if not any(x["check"] in ("stranded-heading",) for x in R.items):
        R.ok("stranded-heading", "no headings stranded at the bottom of a column")

    # ---- last page balance (heuristic)
    ld = page_data[-1] if page_data else None
    if ld and ld["left"] and ld["right"]:
        bl = max(l["bottom"] for l in ld["left"]); br = max(l["bottom"] for l in ld["right"])
        diff = abs(bl - br)
        (R.warn if diff > 40 else R.ok)("last-page-balance", f"column bottoms differ by {diff:.0f} pt on the last page" + (" (consider balancing with \\IEEEtriggeratref or trimming)" if diff > 40 else ""), n)
    elif ld and ld["left"] and not ld["right"]:
        R.warn("last-page-balance", "last page uses only the left column (acceptable, but check it is not nearly empty)", n)

    # ---- font family and sizes
    fam = collections.Counter()
    sizes_body = collections.Counter()
    for name, size, pg, t in all_chars:
        if MATH_RE.match(name): continue
        fam["times" if TIMES_RE.search(name) else "other"] += 1
        sizes_body[size] += 1
    tot = sum(fam.values()) or 1
    share = fam["times"] / tot
    (R.ok if share >= 0.9 else R.warn)("font-family", f"{share:.0%} of text is Times-family" + ("" if share >= 0.9 else "; IEEE requires Times New Roman/Times for text (fonts inside figures are allowed)"))
    mode_size = sizes_body.most_common(1)[0][0] if sizes_body else 0
    (R.ok if abs(mode_size - 10) <= 0.3 else R.fail)("body-size", f"body text is {mode_size} pt (want 10 pt)")
    first_sizes = [c["size"] for c in pdf.pages[0].chars]
    title_size = max(first_sizes) if first_sizes else 0
    (R.ok if 22.5 <= title_size <= 25.5 else R.warn)("title-size", f"title is {title_size:.1f} pt (want 24 pt)", 1)

    # ---- text assembly in reading order
    def page_text(d, first):
        lines = []
        if first: lines += d["head"]
        lines += d["left"] + d["right"]
        return [l["text"] for l in lines]
    all_lines = []
    for i, d in enumerate(page_data, 1):
        if d:
            for t in page_text(d, i == 1): all_lines.append((i, fix_sc(t)))
    full = "\n".join(t for _, t in all_lines)

    # ---- abstract and index terms
    m = re.search(r"Abstract\W{0,3}(.*?)(Index\s*Terms|Keywords)\W{0,3}(.*?)\n\s*(?:I\.\s|1\.\s)", full, re.S | re.I)
    if m:
        abs_text = re.sub(r"\s+", " ", m.group(1)).strip()
        nw = len(abs_text.split())
        (R.ok if 150 <= nw <= 250 else R.fail)("abstract-length", f"abstract is {nw} words (want 150-250)", 1)
        if re.search(r"\[\d+\]|\bFig\.|\\cite|\bet al\b", abs_text):
            R.fail("abstract-content", "abstract contains citations or figure references", 1)
        kw = re.sub(r"\s+", " ", m.group(3)).strip()
        terms = [t.strip().rstrip(".") for t in kw.split(",") if t.strip()]
        (R.ok if 4 <= len(terms) <= 8 else R.fail)("index-terms", f"{len(terms)} index terms (want 4-8)", 1)
        low = [t.lower() for t in terms]
        (R.ok if low == sorted(low) else R.warn)("index-terms-order", "index terms alphabetical" if low == sorted(low) else "index terms not alphabetical", 1)
        (R.ok if kw.endswith(".") else R.warn)("index-terms-period", "index terms end with a period" if kw.endswith(".") else "index terms should end with a period", 1)
    else:
        R.fail("abstract", "could not find Abstract and Index Terms on page 1 in the expected order", 1)

    # ---- headings
    heads = []
    for pg, t in all_lines:
        mm = re.match(r"^(I|II|III|IV|V|VI|VII|VIII|IX|X|XI|XII)\.\s*([A-Z][A-Z0-9 ,\-/&:()]{3,})$", t.strip())
        if mm: heads.append((mm.group(1), re.sub(r"\s+", " ", mm.group(2)), pg))
    nums = [h[0] for h in heads]
    exp = ROMAN[:len(nums)]
    (R.ok if nums == exp and nums else R.fail)("section-numbering", "Roman numerals sequential: " + ", ".join(f"{h[0]}. {h[1]}" for h in heads) if nums == exp and nums else f"section numbering not sequential from I: found {nums}")
    names = " ".join(h[1] for h in heads)
    if heads:
        (R.ok if heads[0][1].startswith("INTRODUCTION") else R.fail)("first-section", "first section is Introduction" if heads[0][1].startswith("INTRODUCTION") else f"first section is {heads[0][1]}")
        (R.ok if "CONCLUSION" in names else R.fail)("conclusion-present", "Conclusion section present" if "CONCLUSION" in names else "no Conclusion section found")
    has_refs = re.search(r"^\s*REFERENCES\s*$", full, re.M) is not None
    (R.ok if has_refs else R.fail)("references-heading", "REFERENCES heading present" if has_refs else "no REFERENCES heading found")

    # ---- citations
    if has_refs:
        body, refs = re.split(r"^\s*REFERENCES\s*$", full, maxsplit=1, flags=re.M)
        cited_order = []
        def add_cites(num):
            if num not in cited_order: cited_order.append(num)
        for mm in re.finditer(r"\[(\d+)\]\s*[\u2013\u2014\-]\s*\[(\d+)\]", body):
            for k in range(int(mm.group(1)), int(mm.group(2)) + 1): add_cites(k)
        for mm in re.finditer(r"\[([\d,\s\u2013\-]+)\]", body):
            for part in re.split(r",", mm.group(1)):
                part = part.strip()
                rg = re.match(r"(\d+)\s*[\u2013\-]\s*(\d+)$", part)
                if rg:
                    for k in range(int(rg.group(1)), int(rg.group(2)) + 1): add_cites(k)
                elif part.isdigit(): add_cites(int(part))
        entries = re.findall(r"^\s*\[(\d+)\]\s", refs, re.M)
        ent = [int(e) for e in entries]
        (R.ok if len(ent) >= a.min_refs else R.fail)("reference-count", f"{len(ent)} references (want at least {a.min_refs})")
        (R.ok if ent == list(range(1, len(ent) + 1)) else R.fail)("reference-numbering", "reference list numbered 1..N" if ent == list(range(1, len(ent) + 1)) else f"reference numbers not sequential: {ent[:12]}...")
        uncited = sorted(set(ent) - set(cited_order))
        missing = sorted(set(cited_order) - set(ent))
        (R.ok if not uncited else R.fail)("all-references-cited", "every reference is cited in the text" if not uncited else f"never cited in the text: {uncited}")
        (R.ok if not missing else R.fail)("no-dangling-citations", "no citation points to a missing entry" if not missing else f"cited but not listed: {missing}")
        first_seen = [c for c in cited_order if c in ent]
        (R.ok if first_seen == sorted(first_seen) else R.fail)("citation-order", "citations numbered by first appearance" if first_seen == sorted(first_seen) else f"citations are not in first-appearance order: {first_seen[:12]}...")
        titles = re.findall(r"[\u201c\"]([^\u201d\"]{12,})[\u201d\"]", refs)
        dup = [t for t, c in collections.Counter(re.sub(r"\W+", "", t.lower()) for t in titles).items() if c > 1]
        (R.ok if not dup else R.fail)("duplicate-references", "no duplicate references" if not dup else f"{len(dup)} duplicated reference title(s)")
        # reference font size
        ref_sizes = collections.Counter()
        for pg, d in enumerate(page_data, 1):
            if not d: continue
            for col in (d["left"], d["right"]):
                inref = False
                for l in col:
                    if fix_sc(l["text"]) == "REFERENCES": inref = True; continue
                    if inref:
                        for w in l["words"]: ref_sizes[round(w["size"], 1)] += 1
        if ref_sizes:
            rs = ref_sizes.most_common(1)[0][0]
            (R.ok if abs(rs - 8) <= 0.3 else R.fail)("reference-size", f"reference text is {rs} pt (want 8 pt)")
    else:
        body = full

    # ---- figures and tables
    figs = [int(x) for x in re.findall(r"^Fig\.\s*(\d+)\.", full, re.M)]
    tabs = re.findall(r"^T ?ABLE\s*([IVXL]+)\s*$", full, re.M)
    (R.ok if figs == list(range(1, len(figs) + 1)) else R.fail)("figure-numbering", f"{len(figs)} figure caption(s), numbered 1..N" if figs == list(range(1, len(figs) + 1)) else f"figure captions {figs} not continuous (captions must read 'Fig. N.')")
    rom_ok = tabs == ROMAN[:len(tabs)]
    (R.ok if rom_ok else R.fail)("table-numbering", f"{len(tabs)} table caption(s), numbered with Roman numerals" if rom_ok else f"table captions {tabs} not continuous Roman numerals")
    for k in figs:
        refs_n = len(re.findall(rf"\b(Fig\.|Figs\.|Figure)\s*{k}\b", full)) - 1  # minus the caption itself
        if refs_n < 1: R.fail("figure-referenced", f"Fig. {k} is never referenced in the text")
    for idx, k in enumerate(tabs):
        if not re.search(rf"\bTables?\s+{k}\b", full): R.fail("table-referenced", f"TABLE {k} is never referenced in the text (write 'Table {k}')")

    # ---- images: dpi and size
    for i, p in enumerate(pdf.pages, 1):
        for im in p.images:
            sw, sh = im.get("srcsize", (0, 0)) or (0, 0)
            wpt = im["x1"] - im["x0"]
            if not sw or wpt <= 0: continue
            dpi = sw / (wpt / PT)
            if dpi < a.min_dpi - 15:  # 5% tolerance: a 300 dpi export scaled to column width lands near 290
                R.fail("image-dpi", f"raster image is {dpi:.0f} dpi at its printed size (min {a.min_dpi}); use a vector PDF or export at 300+ dpi at the printed size", i)
            if im["x0"] < wl - 3 or im["x1"] > p.width - wr + 3:
                R.fail("image-overflow", f"image extends into the margin ({im['x0']:.0f}-{im['x1']:.0f} pt)", i)
            elif 262 < wpt < 500:
                R.warn("image-width", f"image is {wpt/PT:.2f} in wide: use one column (3.5 in) or the full page width (7.16 in)", i)
    if not any(x["check"] in ("image-dpi", "image-overflow") for x in R.items):
        R.ok("images", "raster images meet the dpi and margin rules (or none present)")

    # ---- text hygiene (runs on the flattened text so line wraps do not hide problems)
    flat, marks = "", []
    for pg, t in all_lines:
        marks.append((len(flat), pg))
        flat += t + " "
    def page_of(pos):
        pg = 1
        for off, p_ in marks:
            if off <= pos: pg = p_
        return pg
    rules = [
        (r"\"", "straight double quote"),
        (r"(?<![\w.\-])\d+(?:ms|s|kb|KB|MB|GB|Hz|kHz|MHz|GHz|W|kW|V|A|dB|mm|cm|km|kg|ns|us)\b", "number glued to unit (write '5 ms')"),
        (r"[a-z,;]\s+Figure\s+\d", "'Figure' mid-sentence (IEEE uses 'Fig.')"),
        (r"\bEq\.\s*\(|\bEquation\s*\(\d", "use '(1)' not 'Eq. (1)' or 'Equation (1)'"),
        (r"\bet al(?!\.)", "'et al' needs a period"),
        (r"<<|\[RESULT|TODO|lorem ipsum|\bXXX\b", "placeholder text left in the paper"),
        (r"[A-Za-z]{3,}-\s{2,}[a-z]", "possible broken hyphenation"),
    ]
    kinds = collections.defaultdict(set)
    for pat, label in rules:
        for mm in re.finditer(pat, flat, re.I if "placeholder" in label else 0):
            kinds[label].add(page_of(mm.start()))
    for label, pgs in kinds.items():
        (R.fail if "placeholder" in label else R.warn)("text-hygiene", f"{label} on page(s) {sorted(pgs)}")
    if not kinds:
        R.ok("text-hygiene", "no straight quotes, glued units, 'Figure' misuse, 'Eq.' or placeholders found")

    # ---- LaTeX log and sources
    log = os.path.splitext(a.pdf)[0] + ".log"
    if os.path.exists(log):
        txt = open(log, errors="ignore").read()
        ov = [float(x) for x in re.findall(r"Overfull \\hbox \(([\d.]+)pt too wide", txt)]
        big = [x for x in ov if x > 5]
        (R.warn if big else R.ok)("overfull-boxes", f"{len(big)} overfull box(es) wider than 5 pt (max {max(big):.0f} pt); rewrite or add hyphenation" if big else "no significant overfull boxes")
        und = re.findall(r"Citation `([^']+)' .*undefined", txt)
        (R.fail if und else R.ok)("undefined-citations", f"undefined citation keys: {sorted(set(und))}" if und else "no undefined citations in the LaTeX log")
    if a.tex and os.path.exists(a.tex):
        tex = open(a.tex, errors="ignore").read()
        keys = set()
        for mm in re.finditer(r"\\cite[a-z]*\{([^}]+)\}", tex):
            keys.update(k.strip() for k in mm.group(1).split(","))
        if a.bib and os.path.exists(a.bib):
            bib = open(a.bib, errors="ignore").read()
            bkeys = set(re.findall(r"@\w+\s*\{\s*([^,\s]+)\s*,", bib))
            unc = sorted(bkeys - keys); mis = sorted(keys - bkeys)
            (R.ok if not unc else R.fail)("bib-uncited", "every .bib entry is cited" if not unc else f".bib entries never cited in the .tex: {unc}")
            (R.ok if not mis else R.fail)("bib-missing", "every \\cite key exists in the .bib" if not mis else f"\\cite keys missing from the .bib: {mis}")
            nodoi = []
            for blk in re.split(r"\n@", "\n" + bib)[1:]:
                key = re.match(r"\w+\s*\{\s*([^,\s]+)", blk)
                if key and not re.search(r"\bdoi\s*=", blk, re.I) and not re.search(r"arxiv", blk, re.I) and not re.match(r"misc|book", blk, re.I):
                    nodoi.append(key.group(1))
            if nodoi: R.warn("bib-doi", f"{len(nodoi)} article/conference entries have no DOI: {nodoi[:6]}")
        if re.search(r"<<|\[RESULT", tex):
            R.fail("tex-placeholders", "placeholder markers (<<...>> or [RESULT...]) remain in the .tex")
        if re.search(r"\\(vspace|vskip)\s*\{?\s*-", tex) or re.search(r"\\(setlength\s*\{\\(textwidth|columnsep|textheight|topmargin)|geometry|usepackage\{fullpage\}|usepackage\{(times|titlesec)\}|usepackage(\[[^\]]*\])?\{geometry\})", tex):
            R.fail("tex-layout-hacks", "layout overrides found (negative \\vspace, \\geometry, \\setlength of text dimensions, titlesec...). IEEE rejects papers that bend the template.")
        body_tex = re.sub(r"(?m)%.*$", "", tex)
        if re.search(r"(?<![\\`])\"[A-Za-z][^\"\n]*\"", body_tex):
            R.warn("tex-quotes", "straight double quotes in the .tex render as closing quotes; use ``text'' for opening and closing quotes")
        if not re.search(r"\\documentclass\[[^\]]*conference[^\]]*\]\{IEEEtran\}", tex):
            R.fail("documentclass", "expected \\documentclass[conference,letterpaper]{IEEEtran} (or [conference,a4paper] for A4 conferences)")

    # ---- output
    p_, w_, f_ = R.counts()
    out_lines = [f"IEEE conference format validation: {os.path.basename(a.pdf)}", f"PASS {p_}   WARN {w_}   FAIL {f_}", ""]
    order = {"FAIL": 0, "WARN": 1, "PASS": 2}
    for it in sorted(R.items, key=lambda x: (order[x["status"]], x["page"] or 0)):
        pg = f"p.{it['page']}" if it["page"] else "doc"
        out_lines.append(f"[{it['status']}] {pg:>5}  {it['check']}: {it['message']}")
    text = "\n".join(out_lines)
    print(text)
    if a.json:
        json.dump({"summary": {"pass": p_, "warn": w_, "fail": f_}, "items": R.items}, open(a.json, "w"), indent=2)
    if a.report:
        md = [f"# Validation report: {os.path.basename(a.pdf)}", "", f"**PASS {p_} | WARN {w_} | FAIL {f_}**  (limit {a.max_pages} pages, {a.paper_size})", "",
              "| Status | Page | Check | Detail |", "|---|---|---|---|"]
        for it in sorted(R.items, key=lambda x: (order[x["status"]], x["page"] or 0)):
            md.append(f"| {it['status']} | {it['page'] or 'doc'} | {it['check']} | {it['message'].replace('|', '/')} |")
        open(a.report, "w").write("\n".join(md) + "\n")
    sys.exit(1 if f_ else 0)


if __name__ == "__main__":
    main()
