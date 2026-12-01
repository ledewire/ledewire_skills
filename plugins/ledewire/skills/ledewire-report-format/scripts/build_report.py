#!/usr/bin/env python3
"""Build a LedeWire research brief (PDF and/or Word) from one JSON file.

Usage:
  python3 build_report.py report.json --out OUTDIR [--pdf] [--docx] [--html]

With no format flag, builds PDF and Word. See ../reference/report-schema.md.
PDF: HTML rendered by headless Chromium (Playwright), falling back to
LibreOffice (docx -> pdf) if Chromium is missing. Word: python-docx.
"""
import argparse, base64, html, json, os, re, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FONTS = HERE.parent / "assets" / "fonts"

INK, BODY, MUTED = "464646", "555550", "6B6B6B"
LINE, PANEL, YELLOW = "E8E4DF", "F5F3F0", "FFF38D"
DISCLAIMER_DEFAULT = "Research support, not investment advice."


# ---------- validation ----------
def validate(r):
    errs, warns = [], []
    m = r.get("meta", {})
    for k in ("title", "date", "type"):
        if not m.get(k):
            errs.append(f"meta.{k} is required")
    if not r.get("bottom_line"):
        errs.append("bottom_line is required")
    if not r.get("sections"):
        errs.append("at least one section is required")
    if not r.get("sources"):
        errs.append("sources is required: every report lists what it rests on")
    if not r.get("verification"):
        warns.append("verification table is empty: licence and check status are expected")
    figs = r.get("figures", [])
    if figs and not r.get("figures_source"):
        errs.append("figures_source is required when figures are shown")
    if len(figs) > 4:
        errs.append("at most 4 figures")
    for g in r.get("sources", []):
        for it in g.get("items", []):
            if not it.get("title") or not it.get("outlet"):
                errs.append("every source needs title and outlet")
            if g.get("paid") and not it.get("license"):
                warns.append(f"paid source without licence: {it.get('title','?')[:50]}")
    return errs, warns


# ---------- text helpers ----------
def esc(s):
    return html.escape(str(s), quote=True)


def fmt(s):
    """Escape, then **bold** and *italic*."""
    t = esc(s)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", t)
    return t


def runs(s):
    """Split text into (text, bold, italic) runs for docx."""
    out = []
    for part in re.split(r"(\*\*.+?\*\*)", str(s)):
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            out.append((part[2:-2], True, False))
        elif part:
            for sub in re.split(r"((?<!\*)\*(?!\*).+?(?<!\*)\*(?!\*))", part):
                if len(sub) > 2 and sub.startswith("*") and sub.endswith("*"):
                    out.append((sub[1:-1], False, True))
                elif sub:
                    out.append((sub, False, False))
    return out


LICENSE_LABEL = {"full": "Full use", "partial": "Partial use only", "free": "Free", "public-domain": "Public domain"}


# ---------- HTML / PDF ----------
def font_css():
    faces = [
        ("Playfair Display", 500, "normal", "playfair-display-latin-500-normal"),
        ("Playfair Display", 500, "italic", "playfair-display-latin-500-italic"),
        ("Playfair Display", 600, "normal", "playfair-display-latin-600-normal"),
        ("Source Sans 3", 400, "normal", "source-sans-3-latin-400-normal"),
        ("Source Sans 3", 400, "italic", "source-sans-3-latin-400-italic"),
        ("Source Sans 3", 600, "normal", "source-sans-3-latin-600-normal"),
        ("IBM Plex Mono", 400, "normal", "ibm-plex-mono-latin-400-normal"),
        ("IBM Plex Mono", 500, "normal", "ibm-plex-mono-latin-500-normal"),
    ]
    css = []
    for fam, w, st, fn in faces:
        p = FONTS / f"{fn}.woff2"
        if p.exists():
            b = base64.b64encode(p.read_bytes()).decode()
            css.append(
                f"@font-face{{font-family:'{fam}';font-weight:{w};font-style:{st};"
                f"src:url(data:font/woff2;base64,{b}) format('woff2');}}"
            )
    return "\n".join(css)


