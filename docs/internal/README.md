# Internal Conventions

Documented conventions for Craft contributors and Claude sessions.

These capture patterns that are implicit in the codebase — the "how we do things here" that new contributors (human or AI) need to know but won't find in external docs.

## Documents

| File | Covers |
|------|--------|
| [CLAUDE-MD-CONVENTIONS.md](CLAUDE-MD-CONVENTIONS.md) | CLAUDE.md authoring rules, anti-patterns, pointer format, section priorities |
| [TEST-CONVENTIONS.md](TEST-CONVENTIONS.md) | `_check_*` + `test_*` wrapper pattern, CheckResult contract, pytest rules |
| [PYTHON-CONVENTIONS.md](PYTHON-CONVENTIONS.md) | Dataclass style, walrus operator chains, import patterns, naming |
| [COMMAND-SPEC-CONVENTIONS.md](COMMAND-SPEC-CONVENTIONS.md) | Command frontmatter, spec file format, script/skill/agent naming |
| [GROUNDING-craft.md](https://github.com/Data-Wise/craft/blob/main/docs/internal/GROUNDING-craft.md) | Paste-at-session-start prompt — branch workflow, .STATUS/specs convention, verification scripts, sandbox git quirks, response-format preferences |
| [TOKEN-EFFICIENCY-craft.md](TOKEN-EFFICIENCY-craft.md) | What changed on `feature/token-usage-reduction` and why — thin-command/fat-skill pattern (ADR-002 generalized), model routing, measured before/after line counts |
| [HOOKS-TOKEN-AUDIT-2026-07-01.md](https://github.com/Data-Wise/craft/blob/main/docs/internal/HOOKS-TOKEN-AUDIT-2026-07-01.md) | Per-turn token cost of always-on hooks — craft hooks = 0 stdout on happy path; the real cost is a global `prompt-optimizer.sh` (+ latent JSON-contract bug) |
| [TUTORIAL-orchestration-and-skill-eval-loop.md](https://github.com/Data-Wise/craft/blob/main/docs/internal/TUTORIAL-orchestration-and-skill-eval-loop.md) | External-perspective review (Cowork origin) of the skill-eval loop + a full `/craft:orch` execution-mode comparison (fanout · `--swarm` · `--engine=workflow` · `--dispatch`) with a token-cost model and an inconclusive empirical measurement — carries 3 concrete `orchestrate` improvement hooks |

## What's NOT here

These topics are already documented elsewhere:

- **Branch workflow** — CLAUDE.md (project root) + CONTRIBUTING.md (project root)
- **Commit format** — CONTRIBUTING.md (project root)
- **PR process** — CONTRIBUTING.md (project root)
- **Test wrapper pattern (full guide)** — [docs/guide/test-wrapper-pattern.md](../guide/test-wrapper-pattern.md)
