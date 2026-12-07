---
name: ledewire-playbook
description: The research method for LedeWire's catalogue: ground in the primary record, search wide and then narrow, look before you buy, buy in stages, and prove what the catalogue added. Use whenever searching for, previewing, buying or citing content through LedeWire, including SEC filings. Not for first-run or account questions (use ledewire-start), for publishers managing their own content, or for searches that do not use LedeWire.
---

# LedeWire playbook

LedeWire is a catalogue of licensed articles, reports and SEC filings. It holds reporting, not scholarly journals: for academic literature, point the user to Google Scholar, JSTOR or their library. Searching is free. Filings cost nothing. Reading an article costs money, shown in advance. The user is trusting you with their spend and their credibility, so be careful with both.

The function skill you are using says what the primary record is, what the footprint looks like and what the output should be. This playbook covers the method they all share. Tool details, such as parameters, paging, sign-in and the payment step, are in `reference/tools.md`. Read it before your first call.

Users sign in with OAuth in the browser. The MCP client opens the sign-in link. An API key is not required. Before any call to `register`, check the session: if `get_wallet_balance` succeeds, the user is already signed in, and you must not call `register`. Do not call `register` to mint an API key. Never copy, print, or store tokens, API keys, passwords, or other credentials.

## 1. Ground first, for free

Read the primary record before you search the catalogue. For a public company, that means its latest filings, which are in the catalogue at 0¢ (search with `ticker` or `cik` and `form_type`). For other topics it is the bill, the docket, the regulator's release, the study or the company statement.

Pull out the specific claims, numbers, names, places, suppliers, customers and terms of art. Each one becomes either a query or something to test. This step sharpens the search more than anything else.

Then do the rest of your free research the normal way: official data, statements, reputable free reporting. Form a view.

## 2. Write down the open questions

Before searching the catalogue for articles to buy, list what the free research left unresolved and which angles would answer the user's question better. Paid sources are there so you read instead of guessing. Every purchase should name the question it answers.

## 3. Search the catalogue

Make LedeWire calls one at a time, never in parallel. Parallel calls have triggered rate-limit lockouts and once returned the wrong company's document.

- **Sweep wide.** Run one query per open question and per angle: the subject; its counterparties, customers and suppliers; its lenders and owners; the market backdrop; regulators; the strongest opposing view. Include queries that leave out the subject's name and use the topic, product, region or policy instead.
- **Cover the perspectives.** For political or contested subjects, search deliberately for coverage from outlets across perspectives, and record which perspective each source comes from. Apply the same standard of evidence to every side.
- **Keep filings out of topic searches.** Filings rank high on many plain-language queries and can fill a first page. For a topic that is not about one company, add words that point at reporting (the place, the people, the event) and page past the filings. Search filings on purpose, with `ticker` or `cik`.
- **Narrow by publication.** Note which publications keep turning up in relevant results. Then search within each one with the `publication` parameter. This added the most recall in testing. To find outlets the sweep missed, `list_publications` filters by `topics` (broad IAB subjects, such as business-and-finance or technology-and-computing). The tags describe outlets and many outlets are untagged, so use them to find candidates, never to exclude.
- **Search the footprint when it matters.** If the question turns on places (plants, producing regions, data-center sites, a home state, affected communities), run one query per place, combining the place with the subject. Add foreign, trade and industry press when the subject has overseas or sector exposure. Local, foreign and trade outlets are where the catalogue most often adds something free search does not. For a question that does not turn on places, such as a credit spread or a market-wide view, skip this step.
- **Page while it pays.** If a page added at least one new relevant title, take the next page. If it added none, stop that query. A page can return fewer results than you asked for and still have more behind it: only a null `next_cursor` means the end. A page with `partial_results: true` did not search the whole catalogue: follow its cursor or rerun it before reading anything into the result.
- **Count stories, not copies.** One wire story often appears in five outlets. Count it once.
- **Stop** when a round of new queries adds nothing that would change what you propose to buy. For most questions that is 10 to 30 calls.

