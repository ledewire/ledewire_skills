# Structure, conventions and open decisions

## The shape

One repository, one plugin (`ledewire`), a flat `skills/` folder. Skills are grouped by function through their names, not through subfolders.

| Prefix | Meaning | Skills today |
|---|---|---|
| `ledewire-` | Applies to every user | `ledewire-start`, `ledewire-playbook`, `ledewire-research-brief`, `ledewire-coverage-review`, `ledewire-report-format` |
| `finance-` | Finance and research desks | `finance-analyst-report`, `finance-thesis-test`, `finance-earnings-research` |
| `journalism-` | Writers and editors | `journalism-fact-check` |
| `brand-` | Brand and market research | none yet |

### Who each skill serves

| User | Skills that fit |
|---|---|
| Finance analyst | analyst report, thesis test, earnings research, plus research brief and coverage review |
| Journalist or editor | research brief, coverage review, fact check |
| Academic or policy researcher | research brief, coverage review (with date ranges, coverage start dates and citation styles). Scholarly literature is outside the catalogue: the skills point to Google Scholar, JSTOR or a library. Full-corpus needs go to bulk licensing |
| Anyone else | research brief, which `ledewire-start` offers when nothing else fits |

The `ledewire-` skills are the shared base. Every function skill points to `ledewire-playbook` for how to search, spend and cite, so those rules live in one place.

### The research method

Every function skill follows the same order, set out in `ledewire-playbook`:

1. **Ground first, for free.** Read the primary record: filings for a company (0¢ in the catalogue), or the bill, docket, release or study for other topics. Pull out the claims, names, places and terms of art.
2. **Research the normal way and write down the open questions.** Paid sources answer named questions.
3. **Search the catalogue wide, then narrow.** One call at a time. Sweep by angle, including queries without the subject's name, then search inside the publications that keep turning up. Search the footprint when the question turns on places. Page while pages still produce.
4. **Look before you buy, and buy in stages** after a yes.
5. **Prove what the catalogue added.** Every finding presented as new gets a checkable reason and a free-web check. Count origins, not outlets.

A function skill adds only what is specific to its job: what the primary record is, what the footprint looks like, and the shape of the output. Keep skills to the method. Prices, outlet lists, ticker examples and win rates go stale and stay out.

### Why one plugin

- One install gives a user the connector and every skill. That matters most for non-technical users.
- Plugins cannot share files with each other in Claude chat, so a shared base would have to be copied into each plugin and kept in sync.
- Each skill's description is loaded into every conversation, so too many skills crowd each other. Split into a second plugin when a function adds more than about five skills, or when users in one function are annoyed by another's skills.

Because the repo is a marketplace, the split costs nothing: add `plugins/<new-name>/` and an entry in `.claude-plugin/marketplace.json` and `.cursor-plugin/marketplace.json`.

## Rules for every skill

1. **One job.** If the description needs the word "and" between two jobs, make two skills.
2. **The description is the trigger.** Write the situations a user is in and the words they would use, then say when not to use the skill and which skill to use instead. Under 1,024 characters, no angle brackets.
3. **Short.** Aim for 70 lines. The limit is 500. Move long reference material into a `reference/` folder inside the skill and name it in the text, as `ledewire-playbook` and `ledewire-report-format` do.
4. **Approval before spending.** Show a priced list and a total, then wait for a yes. Agree a per-session budget with the user, track spend, and respect the account daily cap. Stop and ask when the next purchase would exceed either.
5. **Cite and be honest about coverage.** Say what was searched and found. Never "nothing exists".
6. **End with a spend line.**
7. **Plain words.** No sales language.
8. **No terms of service in skills.** Funding, refund and licence terms live in LedeWire's terms of service. Skills point there and never restate them.
9. **Opt-in only.** A function skill runs only when the user names LedeWire, asks for paid or licensed sources, or the project instructions say to use LedeWire. An ordinary research question gets an ordinary answer. Write descriptions that say so, and keep a "should not trigger" test for the same question with no signal.
10. **OAuth, not an API key.** Users sign in with OAuth in the browser. The MCP client opens the sign-in link. Do not tell them an API key is required. Check the session before `register`, and never call `register` when the user is already signed in.
11. **No secrets.** Never copy, print, or store tokens, API keys, passwords, or other credentials.
12. **Price, then one payment retry.** At the x402 step, `get_content` without `_meta` returns a nonce and a price. State the price before paying. Retry a 402 at most once, with `_meta["x402/payment"]` set to `{scheme: "ledewire-wallet", payload: {nonce}}`.
13. **Fund only with a yes.** Call `fund_wallet` only after the user explicitly agrees to add a stated amount.