CSS = """
:root{--ink:#464646;--body:#555550;--muted:#6B6B6B;--line:#E8E4DF;--line2:#D6D0C8;--panel:#F5F3F0;--yellow:#FFF38D;}
@page{size:Letter;margin:0.55in 0.75in 0.7in 0.75in}
*{box-sizing:border-box}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{margin:0;font:400 10.5pt/1.5 'Source Sans 3','Segoe UI',Helvetica,Arial,sans-serif;color:var(--body);background:#fff}
.mono{font-family:'IBM Plex Mono',Consolas,monospace;text-transform:uppercase;letter-spacing:.12em;font-size:7.5pt;color:var(--muted);font-weight:500}
h1,h2,h3{font-family:'Playfair Display',Georgia,serif;font-weight:500;color:var(--ink);margin:0;letter-spacing:-.01em}
.top{display:flex;justify-content:space-between;align-items:center;padding-bottom:12px;border-bottom:1px solid var(--line)}
.mark{font-family:'Playfair Display',Georgia,serif;font-weight:600;font-size:17pt;color:var(--ink);letter-spacing:-.01em}
.mark i{display:inline-block;width:.55em;height:.55em;background:var(--yellow);border:1px solid var(--line2);border-radius:50%;margin-right:.35em;vertical-align:.05em}
.tag{border:1px solid var(--line);padding:5px 10px;border-radius:2px}
.kicker{margin:18px 0 6px}
h1{font-size:25pt;line-height:1.12;max-width:90%;padding-bottom:12px;border-bottom:2.5px solid var(--ink)}
.bl{display:grid;grid-template-columns:110px 1fr;gap:20px;padding:15px 0;border-bottom:1px solid var(--line)}
.bl .mono{padding-top:4px}
.bl p{margin:0;font-size:12pt;line-height:1.48;color:var(--ink);border-left:4px solid var(--yellow);padding-left:14px}
.figs{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;padding:14px 0 4px}
.fig .v{font-family:'Playfair Display',Georgia,serif;font-size:23pt;font-weight:500;color:var(--ink);line-height:1.05}
.fig.a .v{background:linear-gradient(transparent 70%,var(--yellow) 70%);display:inline}
.fig .l{font-size:8.7pt;line-height:1.35;color:var(--muted);margin-top:7px}
.fsrc{font-size:7.8pt;color:var(--muted);margin:8px 0 0;padding-bottom:12px;border-bottom:1px solid var(--line)}
.sec{margin-top:20px}
.sh{display:grid;grid-template-columns:70px 1fr;gap:0 16px;align-items:end;padding-bottom:10px;border-bottom:2.5px solid var(--ink);break-after:avoid}
.sh.plain{grid-template-columns:1fr}
.sh + p{break-after:avoid}
.sh .n{font-family:'Playfair Display',Georgia,serif;font-size:36pt;line-height:.9;color:var(--ink);font-weight:500}
.sh h2{font-size:15pt;line-height:1.2;margin-top:3px}
.row{display:grid;grid-template-columns:96px 1fr;gap:0 16px;padding:13px 0;border-bottom:1px solid var(--line);break-inside:avoid}
.row>.mono{padding-top:3px}
.row h3{font-size:11.5pt;margin:0 0 4px;font-family:'Source Sans 3',sans-serif;font-weight:600;color:var(--ink);letter-spacing:0}
.row p{margin:0 0 7px}.row p:last-child{margin-bottom:0}
.row ul{margin:2px 0 0;padding-left:16px}.row li{margin-bottom:4px}
.cite{font-size:8.3pt;color:var(--muted)}
blockquote{margin:9px 0;padding:2px 0 2px 14px;border-left:2px solid var(--ink);color:var(--ink)}
blockquote .who{display:block;font-size:8.3pt;color:var(--muted);margin-top:2px}
table{width:100%;border-collapse:collapse;font-size:9.2pt;margin:4px 0}
.tw{break-inside:avoid}
.tws{break-inside:auto}
table.tlt tr{break-inside:avoid}
td.tl{width:1.05in;font-family:'IBM Plex Mono',monospace;font-size:7.8pt;letter-spacing:.04em;color:var(--muted)}
table.tlt td.k{font-weight:400}
th{font-family:'IBM Plex Mono',monospace;text-transform:uppercase;letter-spacing:.1em;font-size:7.2pt;font-weight:500;color:var(--muted);text-align:left;padding:7px 10px 7px 0;border-bottom:1.5px solid var(--ink)}
td{padding:8px 10px 8px 0;border-bottom:1px solid var(--line);vertical-align:top}
tr{break-inside:avoid}
td.k{font-weight:600;color:var(--ink);width:19%}
.pill{display:inline-block;font-family:'IBM Plex Mono',monospace;font-size:7pt;letter-spacing:.06em;text-transform:uppercase;padding:1px 6px;border:1px solid var(--line2);border-radius:2px;color:var(--muted);white-space:nowrap}
.pill.p{background:var(--yellow);border-color:#E6D96E;color:var(--ink)}
.pull{background:var(--panel);padding:20px 28px;margin:20px 0 4px;text-align:center;font-family:'Playfair Display',Georgia,serif;font-style:italic;font-size:13pt;line-height:1.35;color:var(--ink);break-inside:avoid}
.pull .who{display:block;font-family:'IBM Plex Mono',monospace;font-style:normal;font-size:7.3pt;letter-spacing:.1em;text-transform:uppercase;color:var(--muted);margin-top:8px}
.two{display:grid;grid-template-columns:1fr 1.15fr;gap:28px;margin-top:22px;break-inside:avoid}
.two h3{font-family:'IBM Plex Mono',monospace;font-size:7.5pt;font-weight:500;text-transform:uppercase;letter-spacing:.12em;color:var(--muted);margin-bottom:8px;padding-bottom:6px;border-bottom:1px solid var(--line)}
.two ul{margin:0;padding-left:16px}.two li{margin-bottom:6px}
.sg{margin-top:12px}
.src{padding:5px 0;border-bottom:1px solid var(--line);break-inside:avoid;font-size:9.4pt}
.src .t{color:var(--ink);font-weight:600}
.src .m{color:var(--muted);font-size:8.4pt;margin-top:2px}
.src .u{color:var(--muted);font-size:7.4pt;word-break:break-all;margin-top:2px}
.end{margin-top:18px;padding-top:12px;border-top:1px solid var(--line);display:flex;justify-content:space-between;gap:24px;font-size:8.8pt;color:var(--muted)}
.end b{color:var(--ink)}
.samplebar{background:var(--yellow);padding:6px 12px;font-family:'IBM Plex Mono',monospace;font-size:7.5pt;letter-spacing:.08em;text-transform:uppercase;color:var(--ink);margin-bottom:14px}
"""