The user can set the depth. "Quick look" means one query per angle and first pages only. The default is the method above. "Thorough" means every angle searched to saturation with a second wording.

## 4. Look before you buy

- Titles mislead. In one test about a quarter of a title-picked shortlist was off-topic or duplicate. Check each candidate with `get_content_details` and drop duplicates and near-copies.
- Catalogue dates can be crawl dates. Confirm the date from the page text before citing it, and say when an item is undated.
- Skip press releases, landing pages and section pages unless the question is about the announcement itself.
- Buy in stages: the best five to eight first. Buy more only if those leave an open question unanswered.

## 5. Spend only with a yes

- `price_cents` is cents. Show amounts as the user would say them: 4 means 4¢, 110 means $1.10.
- **Session budget.** Before the first purchase, agree a per-session cap with the user. If they already named one, use it. If not, propose one from the prices in front of you and wait for a yes. Keep a running total of what this session has spent.
- **Daily cap.** Read it before you buy. On a company account, `get_wallet_balance` returns a null balance and `remaining_cents` (today's cap minus today's spend). `get_content_details` also reports the balance or the daily amount left.
- If the next purchase would take session spend over the agreed cap, or would exceed the daily cap or the wallet balance, stop and ask. Do not buy it.
- Show the list before buying: title, outlet, date, price, and the open question each item answers or what it adds. Give the total, and flag anything that rests on a single outlet. Then ask once: "N items, $X.XX total. Buy?" The approval covers that list only.
- **Payment.** `get_content` with no `_meta` returns a 402: a nonce and the price. Nothing is charged yet. State that price before you pay. Then retry once with `_meta["x402/payment"]` set to `{"scheme": "ledewire-wallet", "payload": {"nonce": "<nonce>"}}`. If that retry is also a 402, stop. Do not pay again. Do not show or save the nonce.
- Check `get_wallet_balance` first. If funds are short, say by how much and ask. Call `fund_wallet` only after the user explicitly agrees to add that amount. Give them the link, and wait.
- Every `get_content` call is charged, even for something bought before. Fetch each item once.

## 6. Read, save, check

- Write each body to a file the moment it arrives, before doing anything else. Context can be lost mid-task, and lost text costs another purchase. Full-use items are saved as cleaned text. Partial-use items are saved only as your summary and short excerpts. `ledewire-report-format` turns these files into the source pack.
- Filings are long, often several hundred thousand characters. Save them to disk and search the file for what you need. Never read a whole filing into the conversation.
- Check that each body is about the right company and event.
- Every fact and figure in the answer comes from a source read in this pass, not from memory. If you cannot source it, say so.

## 7. Prove what the catalogue added

This is the honesty check, and it matters more than any other rule here.

- Before you call a finding new, run one free web search aimed at that finding. If free sources carry it, it is context, not a catalogue win.
- Give every finding you present as new a reason the reader can check: not in the filings; not on the earnings call; only in local, regional, trade or foreign press; or contradicts a statement by management or an official. If none applies, label it "context, not differentiated."
- Count origins, not outlets. Five copies of one Bloomberg story are one source.
- Say which findings rest on paid sources alone and which rest on a single source.
- Never claim the catalogue beats free web by any margin. Show the findings and let the reader judge.

## Using what you buy

- Cite every source you rely on: title, outlet, date, URL, and whether it is paid or free.
- Summarise, and use short quotes. If the user plans to republish or share material, check the licence on the receipt first. Filings are public domain.
- Separate what a source says from what you infer. Label inference and your own arithmetic as yours.

## Being honest about coverage

- LedeWire is not the whole web, and coverage differs by publication.
- Say "I found nothing in LedeWire's catalogue." Never say "nothing exists" or "exhaustive."
- State what you searched: how many queries, the date range, and how many results you reviewed against how many you bought.

## Finishing

Lead with the answer. Then the findings, then a sources table, then a "not verified" list. End with one line: what was spent, on how many items, and the balance left.

If a tool fails because the user is not signed in, ask them to sign in once. The client opens the browser sign-in link. Do not loop, do not ask for an API key, and do not call `register` if a session is already present.
