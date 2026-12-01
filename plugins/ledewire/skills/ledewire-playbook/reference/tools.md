# LedeWire tool notes

Facts about the tools that the playbook relies on. Go by the tool descriptions if they disagree with this file, because the tools change.

## Which tools

- No account needed: `search_content`, `list_publications`, `list_publication_works`, `list_topics`.
- Needs a signed-in user: `get_wallet_balance`, `get_content_details`, `get_content`, `list_purchases`, `fund_wallet`.
- Seller tools (`register_content`, `update_content`, sales and analytics) are for publishers. Do not use them for research.

## search_content

- Parameters: `query`, `ticker`, `cik`, `form_type`, `publication`, `max_price_cents`, `limit`, `cursor`. Unknown parameters are rejected with an error naming them.
- Always pass `query`. Without it, brokered sources are skipped.
- `ticker` or `cik` with `form_type` (10-K, 10-Q, 8-K, and so on) returns that company's filings. Filings carry a `filing` block with filer, form type, filing date, period of report and accession number, and they cost 0¢.
- `publication` takes a publication id (from a result's `publication` block or `list_publications`) and limits the search to that outlet.
- Each result carries a `publication` block with the outlet's id, name and topics, and an `earnings_call` block when the item is a call transcript. Transcript coverage varies by company. Check before relying on it.
- `teaser` is usually empty for articles. Judge by title, outlet, date and `get_content_details`.
- Paging: pass `next_cursor` back as `cursor` with the same arguments. Changing `limit` invalidates the cursor. A null `next_cursor` means the end.
- `partial_results: true` means part of the catalogue was not searched for that page. Follow the cursor or rerun the query later. An empty partial page is not evidence that nothing exists.

## list_publications, list_topics, list_publication_works

- `list_topics` lists the subject tags (IAB tier 1) and how many outlets carry each, plus how many are untagged.
- `list_publications` accepts `topics` (a list of tag slugs), `limit` and `offset`. Each entry shows the outlet's domains, topics and how far back its coverage goes. Use it to find candidate outlets for a sector or region, then search inside them with `publication`.
- `list_publication_works` lists an outlet's article URLs, optionally by date range and `page_kind` (`article`, `section_index`, `homepage` and others). Use `page_kind: article` to skip landing pages.

## get_content_details

Free. Returns the item's metadata (title, outlet URL, price, dates, filing block), whether it has already been bought, and the balance or daily remaining amount. It does not return article text. Use it to confirm what an item is before buying.

## get_content (the payment step)

- It takes two calls. The first returns a payment request with a `nonce` and the price. Nothing is charged.
- The second call repeats the request with `_meta: {"x402/payment": {"scheme": "ledewire-wallet", "payload": {"nonce": "<nonce>"}}}` and returns the item, with `content_body` (markdown), `license` and a receipt.
- Filings go through the same two calls at 0¢.
- Every retrieval is charged, even for something bought before. A failed retrieval is not charged. Retry once, then move on and say so.
- Never run retrievals at the same time. Check that the body is about the right company.
- `license.type` shows the terms: full use, partial use, or public domain for filings. Partial-use items may be summarised and quoted briefly but not kept or passed on in full.

## get_wallet_balance

Returns the balance in cents. For a company account, the balance is null and `remaining_cents` shows what is left of today's cap.
