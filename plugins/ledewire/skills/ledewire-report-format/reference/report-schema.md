# Report JSON

Inline text accepts `**bold**` and `*italic*`. A complete example is `example-report.json`, a fictional earnings preview.

```
{
  "sample": "optional banner for demos only",
  "meta": {
    "kicker": "Sector · Topic",            optional
    "type": "Thesis test",                 required: Research brief | Coverage review | Fact check | Analyst report | Thesis test | Earnings research
    "date": "October 19, 2026",            required
    "title": "Conclusion as a sentence.",  required
    "prepared_by": "Name or firm"          optional, shown beside the date
  },
  "bottom_line": "3-5 lines.",             required
  "figures": [ {"value": "$51.9B", "label": "what it is"} ],   up to 4
  "figures_source": "where they came from",                    required with figures
  "sections": [
    {
      "kicker": "Verdicts", "title": "Section title",
      "blocks": [ ...blocks... ],          full-width content
      "rows":   [ {"label": "Balance sheet", "heading": "optional",
                   "blocks": [ ...blocks... ], "cite": "Outlet, date (paid, partial use)"} ]
    }
  ],
  "pull_quote": {"text": "...", "who": "Name, outlet"},         optional
  "watch": ["what would change the view"],
  "disagree": ["**Topic.** the conflict and which figure is used"],
  "sources_title": "What this rests on",                       optional
  "sources": [
    {"group": "Paid via LedeWire · 13 items", "paid": true,
     "items": [ {"title": "", "outlet": "", "date": "", "price": "6¢",
                 "license": "full | partial", "url": "",
                 "note": "optional flags: not in filings · local press · date checked"} ]},
    {"group": "Free primary",
     "items": [ {"title": "", "outlet": "", "date": "", "url": "",
                 "license": "free | public-domain"} ]}
  ],
  "verification": [ {"item": "", "status": "", "action": ""} ],
  "verification_title": "optional heading",
  "method": "queries run, items read against bought",
  "spend": {"line": "25¢ on 13 items. Balance after: 167¢."},
  "disclaimer": "optional, defaults to the finance line"
}
```

Blocks: `{"type":"para","text":""}`, `{"type":"bullets","items":[]}`, `{"type":"quote","text":"","who":""}`, `{"type":"table","headers":[],"rows":[[]]}`, `{"type":"timeline","items":[{"date":"Oct 14","text":""}]}`. The first column of a table is shown bold. A three-column table whose last header is "Sources" gets a wide middle column in Word.

## Section recipes

Cite source IDs (S1, S2 …) in text and in `cite` lines; the IDs match the source pack. Each finding runs three to five sentences. Label our own analysis and any inference.

**Thesis test**
1. Context: two or three sentences and a `timeline` block of dated events.
2. Verdicts: a table with Claim, Verdict (supported, contested, not shown yet, widely held), Evidence.
3. Evidence by claim: one row per claim with a `heading`, a para of three to five sentences, a short quote where the licence allows, and a `cite`. Give refuting evidence the same space as supporting evidence.
4. Analysis: "Our read (not from the sources)": arithmetic from filings, inference, where the thesis could be wrong.
5. Implications: a table with If, Then, Sources.
`watch` holds what would change the view. `disagree` lists every source conflict and the figure used.

**Analyst report**
1. Context with a timeline.
2. Key findings: one row per sub-question, each with a `cite`.
3. Where the sources agree with consensus and where they add something new.
4. Analysis, marked as ours.
5. Risks and implications table.
Evidence table as a table block. `watch` holds what would change the view.

**Earnings research** (about one page of body)
1. Background: three or four lines on the print date, what guidance implies, consensus if sourced, and what is priced in.
2. Key points: four to six rows, each with a `heading` (the finding), a para that opens with "Why this is differentiated:", then "Management said … / we found …" where it applies, why it matters, its direction and what would confirm it, and a `cite`. A finding with no checkable reason is not a key point.
3. Other things we found: one para, labelled context, not differentiated.
4. Provenance: a table with Outlet, Title, Date checked, Days before print, Price, Flags.
The verification table holds the "not verified" list. No price targets or predictions.

**Research brief**
1. Background and timeline: who and what, with a `timeline` block.
2. Key findings: one row per question, each with a `heading`, a para of three to five sentences, the reason it is new where the catalogue added it, and a `cite`.
3. Where sources disagree. For contested subjects, how the main perspectives differ, stated fairly, with the sources for each.
4. Open questions.
`watch` holds what to watch. Research disclaimer.

**Coverage review**
1. What has been said: rows by angle, plus a `timeline` in date order. For a researcher, a table of counts by outlet and period, noting it covers only what was searched.
2. Closest to the angle and how it differs (for a writer), or the main patterns (for a researcher).
3. Gaps worth taking: each tied to what was and was not found.
Method names the queries, date ranges, outlets seen with their coverage start dates, and what could not be checked. Research disclaimer. Never write "no one has written this"; write "nothing found", and where you looked.

**Fact check**
1. The claim and the verdict: a table with Part of claim, Rating (confirmed, contradicted, misleading, unverified), Evidence.
2. Evidence by part: one row per part with the primary record first, the origin of the claim, then corroborating and contradicting coverage, with dates and a `cite`.
3. What could not be checked and what would settle it.
Research disclaimer.

## Source pack

`scripts/build_source_pack.py` takes a `pack.json` (see the script header) and writes `source-pack/` and a zip. Full-use and free items carry cleaned text saved at read time; partial-use items carry a summary and short excerpts only. Every file opens with the personal-use notice.
