#!/usr/bin/env python3
"""Build a LedeWire source pack: one cleaned markdown file per source, an index, a
personal-use notice, and a zip.

Usage:  python3 build_source_pack.py pack.json --out OUTDIR

pack.json:
{
  "title": "Neocloud leverage thesis test",
  "date": "October 19, 2026",
  "items": [
    {"id": "S1", "title": "", "outlet": "", "date": "", "url": "",
     "access": "paid" | "free",
     "price": "2¢", "purchase_id": "", "license": "full" | "partial",
     "license_type": "ON_DEMAND_FULL_USE_LICENSE", "license_url": "",
     "text_file": "cleaned/S1.md",          # full-use and free items: cleaned article text
     "summary": "...", "excerpts": ["..."],   # partial-use items: your summary and short quotes
     "removed": "site menu, related links, footer"}   # what was stripped
  ]
}

Rules the script enforces:
- A paid item with license "partial" never gets full text: if text_file is set the script stops.
- A paid item needs a license; a full-use item needs text_file; a partial item needs summary.
- A free item needs text_file, or summary and excerpts. Use the second for SEC filings, which run to
  hundreds of thousands of characters and are public at their URL: keep the passages you relied on.
- Every file opens with the notice and a header block (title, outlet, date, URL, price,
  purchase id, licence, what was removed).
"""
import argparse, json, os, shutil, sys, zipfile

NOTICE = ("**Personal use only.** This pack holds material obtained through LedeWire under "
          "each publisher's licence. Redistributing it violates the terms of service and the "
          "licence terms. Do not post, forward or republish it. Partial-use items contain only "
          "a summary and short excerpts for that reason. Check LedeWire's terms and each "
          "item's licence document before quoting in anything you publish.")


def slug(i):
    return i["id"]


def header(i):
    rows = [("Source ID", i["id"]), ("Outlet", i.get("outlet", "")), ("Date", i.get("date", "")),
            ("URL", i.get("url", "")), ("Access", i.get("access", ""))]
    if i.get("access") == "paid":
        rows += [("Price", i.get("price", "")), ("Purchase ID", i.get("purchase_id", "")),
                 ("Licence", {"full": "Full use", "partial": "Partial use only"}.get(i.get("license"), "")),
                 ("Licence type", i.get("license_type", "")), ("Licence document", i.get("license_url", ""))]
    if i.get("removed"):
        rows.append(("Removed from text", i["removed"]))
    return "\n".join(f"- **{k}:** {v}" for k, v in rows if v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pack"); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    p = json.load(open(a.pack)); base = os.path.dirname(os.path.abspath(a.pack))
    items = p["items"]; errs = []
    for i in items:
        paid = i.get("access") == "paid"
        if paid and i.get("license") not in ("full", "partial"):
            errs.append(f'{i["id"]}: paid item needs license full|partial')
        if paid and i.get("license") == "partial" and i.get("text_file"):
            errs.append(f'{i["id"]}: partial-use item must not carry full text')
        if paid and i.get("license") == "full" and not i.get("text_file"):
            errs.append(f'{i["id"]}: needs text_file')
        if not paid and not (i.get("text_file") or i.get("summary")):
            errs.append(f'{i["id"]}: free item needs text_file, or summary and excerpts for a long filing')
        if paid and i.get("license") == "partial" and not i.get("summary"):
            errs.append(f'{i["id"]}: partial-use item needs summary')
    if errs:
        sys.exit("ERRORS:\n" + "\n".join(errs))

    name = "source-pack"
    root = os.path.join(a.out, name); shutil.rmtree(root, ignore_errors=True)
    os.makedirs(os.path.join(root, "sources"))
    for i in items:
        out = [f'# {i["id"]} · {i["title"]}', "", f"> {NOTICE}", "", header(i), "", "---", ""]
        if i.get("text_file"):
            out.append(open(os.path.join(base, i["text_file"]), encoding="utf-8").read().strip())
        else:
            why = "partial-use item: no full text is kept" if i.get("access") == "paid" else "long public document: see the URL for the full text"
            out += [f"## Summary ({why})", "", i["summary"].strip(), ""]
            if i.get("excerpts"):
                out += ["## Short excerpts", ""] + [f"> {e.strip()}\n" for e in i["excerpts"]]
        open(os.path.join(root, "sources", slug(i) + ".md"), "w", encoding="utf-8").write("\n".join(out) + "\n")

    idx = [f'# Source pack: {p["title"]}', "", f'Prepared {p["date"]}.', "", f"> {NOTICE}", "",
           "| ID | Title | Outlet | Date | Access | Kept in pack |", "|---|---|---|---|---|---|"]
    for i in items:
        kept = "Cleaned full text" if i.get("text_file") else "Summary and excerpts"
        idx.append(f'| [{i["id"]}](sources/{i["id"]}.md) | {i["title"]} | {i.get("outlet","")} | '
                   f'{i.get("date","")} | {i.get("access","")} | {kept} |')
    idx += ["", "Report evidence rows cite these IDs. Cleaned text is the article body with site menus, "
            "related-article lists, ads and footers removed; nothing in the body is reworded."]
    open(os.path.join(root, "index.md"), "w", encoding="utf-8").write("\n".join(idx) + "\n")
    open(os.path.join(root, "README-personal-use-only.txt"), "w").write(NOTICE.replace("**", "") + "\n")

    z = os.path.join(a.out, "LedeWire-source-pack.zip")
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for d, _, fs in os.walk(root):
            for f in fs:
                fp = os.path.join(d, f); zf.write(fp, os.path.relpath(fp, a.out))
    print("wrote", root, "and", z, f"({len(items)} items)")


if __name__ == "__main__":
    main()
