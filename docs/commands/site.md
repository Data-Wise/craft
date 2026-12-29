# Site Management Commands

> **TL;DR** (30 seconds)
>
> - **What:** One craft command, `/craft:site:deploy`, publishes your documentation site to GitHub Pages
> - **Why:** Build and publish in one step
> - **How:** Run `/craft:site:deploy --dry-run` to preview, then `/craft:site:deploy`
> - **Next:** Install the folio plugin to create, build, and check sites

Craft keeps only the deploy step. All other site work moved to the [folio plugin](../MIGRATION-v4.md).

## When to Use What

| Scenario | Use |
|----------|-----|
| Push the site to GitHub Pages | `/craft:site:deploy` |
| Preview the deployment first | `/craft:site:deploy --dry-run` |
| Build, preview, or check a site | Ask folio: "build the site", "check site health" (`site-lifecycle` skill) |
| Create or change a documentation site | `/folio:docs:site`, `/folio:docs:website` |

---

## Craft Command

### /craft:site:deploy

Deploy the documentation site to GitHub Pages. The deploy step depends on the site type:

| Framework | Deploy step |
|-----------|-------------|
| Quarto | `quarto publish gh-pages` |
| pkgdown | Commit and push the built `docs/` folder |
| MkDocs | `mkdocs gh-deploy` |

```bash
/craft:site:deploy             # Deploy
/craft:site:deploy --dry-run   # Preview without deploying (alias: -n)
```

See [the command page](site/deploy.md).

## Site Work in folio

Install the folio plugin:

```bash
claude plugin marketplace add Data-Wise/claude-plugins
claude plugin install folio@data-wise
```