def render_block(b):
    t = b.get("type", "para")
    if t == "para":
        return f"<p>{fmt(b['text'])}</p>"
    if t == "bullets":
        return "<ul>" + "".join(f"<li>{fmt(x)}</li>" for x in b["items"]) + "</ul>"
    if t == "quote":
        return f"<blockquote>{fmt(b['text'])}<span class='who'>{esc(b.get('who',''))}</span></blockquote>"
    if t == "table":
        head = "".join(f"<th>{esc(h)}</th>" for h in b["headers"])
        rows = "".join(
            "<tr>" + "".join(f"<td{' class=k' if i==0 else ''}>{fmt(c)}</td>" for i, c in enumerate(row)) + "</tr>"
            for row in b["rows"]
        )
        return f"<div class='tw'><table><tr>{head}</tr>{rows}</table></div>"
    if t == "timeline":
        rows = "".join(f"<tr><td class='k tl'>{esc(i['date'])}</td><td>{fmt(i['text'])}</td></tr>" for i in b["items"])
        return f"<div class='tw tws'><table class='tlt'>{rows}</table></div>"
    raise ValueError(f"unknown block type {t}")


def render_html(r):
    m = r["meta"]
    o = []
    o.append(f"<!doctype html><html><head><meta charset='utf-8'><title>{esc(m['title'])}</title><style>{font_css()}{CSS}</style></head><body>")
    if r.get("sample"):
        o.append(f"<div class='samplebar'>{esc(r['sample'])}</div>")
    by = f" · {esc(m['prepared_by'])}" if m.get("prepared_by") else ""
    o.append(f"<div class='top'><div class='mark'><i></i>LedeWire</div><div class='mono tag'>{esc(m['type'])} · {esc(m['date'])}{by}</div></div>")
    if m.get("kicker"):
        o.append(f"<div class='mono kicker'>{esc(m['kicker'])}</div>")
    o.append(f"<h1>{esc(m['title'])}</h1>")
    o.append(f"<div class='bl'><div class='mono'>Bottom line</div><p>{fmt(r['bottom_line'])}</p></div>")
    figs = r.get("figures", [])
    if figs:
        o.append("<div class='figs'>" + "".join(
            f"<div class='fig{' a' if i==0 else ''}'><div class='v'>{esc(f['value'])}</div><div class='l'>{fmt(f['label'])}</div></div>"
            for i, f in enumerate(figs)) + "</div>")
        o.append(f"<p class='fsrc'>Source: {fmt(r['figures_source'])}</p>")
    for i, sec in enumerate(r["sections"], 1):
        o.append(f"<div class='sec'><div class='sh'><div class='n'>{i:02d}</div><div><div class='mono'>{esc(sec.get('kicker',''))}</div><h2>{esc(sec['title'])}</h2></div></div>")
        for row in sec.get("rows", []):
            o.append(f"<div class='row'><div class='mono'>{esc(row.get('label',''))}</div><div>")
            if row.get("heading"):
                o.append(f"<h3>{esc(row['heading'])}</h3>")
            for b in row["blocks"]:
                o.append(render_block(b))
            if row.get("cite"):
                o.append(f"<p class='cite'>{esc(row['cite'])}</p>")
            o.append("</div></div>")
        for b in sec.get("blocks", []):
            o.append(render_block(b))
        o.append("</div>")
    if r.get("pull_quote"):
        pq = r["pull_quote"]
        o.append(f"<div class='pull'>“{esc(pq['text'])}”<span class='who'>{esc(pq.get('who',''))}</span></div>")
    if r.get("watch") or r.get("disagree"):
        w = "".join(f"<li>{fmt(x)}</li>" for x in r.get("watch", []))
        d = "".join(f"<li>{fmt(x)}</li>" for x in r.get("disagree", []))
        o.append(f"<div class='two'><div><h3>What would change the view</h3><ul>{w}</ul></div><div><h3>Where sources disagree</h3><ul>{d or '<li>No conflicts found between the sources read.</li>'}</ul></div></div>")
    o.append("<div class='sec'><div class='sh plain'><div><div class='mono'>Sources</div><h2>"
             f"{esc(r.get('sources_title','What this rests on'))}</h2></div></div>")
    for g in r["sources"]:
        o.append(f"<div class='sg'><div class='mono' style='margin:8px 0 2px'>{esc(g['group'])}</div>")
        for it in g["items"]:
            lic = it.get("license", "free" if not g.get("paid") else "")
            pill = f"<span class='pill{' p' if g.get('paid') else ''}'>{esc(LICENSE_LABEL.get(lic, lic))}</span>" if lic else ""
            price = f" · {esc(it['price'])}" if it.get("price") else ""
            o.append(f"<div class='src'><div class='t'>{esc(it['title'])} {pill}</div><div class='m'>{esc(it['outlet'])}{(', ' + esc(it['date'])) if it.get('date') else ''}{price}{(' · ' + esc(it['note'])) if it.get('note') else ''}</div>"
                     + (f"<div class='u'>{esc(it['url'])}</div>" if it.get("url") else "") + "</div>")
        o.append("</div>")
    o.append("</div>")
    if r.get("verification"):
        o.append("<div class='sec'><div class='sh plain'><div><div class='mono'>Verification and licensing</div>"
                 f"<h2>{esc(r.get('verification_title','Checks before this goes outside your team'))}</h2></div></div>")
        o.append("<div class='tw'><table><tr><th>Item</th><th>Status</th><th>Action before external use</th></tr>" + "".join(
            f"<tr><td class='k'>{esc(v['item'])}</td><td>{fmt(v['status'])}</td><td>{fmt(v['action'])}</td></tr>" for v in r["verification"]) + "</table></div></div>")
    sp = r.get("spend", {})
    left = f"<div><b>Method.</b> {fmt(r['method'])}</div>" if r.get("method") else "<div></div>"
    right = f"<div style='text-align:right'><b>Spend.</b> {esc(sp.get('line',''))}</div>" if sp.get("line") else ""
    o.append(f"<div class='end'>{left}{right}</div>")
    o.append(f"<p class='cite' style='margin-top:10px'>{esc(r.get('disclaimer', DISCLAIMER_DEFAULT))} Facts as reported by the sources listed, as of {esc(m['date'])}.</p>")
    o.append("</body></html>")
    return "".join(o)


