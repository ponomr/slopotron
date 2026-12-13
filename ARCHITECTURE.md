# Slopotron

```mermaid
flowchart LR
  Plugin[Plugin manifest] --> Skill
  Command -->|name and arguments| Skill
  README --> Command
  README --> Skill
  README --> Assets
  Tests --> Plugin
  Tests --> README
  Tests --> Command
  Tests --> Skill
```

## Ownership

| Module | Responsibility | Depends on |
|---|---|---|
| .claude-plugin/plugin.json | Plugin identity and discovery | .claude/skills directory |
| .claude-plugin/icon.png | Plugin branding | None |
| .claude/commands/slopotron.md | Slash command, Detect selection and argument forwarding | Skill name and host substitution |
| .claude/skills/slopotron/SKILL.md | Editing rules, flags, seven checks and Fix output | Host language model |
| README.md | Installation, examples and usage | Command, skill, LICENSE and three JPEG previews in assets |
| tests/test_package.py | Offline contract checks | Python standard library and tracked text |
| docs/research/2026-09-05 | Research overview, audit, implementation notes, research log and sources | Historical documents |
| docs/research/2026-09-29-humanizer-ru-ru-text.md | Comparative research | Historical sources |
| docs/research/issue-draft-antithesis-counting.md | Issue draft | Historical examples |

The skill is self-contained. The command is the host entry point and passes
arguments directly. No layer bypass, executable dependency cycle or redundant
single-caller wrapper was found. Research citations are outside runtime loading.

## Priorities

Non-merge touches through e488ff9 come from
`git log --no-merges --format= --name-only`. Rank ties by impact on installation
and invocation. The fork has no existing automated tests.

1. README (23) duplicates copy commands. Only the project path shows cloning.
2. README and skill (14) differ on a Detect example.
3. README relies on relative images and links without checking packaged files.
4. The report template and seven criteria can drift from the usage guide.
5. The manifest (5), skill and slash command repeat the discovery name.

## Evidence

Run `python3 -B -m unittest discover -s tests -v`. All five checks passed
against the original files. These are static checks of the instructions.
They do not measure language model output quality. Count tracked text files
including final unterminated lines. The largest is the skill. Only the test
module imports code, all from the standard library.

| Change | Tests | Largest | Above 500 | Cycles |
|---|---:|---:|---:|---:|
| e488ff9 | 0 | 490 | 0 | 0 |
| Check plugin discovery and command forwarding | 1 | 490 | 0 | 0 |
| Align the Detect example with the skill | 2 | 490 | 0 | 0 |
| Document and check the seven-point report | 3 | 490 | 0 | 0 |
| Check local guide images and links | 4 | 490 | 0 | 0 |
| Share installation steps across project and user scopes | 5 | 490 | 0 | 0 |

## Review against e488ff9

The manifest, command and skill are byte-identical. The diff covers the README,
offline checks and this report. With the checkout staged locally, both installation
variants copied identical skill and command bytes on first and repeat runs in
temporary directories. No installed agent or upstream repository was changed.
