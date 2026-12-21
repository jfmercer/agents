# What can Codex, Claude Code and Pi share on macOS?

Share a directory per skill with a lowercase hyphenated name, a matching
`name`, a `description`, Markdown instructions in `SKILL.md` and relative
references to supporting files. Use one reviewed Git revision for the files.
Keep agent definitions, invocation syntax and permissions specific to each
host. A step asking the model to consult another skill is guidance. The
three hosts document no common mechanism that guarantees the second skill
runs or inherits a particular tool policy.
[Agent Skills specification](https://agentskills.io/specification) ·
[Codex skills][cs] · [Claude Code skills][as] · [Pi skills][ps]

## Discovery and precedence

| Host | Personal and project locations | Selection and conflicts |
| --- | --- | --- |
| [Codex][cs] | `~/.agents/skills/` and each `.agents/skills/` from the working directory through the repo root | Mention `$name` or let Codex select. Same-name copies can both appear. |
| [Claude Code][as] | `~/.claude/skills/` and `.claude/skills/`. Nested skills can load as Claude works in a subtree. | Invoke `/name` or let Claude select. Enterprise beats personal, which beats project. Root and nested project copies can both load. |
| [Pi][ps] | Supports the same personal and ancestor `.agents/skills/` paths as Codex in a Git checkout. | Use `/skill:name` to force loading. Automatic selection can miss. First discovered wins with a warning. |

For a shared checkout, expose one copy under `.agents/skills/` and the same
revision under `.claude/skills/`. Avoid duplicate names across scopes. A
project copy cannot reliably override a personal install across hosts.

## Composition and controls

- [Codex agents](https://developers.openai.com/codex/subagents/) use TOML in
  `~/.codex/agents/` or `.codex/agents/`. They inherit parent permissions and
  MCP servers. An agent can disable supported features such as the shell.
  Setting its own sandbox mode has no effect. [Explicit-only invocation][cs]
  changes selection, leaving tool permissions intact.
- [Claude Code skills][as] can run in a fork with a named agent.
  `allowed-tools` preapproves calls where permitted. Omitted tools can still
  be requested. `disallowed-tools` blocks calls for the remainder of the
  invoking turn or inside the fork. [Markdown agents](https://code.claude.com/docs/en/sub-agents)
  in `.claude/agents/` outrank personal ones in `~/.claude/agents/`. Their
  `skills` field preloads instructions and `tools` and `disallowedTools`
  constrain the available tool set.
- [Pi core](https://github.com/badlogic/pi-mono/tree/main/packages/coding-agent)
  leaves subagents to extensions. [Pi ignores skill `allowed-tools`][ps].
  [CLI `--tools`](https://github.com/badlogic/pi-mono/blob/main/packages/coding-agent/docs/cli.md)
  selects tools declared to the model. Check MCP exposure separately since
  code mode can still reach undeclared MCP tools.

## Trust and updates

- [Codex configuration](https://developers.openai.com/codex/config-basic/)
  skips untrusted project `.codex/` layers. That alone gives no guarantee
  about `.agents/skills/`. The [GitHub installer](https://github.com/openai/skills/blob/main/skills/.system/skill-installer/scripts/install-skill-from-github.py)
  accepts a source ref at install time. Record the resolved commit separately.
- [Claude Code](https://code.claude.com/docs/en/security) prompts for workspace
  trust in interactive sessions. For Git-backed plugins, the
  [marketplace entry](https://code.claude.com/docs/en/plugin-marketplaces)
  can pin a SHA. Direct skill folders follow the files on disk.
- [Pi packages](https://github.com/badlogic/pi-mono/blob/main/packages/coding-agent/docs/packages.md)
  install personally by default. `--local` records a project declaration
  loaded after trust. Exact npm versions and Git commits stay pinned during
  updates. Review extension code as well as skill scripts before trusting.

These are documented behaviors. No macOS runtime tests were performed.
Verify untrusted checkout discovery, Pi's collision winner for the intended
directory layout and any symlink-based installation on the target releases
before relying on them.

[cs]: https://developers.openai.com/codex/skills/
[as]: https://code.claude.com/docs/en/skills
[ps]: https://github.com/badlogic/pi-mono/blob/main/packages/coding-agent/docs/skills.md