def build_pdf(html_text, out_pdf, r):
    m = r["meta"]
    try:
        from playwright.sync_api import sync_playwright
        exe = None
        for c in ("/opt/pw-browsers/chromium", shutil.which("chromium"), shutil.which("chromium-browser"), shutil.which("google-chrome")):
            if c and os.path.exists(c):
                exe = c
                break
        with sync_playwright() as p:
            kw = {"executable_path": exe} if exe else {}
            br = p.chromium.launch(**kw)
            pg = br.new_page()
            pg.set_content(html_text, wait_until="load")
            pg.evaluate("document.fonts.ready")
            foot = ("<div style=\"width:100%;font-family:Helvetica,Arial,sans-serif;font-size:7px;color:#6B6B6B;"
                    "padding:0 0.75in;display:flex;justify-content:space-between\">"
                    f"<span>LedeWire · {esc(m['type'])} · {esc(m['date'])}</span>"
                    "<span>Page <span class='pageNumber'></span> of <span class='totalPages'></span></span></div>")
            pg.pdf(path=str(out_pdf), format="Letter", print_background=True, prefer_css_page_size=True,
                   display_header_footer=True, header_template="<span></span>", footer_template=foot)
            br.close()
        return "chromium"
    except Exception as e:
        print(f"chromium PDF failed ({e}); trying LibreOffice from the Word file", file=sys.stderr)
        return None


