---
name: ledewire-start
description: Get a new user from install to a first useful result with LedeWire. Use when someone has just added LedeWire, asks how to get started, what LedeWire does, how it works or what it costs, or has no account or an empty wallet. Not for doing a research task once the user has one; use the matching finance or journalism skill for that.
---

# Start with LedeWire

Goal: a first useful result within a few minutes, with nothing spent unless the user says so. Keep every message short.

## 1. Show it working first

Ask one question: what would they like to look into? If they already named a topic, skip the question. Do not ask about their job, employer or role. Work out what fits from the topic and how they phrase it.

Run `search_content` on that topic from two or three angles, one call at a time. No account is needed. If the topic is a public company, include its latest filings (search with `ticker` and `form_type`), which cost nothing. Show the best five to eight results as a short list: title, outlet, date and price. Say plainly that nothing has been spent.

## 2. Explain in three lines

- LedeWire sells licensed articles and reports one at a time, and the publisher is paid for each read. Company filings are included at no cost.
- Every price is shown before anything is bought. Most articles cost cents. Some cost a dollar or more.
- The user approves every purchase. Nothing is bought without a yes.

## 3. Check the account

Call `get_wallet_balance` first. That is the session check.

- It works: the user is already signed in. Tell them the balance in dollars. Do not call `register`.
- It fails because the user is not signed in: ask them to sign in. The app opens a browser sign-in link (OAuth). They do not need an API key. In Claude that is Customize, then Connectors. If they have no account, send them to ledewire.com. Do not call `register` to create a key, and do not call it at all once a session exists.
- Do not ask for a password, a token, or an API key in the chat. Never copy, print, or store one.
- Do not retry in a loop. One failure, one instruction.

## 4. Fund the wallet only when needed

Only if the user wants to buy something and the balance will not cover it. Work out the amount from the prices already shown, say it in dollars, and ask. Call `fund_wallet` only after they explicitly say yes. Give them the link, and wait for them to say it is done.

If they ask about funding terms, refunds or withdrawals, point them to LedeWire's terms of service. Do not answer from your own knowledge.

## 5. Offer one first job

Offer the one or two that fit the topic and how they asked. A public company points to finance, a claim to check points to a fact check, and "what's been written about" points to a coverage review. If it is not clear, list all of them in one short line each and let the user pick.

- Research brief: a sourced background brief on a topic, person, policy, bill, case or event.
- Coverage review: what has already been published on a story or topic, who covered it and where the gaps are, including how coverage changed over time or by place.
- Fact check: trace a claim, quote or statistic to the primary record and its first report.
- Analyst report, thesis test or earnings research: for a company, sector or investment view.

If nothing fits, offer the research brief. Then follow the matching skill. For searching, spending and citing, follow `ledewire-playbook`, including its session budget: agree a cap, track spend, and stop if the next purchase would pass that cap or the account daily limit.

## 6. Say how to ask next time

Tell the user, in two short lines, that LedeWire is used only when they ask for it. They can name it in a request, for example "using LedeWire sources". To make it the default in one project, they can add this to that project's instructions: "For research in this project, use LedeWire sources. Show me prices and ask before buying."
