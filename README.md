# ledewire-skills

Skills and the LedeWire connector, packaged as one plugin: `ledewire`. The same plugin loads in Claude and in Cursor.

The repository is a plugin marketplace, so more plugins can be added later without moving files.

## Install

You sign in with OAuth in the browser. The MCP client opens the sign-in link. You do not need an API key.

The server is streamable HTTP at `https://api.ledewire.com/v1/mcp`.

### Claude

- **Claude directory:** search for LedeWire under Customize, then Plugins, then Discover, and click Add. Available once the listing is approved.
- **From this repo, in Claude:** Customize, Plugins, Add, Add marketplace, then enter `ledewire/ledewire_skills`.

In a terminal:

```bash
claude plugin marketplace add ledewire/ledewire_skills
claude plugin install ledewire@ledewire-skills
```

Or inside a Claude Code session, type the same steps as slash commands:

```
/plugin marketplace add ledewire/ledewire_skills
/plugin install ledewire@ledewire-skills
```

Plugins need a paid Claude plan. The connector on its own works on free plans.

### Cursor

Add this repository as a marketplace (`https://github.com/ledewire/ledewire_skills`) and install the `ledewire` plugin. Its `mcp.json` points at the server above. Then connect. Cursor opens the browser sign-in.

To add the server on its own, put this in `.cursor/mcp.json` in a project, or in `~/.cursor/mcp.json` for every project:

```json
{
  "mcpServers": {
    "ledewire": {
      "url": "https://api.ledewire.com/v1/mcp"
    }
  }
}
```

Open Customize, find LedeWire, and connect. Do not add an API key or an Authorization header.

### Grok Bot

Add a custom connector with the server URL `https://api.ledewire.com/v1/mcp`. Then authenticate with OAuth when the sign-in link opens. You do not need an API key.

## Layout

```
.cursor-plugin/marketplace.json     Cursor catalogue
.claude-plugin/marketplace.json     Claude catalogue
assets/logo.svg                     logo referenced by the manifests
plugins/ledewire/                   the plugin people install
  .cursor-plugin/plugin.json        Cursor name, version, logo
  .claude-plugin/plugin.json        Claude name, version, description
  mcp.json                          Cursor: streamable HTTP, OAuth
  .mcp.json                         Claude: same server
  assets/logo.svg                   same logo, so the plugin path resolves
  skills/                           one folder per skill
docs/STRUCTURE.md                   conventions, roadmap and open decisions
docs/templates/SKILL.template.md    copy this to start a new skill
docs/tests/                         trigger tests and behaviour checks, one file per skill
```

Read `docs/STRUCTURE.md` before adding or changing a skill.