# ---------- DOCX ----------
def build_docx(r, out_docx):
    from docx import Document
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Pt, RGBColor, Inches

    HEAD, TEXT, MONO = "Georgia", "Calibri", "Consolas"  # brand fonts need installing; these are safe fallbacks
    rgb = lambda h: RGBColor.from_string(h)
    d = Document()
    sec0 = d.sections[0]
    sec0.page_width, sec0.page_height = Inches(8.5), Inches(11)
    sec0.left_margin = sec0.right_margin = Inches(0.8)
    sec0.top_margin, sec0.bottom_margin = Inches(0.7), Inches(0.8)
    st = d.styles["Normal"]
    st.font.name, st.font.size = TEXT, Pt(10.5)
    st.font.color.rgb = rgb(BODY)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), TEXT)
    st.paragraph_format.space_after = Pt(6)
    st.paragraph_format.line_spacing = 1.15

    def shade(cell, hexfill):
        tcPr = cell._tc.get_or_add_tcPr()
        sh = OxmlElement("w:shd")
        sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hexfill)
        tcPr.append(sh)

    def borders(cell, **kw):
        tcPr = cell._tc.get_or_add_tcPr()
        b = OxmlElement("w:tcBorders")
        for edge in ("top", "left", "bottom", "right"):
            v = kw.get(edge)
            el = OxmlElement(f"w:{edge}")
            if v:
                el.set(qn("w:val"), "single"); el.set(qn("w:sz"), str(v[0])); el.set(qn("w:color"), v[1])
            else:
                el.set(qn("w:val"), "nil")
            b.append(el)
        tcPr.append(b)

    def para_border(p, edge, sz, color, space=4):
        pPr = p._p.get_or_add_pPr()
        pb = OxmlElement("w:pBdr")
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single"); el.set(qn("w:sz"), str(sz)); el.set(qn("w:space"), str(space)); el.set(qn("w:color"), color)
        pb.append(el); pPr.append(pb)

    def add(p, text, size=None, bold=None, italic=None, color=None, font=None, caps=False, spacing=None):
        for t, b, i in runs(text):
            run = p.add_run(t.upper() if caps else t)
            run.bold = bold if bold is not None else b
            run.italic = italic if italic is not None else i
            if size: run.font.size = Pt(size)
            if color: run.font.color.rgb = rgb(color)
            if font:
                run.font.name = font
                run._element.rPr.rFonts.set(qn("w:eastAsia"), font)
            if spacing:
                sp = OxmlElement("w:spacing"); sp.set(qn("w:val"), str(spacing)); run._element.rPr.append(sp)
        return p

    def mono(text, size=7.5):
        p = d.add_paragraph()
        p.paragraph_format.space_after = Pt(2)
        add(p, text, size=size, color=MUTED, font=MONO, caps=True, spacing=24)
        return p

    def cell_text(cell, text, size=9.5, bold=None, color=None, font=None, caps=False):
        cell.text = ""
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(2)
        add(p, text, size=size, bold=bold, color=color, font=font, caps=caps)
        return p

    def col_widths(tbl, widths):
        tbl.autofit = False
        for col, w in zip(tbl.columns, widths):
            col.width = Inches(w)
        for row in tbl.rows:
            for c, w in zip(row.cells, widths):
                c.width = Inches(w)

    def keep_together(tbl):
        rows = tbl.rows
        for i, row in enumerate(rows):
            trPr = row._tr.get_or_add_trPr()
            trPr.append(OxmlElement("w:cantSplit"))
            if i < len(rows) - 1:
                for c in row.cells:
                    for p in c.paragraphs:
                        p.paragraph_format.keep_with_next = True

    m = r["meta"]
    # footer with page number
    fp = sec0.footer.paragraphs[0]
    add(fp, f"LedeWire · {m['type']} · {m['date']}    Page ", size=7.5, color=MUTED)
    run = fp.add_run()
    for tag, txt in (("begin", None), (None, "PAGE"), ("end", None)):
        if tag:
            f = OxmlElement("w:fldChar"); f.set(qn("w:fldCharType"), tag); run._r.append(f)
        else:
            it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = txt; run._r.append(it)
    run.font.size = Pt(7.5); run.font.color.rgb = rgb(MUTED)

    if r.get("sample"):
        t = d.add_table(rows=1, cols=1); c = t.rows[0].cells[0]; shade(c, YELLOW)
        cell_text(c, r["sample"], size=7.5, color=INK, font=MONO, caps=True)
    # brand bar
    t = d.add_table(rows=1, cols=2); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    a, b = t.rows[0].cells
    cell_text(a, "● LedeWire", size=17, bold=True, color=INK, font=HEAD)
    by = f" · {m['prepared_by']}" if m.get("prepared_by") else ""
    p = cell_text(b, f"{m['type']} · {m['date']}{by}", size=7.5, color=MUTED, font=MONO, caps=True)
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for c in (a, b): borders(c, bottom=(6, LINE))
    col_widths(t, [3.0, 3.9])

    if m.get("kicker"):
        p = mono(m["kicker"]); p.paragraph_format.space_before = Pt(18)
    p = d.add_paragraph(); p.paragraph_format.space_after = Pt(10)
    add(p, m["title"], size=24, color=INK, font=HEAD)
    para_border(p, "bottom", 18, INK, 8)

    # bottom line
    t = d.add_table(rows=1, cols=2)
    a, b = t.rows[0].cells
    cell_text(a, "Bottom line", size=7.5, color=MUTED, font=MONO, caps=True)
    cell_text(b, r["bottom_line"], size=12, color=INK)
    borders(a, bottom=(4, LINE))
    borders(b, bottom=(4, LINE), left=(36, YELLOW))
    col_widths(t, [1.1, 5.8])
    d.add_paragraph().paragraph_format.space_after = Pt(2)

    figs = r.get("figures", [])
    if figs:
        t = d.add_table(rows=2, cols=len(figs))
        for i, f in enumerate(figs):
            cell_text(t.rows[0].cells[i], f["value"], size=19, color=INK, font=HEAD)
            if i == 0: shade(t.rows[0].cells[i], YELLOW)
            cell_text(t.rows[1].cells[i], f["label"], size=8.5, color=MUTED)
            for rr in (0, 1): borders(t.rows[rr].cells[i])
        col_widths(t, [6.9 / len(figs)] * len(figs)); keep_together(t)
        p = d.add_paragraph(); add(p, "Source: " + r["figures_source"], size=7.8, color=MUTED)
        para_border(p, "bottom", 4, LINE, 8)

    def block(b):
        t = b.get("type", "para")
        if t == "para":
            add(d.add_paragraph(), b["text"])
        elif t == "bullets":
            for x in b["items"]:
                p = d.add_paragraph(style="List Bullet"); add(p, x); p.paragraph_format.space_after = Pt(3)
        elif t == "quote":
            p = d.add_paragraph(); p.paragraph_format.left_indent = Inches(0.2)
            add(p, b["text"], color=INK)
            if b.get("who"): add(p, "\n" + b["who"], size=8.3, color=MUTED)
            para_border(p, "left", 12, INK, 8)
        elif t == "table":
            tb = d.add_table(rows=1, cols=len(b["headers"]))
            for i, h in enumerate(b["headers"]):
                cell_text(tb.rows[0].cells[i], h, size=7.2, color=MUTED, font=MONO, caps=True)
                borders(tb.rows[0].cells[i], bottom=(10, INK))
            for row in b["rows"]:
                cells = tb.add_row().cells
                for i, v in enumerate(row):
                    cell_text(cells[i], v, size=9.2, bold=True if i == 0 else None, color=INK if i == 0 else None)
                    borders(cells[i], bottom=(4, LINE))
            n = len(b["headers"])
            wl = [0.26, 0.6, 0.14] if (n == 3 and b["headers"][-1] == "Sources") else ([0.28, 0.2, 0.52] if n == 3 else [1 / n] * n)
            col_widths(tb, [6.9 * w for w in wl])
            keep_together(tb)
        elif t == "timeline":
            tb = d.add_table(rows=0, cols=2)
            for it in b["items"]:
                cells = tb.add_row().cells
                cell_text(cells[0], it["date"], size=8, color=MUTED, font=MONO)
                cell_text(cells[1], it["text"], size=9.2)
                for c in cells: borders(c, bottom=(4, LINE))
            col_widths(tb, [6.9 * 0.16, 6.9 * 0.84])
            keep_together(tb)

    def section_head(num, kicker, title):
        if num:
            t = d.add_table(rows=1, cols=2)
            a, b = t.rows[0].cells
            cell_text(a, num, size=30, color=INK, font=HEAD)
            col_widths(t, [0.9, 6.0])
            cells = (a, b)
        else:
            t = d.add_table(rows=1, cols=1)
            b = t.rows[0].cells[0]
            col_widths(t, [6.9])
            cells = (b,)
        b.text = ""
        p = b.paragraphs[0]; add(p, kicker, size=7.5, color=MUTED, font=MONO, caps=True, spacing=24)
        p2 = b.add_paragraph(); add(p2, title, size=15, color=INK, font=HEAD)
        for c in cells:
            borders(c, bottom=(18, INK))
            for pp in c.paragraphs: pp.paragraph_format.keep_with_next = True
        sp = d.add_paragraph(); sp.paragraph_format.space_after = Pt(0)
        sp.paragraph_format.keep_with_next = True

    for i, s in enumerate(r["sections"], 1):
        sp = d.add_paragraph(); sp.paragraph_format.space_before = Pt(8)
        section_head(f"{i:02d}", s.get("kicker", ""), s["title"])
        for row in s.get("rows", []):
            t = d.add_table(rows=1, cols=2)
            a, bcell = t.rows[0].cells
            cell_text(a, row.get("label", ""), size=7.2, color=MUTED, font=MONO, caps=True)
            bcell.text = ""
            first = True
            if row.get("heading"):
                p = bcell.paragraphs[0]; add(p, row["heading"], size=11.5, bold=True, color=INK); first = False
            for blk in row["blocks"]:
                tp = blk.get("type", "para")
                if tp == "para":
                    p = bcell.paragraphs[0] if first else bcell.add_paragraph(); first = False
                    add(p, blk["text"])
                elif tp == "bullets":
                    for x in blk["items"]:
                        p = bcell.paragraphs[0] if first else bcell.add_paragraph(); first = False
                        add(p, "• " + x); p.paragraph_format.left_indent = Inches(0.15); p.paragraph_format.first_line_indent = Inches(-0.15)
                elif tp == "quote":
                    p = bcell.paragraphs[0] if first else bcell.add_paragraph(); first = False
                    p.paragraph_format.left_indent = Inches(0.2)
                    add(p, blk["text"], color=INK)
                    if blk.get("who"): add(p, "\n" + blk["who"], size=8.3, color=MUTED)
                    para_border(p, "left", 12, INK, 8)
            if row.get("cite"):
                p = bcell.add_paragraph(); add(p, row["cite"], size=8.3, color=MUTED)
            for c in (a, bcell): borders(c, bottom=(4, LINE))
            col_widths(t, [1.3, 5.6]); keep_together(t)
        for blk in s.get("blocks", []):
            block(blk)

    if r.get("pull_quote"):
        t = d.add_table(rows=1, cols=1); c = t.rows[0].cells[0]; shade(c, PANEL)
        c.text = ""; p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add(p, "“" + r["pull_quote"]["text"] + "”", size=13, italic=True, color=INK, font=HEAD)
        p2 = c.add_paragraph(); p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add(p2, r["pull_quote"].get("who", ""), size=7.3, color=MUTED, font=MONO, caps=True)

    if r.get("watch") or r.get("disagree"):
        d.add_paragraph()
        t = d.add_table(rows=1, cols=2)
        a, b = t.rows[0].cells
        for cell, title, items in ((a, "What would change the view", r.get("watch", [])),
                                   (b, "Where sources disagree", r.get("disagree", []) or ["No conflicts found between the sources read."])):
            cell.text = ""
            add(cell.paragraphs[0], title, size=7.5, color=MUTED, font=MONO, caps=True)
            borders(cell, bottom=(4, LINE))
            for x in items:
                p = cell.add_paragraph(); add(p, "• " + x, size=9.8)
                p.paragraph_format.left_indent = Inches(0.15); p.paragraph_format.first_line_indent = Inches(-0.15)
        col_widths(t, [3.2, 3.7]); keep_together(t)

    d.add_paragraph()
    section_head("", "Sources", r.get("sources_title", "What this rests on"))
    for g in r["sources"]:
        gp = mono(g["group"]); gp.paragraph_format.space_before = Pt(8); gp.paragraph_format.keep_with_next = True
        for it in g["items"]:
            lic = it.get("license", "free" if not g.get("paid") else "")
            p = d.add_paragraph(); p.paragraph_format.space_after = Pt(1); p.paragraph_format.keep_with_next = True
            add(p, it["title"], bold=True, color=INK, size=9.6)
            if lic: add(p, f"   [{LICENSE_LABEL.get(lic, lic)}]", size=7.5, color=MUTED, font=MONO)
            p2 = d.add_paragraph(); p2.paragraph_format.space_after = Pt(1); p2.paragraph_format.keep_with_next = bool(it.get("url"))
            add(p2, it["outlet"] + (f", {it['date']}" if it.get("date") else "") + (f" · {it['price']}" if it.get("price") else "") + (f" · {it['note']}" if it.get("note") else ""), size=8.4, color=MUTED)
            if it.get("url"):
                p3 = d.add_paragraph(); add(p3, it["url"], size=7.4, color=MUTED)
                para_border(p3, "bottom", 4, LINE, 4)

    if r.get("verification"):
        d.add_paragraph()
        section_head("", "Verification and licensing", r.get("verification_title", "Checks before this goes outside your team"))
        tb = d.add_table(rows=1, cols=3)
        for i, h in enumerate(("Item", "Status", "Action before external use")):
            cell_text(tb.rows[0].cells[i], h, size=7.2, color=MUTED, font=MONO, caps=True)
            borders(tb.rows[0].cells[i], bottom=(10, INK))
        for v in r["verification"]:
            cs = tb.add_row().cells
            cell_text(cs[0], v["item"], size=9, bold=True, color=INK)
            cell_text(cs[1], v["status"], size=9)
            cell_text(cs[2], v["action"], size=9)
            for c in cs: borders(c, bottom=(4, LINE))
        col_widths(tb, [1.3, 3.2, 2.4]); keep_together(tb)

    sp = r.get("spend", {})
    d.add_paragraph()
    if r.get("method"):
        p = d.add_paragraph(); add(p, "**Method.** " + r["method"], size=8.8, color=MUTED); para_border(p, "top", 4, LINE, 6)
    if sp.get("line"):
        p = d.add_paragraph(); add(p, "**Spend.** " + sp["line"], size=8.8, color=MUTED)
    p = d.add_paragraph()
    add(p, f"{r.get('disclaimer', DISCLAIMER_DEFAULT)} Facts as reported by the sources listed, as of {m['date']}.", size=8.3, color=MUTED)
    d.save(out_docx)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("report")
    ap.add_argument("--out", default=".")
    ap.add_argument("--pdf", action="store_true")
    ap.add_argument("--docx", action="store_true")
    ap.add_argument("--html", action="store_true")
    a = ap.parse_args()
    r = json.loads(Path(a.report).read_text())
    errs, warns = validate(r)
    for w in warns: print("warning:", w, file=sys.stderr)
    if errs:
        for e in errs: print("error:", e, file=sys.stderr)
        sys.exit(2)
    want_pdf, want_docx = a.pdf or not (a.docx or a.html), a.docx or not (a.pdf or a.html)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    stem = re.sub(r"[^a-z0-9]+", "-", r["meta"]["title"].lower()).strip("-")[:60] or "report"
    h = render_html(r)
    if a.html:
        (out / f"{stem}.html").write_text(h); print(out / f"{stem}.html")
    docx_path = out / f"{stem}.docx"
    if want_docx or want_pdf:
        build_docx(r, docx_path)  # also the fallback source for PDF
    if want_pdf:
        pdf = out / f"{stem}.pdf"
        if not build_pdf(h, pdf, r):
            subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(out), str(docx_path)], check=True, capture_output=True)
        print(pdf)
    if want_docx:
        print(docx_path)
    elif docx_path.exists():
        docx_path.unlink()


if __name__ == "__main__":
    main()
