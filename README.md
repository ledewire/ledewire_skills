# ledewire-skills

Skills and the LedeWire connector for Claude, packaged as one plugin: `ledewire`.

The repository is a plugin marketplace, so more plugins can be added later without moving files.

## Install

Pick the route that fits.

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

Plugins need a paid Claude plan. The connector on its own works on free plans: `https://api.ledewire.com/v1/mcp`.

## Layout

```
.claude-plugin/marketplace.json     the catalogue: lists the plugins in this repo
plugins/ledewire/                   the plugin people install
  .claude-plugin/plugin.json        name, version, description
  .mcp.json                         points at the LedeWire server
  skills/                           one folder per skill
docs/STRUCTURE.md                   conventions, roadmap and open decisions
docs/templates/SKILL.template.md    copy this to start a new skill
docs/tests/                         trigger tests and behaviour checks, one file per skill
```

Read `docs/STRUCTURE.md` before adding or changing a skill.
