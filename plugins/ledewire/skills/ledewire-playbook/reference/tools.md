# LedeWire tool notes

Facts about the tools that the playbook relies on. Go by the tool descriptions if they disagree with this file on parameters, because the tools change. The sign-in, payment, budget and credential rules here still hold when a tool description mentions an API key or `register`.

## Sign-in

Users authenticate with OAuth in the browser. The MCP client opens the sign-in link. They do not need an API key, and you do not ask them to create or paste one.

Check the session before any account call. `get_wallet_balance` succeeding means the user is already signed in. If it fails because they are not signed in, ask them to use the sign-in link the client opens. One failure, one instruction. Do not loop.

## Credentials

Never copy, print, or store tokens, API keys, passwords, payment nonces, or other credentials. Do not put them in the chat, in files, in reports, or in memory. A nonce is used once, inside the payment call, and then dropped.

## register

`register` creates an account and returns an API key secret once. Do not call it when the user is already signed in. Check the session first, as above. This plugin's users sign in with OAuth and do not need that key, so do not call `register` to obtain one. If a secret is ever returned, do not copy, print, or store it.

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

Free. Returns the item's metadata (title, outlet URL, price, dates, filing block), whether it has already been bought, and the balance or daily remaining amount. It does not return article text. Use it to confirm what an item is before buying, and to read the daily cap before you pay.

## Session budget and daily cap

Agree a per-session budget with the user before the first purchase, and keep a running total of what this session has spent. Also respect the account daily cap. For a company account, `get_wallet_balance` returns a null balance and `remaining_cents` (today's cap minus today's spend). `get_content_details` reports the balance or the daily amount left. If the next purchase would pass the session budget, the daily cap, or the wallet balance, stop and ask. Do not pay and do not call `fund_wallet` until the user says yes.

## get_content (the payment step)

- Call `get_content` with the content id and no `_meta`. The response is a payment challenge (HTTP 402): a `nonce` and the price. Nothing is charged on this call.
- Read the price and state it to the user before you pay, in the form they would say it: 4 is 4¢, 110 is $1.10. Pay only if this item is on a list they approved and it fits the session budget and the daily cap.
- Pay with one retry only. Repeat the same request with `_meta["x402/payment"]` set to `{"scheme": "ledewire-wallet", "payload": {"nonce": "<nonce>"}}`.
- If that retry is also a 402, stop. Do not send another payment. Tell the user this purchase did not go through.
- A failed retrieval is not charged. For a failure that is not a 402, retry once, then move on and say so.
- Filings go through the same two calls at 0¢. State that price too.
- Every retrieval is charged, even for something bought before.
- Never run retrievals at the same time. Check that the body is about the right company.
- `license.type` shows the terms: full use, partial use, or public domain for filings. Partial-use items may be summarised and quoted briefly but not kept or passed on in full.

## fund_wallet

Returns a link to add funds. Call it only after the user explicitly agrees to add a stated amount. Do not call it only because the balance is short. Give them the link, and wait until they say it is done.

## get_wallet_balance

Returns the balance in cents. For a company account, the balance is null and `remaining_cents` shows what is left of today's cap. Use that figure as the daily cap in the budget rule.
