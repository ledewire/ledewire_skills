# LedeWire

Research with licensed sources you can cite. This plugin connects an AI app to LedeWire's catalogue of licensed articles, reports and SEC filings, and adds skills that turn a question into finished work, with the price of every source shown before you spend anything.

## What you get

- **Start:** a short guided first run. It shows real search results before you sign up or pay for anything.
- **Playbook:** the research method. The app reads the primary record first (company filings are free), searches wide, buys only what answers an open question, and shows you which findings the catalogue actually added.
- **Finance:** an analyst report on a company, sector or theme; a thesis test that looks for evidence against your view as hard as for it; and earnings research that finds what a company's filings and calls leave out.
- **Research brief:** a sourced background brief on any topic, person, policy, bill, court case or event. The general job for anyone.
- **Coverage review:** what has already been published on a story or topic, who covered it, and where the gaps are. For journalists checking an angle and researchers studying coverage over time or by place.
- **Journalism:** a fact check that traces a claim, quote or statistic to the primary record and its first report.
- **Report format:** the research skills hand you a branded PDF and Word file. It opens with the answer, sources every figure, shows where sources disagree, and lists the licence terms for each item.

## Install

You sign in with OAuth in the browser. The client opens the sign-in link. You do not need an API key. The server is streamable HTTP at `https://api.ledewire.com/v1/mcp`.

**Claude.** Open Customize, then Plugins, then Discover, and add LedeWire. Until the directory listing is approved, add it by hand: Customize, Plugins, Add, Add marketplace, then enter `ledewire/ledewire_skills`.

In a terminal:

```bash
claude plugin marketplace add ledewire/ledewire_skills
claude plugin install ledewire@ledewire-skills
```

Or type them inside a Claude Code session as `/plugin marketplace add ledewire/ledewire_skills` and `/plugin install ledewire@ledewire-skills`.

**Cursor.** Install this plugin from the `ledewire/ledewire_skills` marketplace, or add the server yourself:

```json
{
  "mcpServers": {
    "ledewire": {
      "url": "https://api.ledewire.com/v1/mcp"
    }
  }
}
```

Put that in `.cursor/mcp.json` (one project) or `~/.cursor/mcp.json` (every project), then connect. Cursor opens the browser sign-in. Do not put an API key in the file.

**Grok Bot.** Add a custom connector with `https://api.ledewire.com/v1/mcp`, then authenticate with OAuth.

## Use it

After you install the plugin, connect LedeWire when asked and sign in. Then say "Get me started with LedeWire", or ask for a job and name LedeWire, for example "Write an analyst report on the memory chip market using LedeWire sources", "Check LedeWire for what has already been written about this story", or "Fact-check this claim with LedeWire."

The skills run only when you ask for LedeWire or paid sources. A normal question gets a normal answer, and nothing is searched or spent.

## Make LedeWire the default for a project

If you want LedeWire used for research in a particular project, add this line to that project's instructions (in Claude Code, to its CLAUDE.md):

> For research in this project, use LedeWire sources. Show me prices and ask before buying.

Projects without that line are not affected.

## Cost

Searching is free, and so are company filings. Each article is priced separately, usually in cents. The app shows you the list and the total and asks for your approval before it buys anything. Agree a budget for the session. It also stops if the next purchase would pass that budget or the account's daily cap.

## Data

The plugin sends your search queries and purchase requests to LedeWire at api.ledewire.com. Purchases are charged to your LedeWire wallet. Sign-in is OAuth in the browser. The plugin itself stores nothing and contains no keys or secrets.

## Scripts

`skills/ledewire-report-format/scripts/build_report.py` needs the packages in `skills/ledewire-report-format/requirements.txt` (`python-docx`, and `playwright` for the PDF). From that skill's folder:

```bash
python3 -m pip install -r requirements.txt
python3 -m playwright install chromium
```

If Chromium is missing, the PDF path falls back to LibreOffice. `build_source_pack.py` and `docs/tests/run_tests.py` use the Python standard library only.
