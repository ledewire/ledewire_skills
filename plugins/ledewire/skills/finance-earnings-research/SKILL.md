---
name: finance-earnings-research
description: Pre-earnings prep or post-earnings move analysis on a public company: what to watch before the print, what is not in filings or calls, and why the stock moved after results. Filings and call transcripts set the targets, then LedeWire's catalogue is searched across local, regional, trade and foreign press for what management has not said. Use only when the user asks for LedeWire, paid or licensed sources, or when the project instructions say to use LedeWire for research. Do not use for an ordinary earnings question with no such signal. Not for a full company report (use finance-analyst-report) or testing a broader thesis (use finance-thesis-test).
---

# Earnings research

Goal: give a busy analyst the differentiated, checkable findings first, so anyone scanning the output sees what is new and why. Short beats long. Follow `ledewire-playbook` for the method: ground, search, look before buying, spend only with a yes inside the agreed session budget and the account daily cap, and prove what the catalogue added.

No price targets and no predictions of the print.

## 1. Ground in filings

- **Primary record:** the latest 10-Q or 10-K and the 8-Ks since then, found with `ticker` and `form_type` (0¢). Save each to disk and search the file. Do not read it whole.
- Write a one-page digest: guidance and the next-quarter numbers it implies, outlook language that changed from the prior quarter, backlog, inventory or dealer metrics, tariff, legal and labour disclosures, risk factors, and the **footprint**: plants, sites, states, towns, producing regions, key suppliers and customers.
- List management's specific claims. Each one is something to test.

## 2. Add the calls

- The last two or three earnings calls: management's stated view, and analyst questions that got no clear answer.
- Sources: the company's investor-relations transcripts or webcasts (free), or transcripts in the catalogue where the company has them (they carry an `earnings_call` block). Coverage varies by company. Check before you rely on it.
- Summary sites and web-fetch tools return paraphrase, not verbatim text. Label call quotes unverified unless you read a full transcript.

## 3. Search the catalogue

Follow the playbook's search step, one call at a time, with these defaults:

1. Sweep with queries built from the digest, including queries without the company's name: the product, the input costs, the region, the policy.
2. Narrow by publication to the outlets the sweep surfaced.
3. Footprint is the default for this skill: one query per plant town, state or producing region. Add trade, industry and foreign press where the company has sector or overseas exposure.
4. Forums mostly add noise for large companies. Use them for consumer products.

Then look before you buy, and show the approval table with the claim or open question each item tests. Agree a per-session budget first if you have not already, track spend, and stop to ask if the next buy would pass that budget or the daily cap. Buy the best five to eight first.

## 4. Write the report

About one page of body, with provenance below.

1. **Background (three or four lines):** print date, what guidance implies, consensus if you have a source for it, and what is already priced in by the sources' account.
2. **Key points (four to six).** Each has:
   - the finding in one line;
   - "Why this is differentiated": one checkable reason: not in any filing, not on the call, only in local, regional, trade or foreign press, or contradicts a management statement. If none applies, it is not a key point;
   - where management said something specific, "Management said … / we found …";
   - why it matters, which direction it points, and what would confirm it.
   Lead with points that contradict management or fill a gap management left open. Run the playbook's free-web check on each one.
3. **Other things we found:** a short paragraph for items too weak to be key points, labelled "context, not differentiated."
4. **Provenance:** a table with one row per source: outlet, title, date checked in the text, days before the print, price, and flags (in the filings? local press? single source?). Below it: total spend, balance left, failed retrievals, and a "not verified" list (call wording, thin consensus, single-source items, unconfirmed print time, official estimates).

Mark inference and your own arithmetic as yours. Recheck any comparison across metrics, such as segment sales against total revenue.

Articles published after the print are valid for explaining a move. For a preview, only what was published before the print counts.

## 5. Deliver

Build the result with `ledewire-report-format`, using its earnings recipe. In the chat, give the key points in one line each and the spend line. End with "Research support, not investment advice."

After the print, offer to score each key point against what actually moved the stock.
