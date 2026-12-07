---
name: ledewire-report-format
description: Build the standard LedeWire research brief as a branded PDF and Word file from finished LedeWire research. Use when any LedeWire research skill (research brief, coverage review, fact check, analyst report, thesis test or earnings research) reaches its delivery step, or when the user asks for a PDF or Word version of LedeWire research. Not for doing the research, and not for documents unrelated to LedeWire research.
---

# LedeWire report format

One format for every research output: answer first, every figure sourced, what is new marked and proved, conflicts and licence limits shown. The script builds the PDF and Word file from one JSON file, so the layout is the same each time and takes seconds.

## 1. Keep a claim ledger while you read

Give each source an ID (S1, S2 …) and save its text to a file as soon as you read it (see step 6). As you read, note the claim, the figure, and the source ID it came from. Build the report from that ledger, not from memory. If a figure has no source in the ledger, it does not go in. This is what the evidence and the figure tiles rest on.

## 2. Write the report file

Write one JSON file following `reference/report-schema.md`. The rules:

- **Title** states the conclusion, not the topic.
- **Bottom line** is three to five lines: the answer, how confident you are, and what it rests on.
- **Figures**: up to four, each a number a reader can check. `figures_source` names where they came from. No figure without a source.
- **Sections** are numbered by the script. Use the recipe for the skill you are delivering (see the schema reference).
- **Mark inference** as inference, in the text.
- **Where sources disagree**: list every conflict you found and which figure you used. If none, the report says so.
- **What is new**: every finding presented as new carries one checkable reason (not in the filings, not on the call, only in local, regional, trade or foreign press, or contradicts management or an official), and passed the playbook's free-web check. Everything else is labelled "context, not differentiated." Count origins, not outlets.
- **Sources**: every item with outlet, date, price and licence (`full`, `partial`, `free`, or `public-domain` for filings). Paid items need a licence. Use an item's `note` for its flags: in filings or not, local or trade press, single source, date checked in the text.
- **Not verified**: put single-source items, secondhand figures, undated items and unverified quotes in the verification table.
- **Verification table**: always include a licensing row that names the partial-use items and says what that allows, plus a time-sensitivity row. Add rows for source quality, secondhand figures and anything else the reader should check before the report goes outside their team.
- **Method and spend**: queries run, items read against items bought, amount spent, balance left.
- **Your arithmetic**: label any figure you calculated as yours.
- **Disclaimer**: finance reports (analyst report, thesis test, earnings research) keep "Research support, not investment advice." Every other report uses the research line: "Research support. Check each source's licence before publishing or citing." Set `disclaimer` to match.
- **Citations**: if the user gave a citation style (APA, Chicago, MLA), put a citations section in that style before the sources list.
- `meta.prepared_by` is optional. Put the user's name or organisation there when they will send it on.
- Do not set `sample` on a real report.

## 3. Build it

```
python3 scripts/build_report.py report.json --out OUTDIR
```

This writes a PDF and a Word file. Add `--pdf` or `--docx` for one. The script stops with an error if a required field is missing and warns about paid sources with no licence.

Dependencies are in `requirements.txt` in this skill. From this folder: `python3 -m pip install -r requirements.txt`. `build_report.py` needs `python-docx`. The PDF uses headless Chromium through Playwright (`python3 -m playwright install chromium`) and falls back to LibreOffice if Chromium is missing. If neither works, deliver the Word file and say the PDF could not be built. `build_source_pack.py` uses only the Python standard library.

## 4. Look at it

Render the PDF pages to images and look at every page before sending. Check for a table split across pages, a nearly empty last page, text running off the edge, and a figure that wraps. Fix the JSON (shorten text, cut a row) and rebuild.

The PDF uses the LedeWire fonts. The Word file uses Georgia and Calibri, which is the editable version.

## 5. Depth

A report is not a list of snippets. Use this order: Context (with a short dated timeline), Evidence by claim, Analysis, Implications, What to watch. Each finding runs three to five sentences: what happened, who and when, a short attributed quote where the licence allows, why it matters, how solid it is. Cite source IDs in the cite line (for example "S4, S9"). Label our own analysis and any inference as such. Partial-use sources get a summary and a short quote at most.

## 6. Source pack

The text of a paid item is lost once the session moves on, and each re-read is charged again. So save it when you read it, and ship a pack with the report.

- SEC filings: keep the passages you relied on as excerpts, with the URL. The full filing is public and too long to ship.
- Full-use and free items: write the article body to `cleaned/S#.md` verbatim, with site menus, related-article lists, ads, subscribe prompts and footers removed. Do not reword anything in the body. Note what you removed.
- Partial-use items: write only your own summary and short excerpts. Never keep the full text.
- Build the pack: `python3 scripts/build_source_pack.py pack.json --out OUTDIR`. It writes one markdown file per source, an `index.md`, a personal-use notice on every file, and a zip.
- The notice says: personal use only; redistributing violates the terms of service and the licence terms. Point to LedeWire's terms and the item's licence document. Do not restate the terms.
- What may be stored or attached is set by each item's licence. Do not assume a default. If the user asks, point them to that licence and to LedeWire's terms of service. Do not restate the terms.

## 7. Deliver

Send the report files and the source pack zip. In the chat, give the bottom line, the figures, and the spend line. Do not paste the whole report. Say which items are partial-use, because that limits how the user can share them.
