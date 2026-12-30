# Tutorial: dist:homebrew — Homebrew Distribution Automation

By the end of this tutorial you will have:

- Updated a Homebrew formula to a new version
- Audited the formula for correctness
- Viewed tap dependencies

**Prerequisites:** craft installed, `brew` on PATH, a Homebrew formula in a tap repository.

---

## Step 1: Update a Formula to a New Version

```
/craft:dist:homebrew formula --version 2.41.0
```

Detects the project type, computes the SHA256 of the release tarball, and writes the formula. For a Python project:

```
✓ Detected: Python project (pyproject.toml)
✓ Found version: 2.41.0 (from git tag)
✓ Calculated SHA256: abc123...
✓ Generated: Formula/myapp.rb

Formula saved to: ./Formula/myapp.rb
```

---

## Step 2: Audit the Formula

```
/craft:dist:homebrew audit
```

Validates the formula with `brew audit` and fixes the issues it can fix safely. Add `--strict` for extra checks, or `--check-only` to report issues without fixing them.

---

## Step 3: View Dependencies

```
/craft:dist:homebrew deps
```

Shows the formula dependency graph. Add `--system` for the system dependency matrix.

---

## Step 4: Common Commands

```
/craft:dist:homebrew formula --version X.Y.Z   # Write version + SHA256
/craft:dist:homebrew audit                     # Validate formula
/craft:dist:homebrew deps                      # Show dependencies
brew install data-wise/tap/craft               # Local test install
brew test data-wise/tap/craft                  # Run formula test block
```

---

## Step 5: Specify a Different Tap

```
/craft:dist:homebrew formula --tap my-org/homebrew-tools --version 1.2.0
```

---

## What's Next

- Use `/craft:dist:homebrew formula` when you update a formula by hand; `/release` does it for you at Step 10
- After updating, run `brew install data-wise/tap/craft` to verify locally
- See [release pipeline tutorial](TUTORIAL-release-pipeline.md) for the full release flow