## Add a skill

1. Copy `docs/templates/SKILL.template.md` to `plugins/ledewire/skills/<prefix>-<job>/SKILL.md`. The folder name must equal `name:` in the file.
2. Write it. Run it on three real requests and fix what is vague.
3. Write `docs/tests/<skill-name>.md` with about seven queries that should trigger it, five that should not, and the behaviour checks. Run each query in a fresh chat with the plugin installed. Target 90% correct. When a query fires the wrong skill, fix the descriptions, not the query.
4. Run `claude plugin validate ./plugins/ledewire` and `claude plugin validate .`
5. Raise `version` in both `plugins/ledewire/.claude-plugin/plugin.json` and `plugins/ledewire/.cursor-plugin/plugin.json`.
6. Open a pull request.

Re-run the tests whenever any skill's description changes, because descriptions compete with each other.

## Roadmap

| Skill | Status | Notes |
|---|---|---|
| `ledewire-start` | Draft | |
| `ledewire-playbook` | Draft | Written to be platform-neutral, so its body can be pasted into other AI tools as instructions |
| `finance-analyst-report` | Draft | |
| `finance-thesis-test` | Draft | |
| `finance-earnings-research` | Draft | Adapted from the earnings work in another project (filings, calls, footprint press). The value-testing method from that work (base report against catalogue-augmented report, blinded, scored after the print) is kept out: it suits design partners, not new users |
| `ledewire-research-brief` | Draft | The general research job for any user and topic |
| `ledewire-coverage-review` | Draft | Was `journalism-prior-coverage`. Widened to researchers and communications teams |
| `journalism-fact-check` | Draft | |
| `ledewire-report-format` | Draft | Shared file format (PDF and Word) the research skills deliver through. Has a build script, fonts and a JSON schema, so it is the one skill with files beyond `SKILL.md`. No trigger test: it runs when another skill hands off to it |
| `morning-briefing` | Being built | In another chat in the same project. Port the finished version in. Cross-function, so no prefix |
| `brand-...` | Later | Use case from a beta user who values feedback from consumer forums. Write it when ready |

## Decided

- **License:** MIT. The plugin and the repo each carry a `LICENSE` file, and `plugin.json` sets `license`.
- **Buyer sign-in:** buyers sign in with OAuth in the browser. The client opens the link. An API key is not required. `ledewire-start` step 3 follows this.
- **Funding terms:** kept out of the skills, as rule 8 says.
- **Research method:** free primary record first, paid sources only for named open questions, and every claimed catalogue win checked against free web. See "The research method" above.
- **Disclaimer:** the finance skills end reports with "Research support, not investment advice."
- **Report format:** the research skills deliver a branded PDF and Word file built by `ledewire-report-format`, with a short summary in chat. The layout follows a situation-update report: bottom line first, sourced figures, numbered sections, a "where sources disagree" block and a licence and verification table. Brand: Playfair Display, Source Sans 3, IBM Plex Mono (SIL Open Font License, bundled) and the install page's warm palette. The report mark is a text wordmark. The plugin logo is `assets/logo.svg`. Word uses Georgia and Calibri because the brand fonts cannot be embedded reliably.
- **Opt-in triggering:** function skills fire only on an explicit LedeWire signal or a project-instructions line (rule 9). Per-project plugin scoping and manual-only skills were considered and not used. Neither is confirmed to work in claude.ai.

## Open

1. **Public repo.** The directory needs the repository public before a listing goes live, and organization sync of a repo needs it private. Customer organizations get the plugin through the directory, not by syncing this repo. With MIT, anyone can copy what is in here, so keep nothing in it that must stay private.
2. **Repo and marketplace names.** The repo is `ledewire/ledewire_skills`; the marketplace inside it is named `ledewire-skills`, so installs use `ledewire@ledewire-skills`. Both are hard to change after release.
3. **Plugin name.** `ledewire` is permanent once released.
4. **Copyright line.** The license says "Copyright (c) 2026 LedeWire". Change it to the legal entity name if that differs.

## Known limitations

- Catalogue search, filing lookup, and pre-purchase details follow the tool notes in `plugins/ledewire/skills/ledewire-playbook/reference/tools.md`. Check a new skill once on a small balance before using it for a large job.
- The trigger tests in `docs/tests/` check which skill loads. They do not judge the quality of the research.
- Source packs keep cleaned text for full-use items and a summary plus short excerpts for partial-use items, and they ship for personal use only. Report evidence cites source IDs. What may be stored or attached is set by each item's licence. The skills point to that licence and to LedeWire's terms of service, and they do not restate the terms.
