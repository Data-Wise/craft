# Agent Skills Plugin Cheat Sheet

Run `claude plugin install agent-skills@addy-agent-skills`, then dispatch
one of its five review agents by name when you need a focused specialist
review.

## What it does

Supplies five specialist review agents for the `Agent` tool: `code-reviewer`
(correctness/readability/architecture/security/performance),
`security-auditor` (vulnerability + threat modeling), `test-engineer`
(test strategy/coverage), `web-performance-auditor` (Core Web Vitals), and
`accessibility-auditor` (WCAG compliance).

## Setup

```bash
claude plugin install agent-skills@addy-agent-skills
```

No further config — the review agents become available to the `Agent` tool
immediately.

## Gotchas

1. **Pick the agent by task, not by habit.** `code-reviewer` is the
   generalist; reach for `security-auditor` or `web-performance-auditor`
   specifically when the review needs that lens — a generic review can
   miss what a focused one catches.
2. **All five have full tool access.** They can read, write, and run
   commands — scope the dispatch prompt carefully if you only want a
   read-only review.
3. **Not a substitute for Claude Code's built-in `/code-review`.** This
   plugin's agents are an independent, complementary set; pick by which
   framing fits.
