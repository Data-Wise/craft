#!/usr/bin/env bash
# scripts/verify-surfaces.sh — multi-surface version assertion + report
#
# Asserts ONE version across every surface craft controls and reports each
# surface's status in an ADHD-friendly one-line-per-surface format.
#
# Legs (all compared against plugin.json — the source of truth, or against
# --version when overridden):
#   marketplace.json · git tag vX.Y.Z · tap Formula/<name>.rb · brew-installed
#   · Code-registered (installed_plugins.json) · GitHub release · docs site.
#   brew-installed, Code-registered and cowork are warn-only: they are copies on
#   this Mac that can only be upgraded after the release is out.
#   Desktop/Cowork is info-only (one-time manual `claude plugin marketplace
#   add`, not auto-verifiable).
#
# Behavior (spec D1/D2 + absent-leg decision):
#   present + match    -> ✅ aligned
#   present + mismatch -> ❌ BLOCK (exit 1)   [release surfaces]
#                         ⚠️  warn            [the three warn-only legs]
#   absent/unreadable  -> ⚠️  warn (does NOT block)
#   Desktop/Cowork     -> ℹ️  info (always manual)
#
# --report-only: runs the SAME checks but NEVER exits 1 — prints an
#   ALIGNED/DRIFTED/ABSENT/WARN line per surface and always exits 0. Purely
#   additive: default (no flag) behavior is unchanged.
#
# D1 trigger: only meaningful when .claude-plugin/plugin.json is present; absent
#   -> nothing to verify (exit 0). The release pipeline gates this on the same
#   condition and exposes --skip-surfaces to bypass.
#
# External sources are injectable for testing:
#   SURFACES_GIT_TAG           override the git-tag leg (e.g. v2.37.0)
#   SURFACES_TAP_FORMULA       path to Formula/<name>.rb
#   SURFACES_BREW_VERSION      override `brew list --versions <name>`
#   SURFACES_INSTALLED_PLUGINS path to installed_plugins.json
#   SURFACES_REPO_DIR          repo root holding .claude-plugin/ (default: $PWD)
#   SURFACES_COWORK_STORE      path to a cowork_plugins/ dir (overrides live glob)
#   SURFACES_GH_RELEASE_VERSION override the GitHub-release leg (e.g. 2.37.0)
#   SURFACES_GH_REPO           owner/repo for the GitHub-release leg
#                              (default: Data-Wise/<plugin-name>)
#   SURFACES_DOCS_SITE_VERSION override the docs-site leg (e.g. 2.37.0)
#   SURFACES_DOCS_SITE_URL     docs site URL to poll
#                              (default: https://data-wise.github.io/<plugin-name>/)
#
# Usage:
#   ./scripts/verify-surfaces.sh            # human report (default)
#   ./scripts/verify-surfaces.sh --json     # machine-readable
#   ./scripts/verify-surfaces.sh --aggregator Data-Wise/claude-plugins
#   ./scripts/verify-surfaces.sh --report-only            # never blocks, exit 0
#   ./scripts/verify-surfaces.sh --version v2.58.0 --report-only  # diagnose a past release
#
# Exit codes: 0 = all release legs aligned (or absent/warn), 1 = a release leg
#             mismatched (block), 2 = usage error. --report-only always exits 0.

set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# formatting.sh sits beside this script in scripts/
if [[ -f "$SCRIPT_DIR/formatting.sh" ]]; then
    # shellcheck disable=SC1091
    source "$SCRIPT_DIR/formatting.sh"
    RED="$FMT_RED"; GREEN="$FMT_GREEN"; YELLOW="$FMT_YELLOW"; CYAN="$FMT_CYAN"; NC="$FMT_NC"
else
    RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; CYAN='\033[0;36m'; NC='\033[0m'
fi

# ---------------------------------------------------------------------------
# Argument parsing
# ---------------------------------------------------------------------------
JSON_MODE=false
WRITE_STATUS=false
REPORT_ONLY=false
AGGREGATOR=""
AGGREGATOR_FILE=""
VERSION_OVERRIDE=""

while [[ $# -gt 0 ]]; do
    case "$1" in
        --json) JSON_MODE=true ;;
        --write-status) WRITE_STATUS=true ;;
        --report-only) REPORT_ONLY=true ;;
        --version)
            [[ $# -lt 2 ]] && { echo -e "${RED}Error: --version requires a value (e.g. v2.58.0)${NC}"; exit 2; }
            VERSION_OVERRIDE="$2"; shift ;;
        --aggregator)
            [[ $# -lt 2 ]] && { echo -e "${RED}Error: --aggregator requires owner/repo${NC}"; exit 2; }
            AGGREGATOR="$2"; shift ;;
        --aggregator-file)
            [[ $# -lt 2 ]] && { echo -e "${RED}Error: --aggregator-file requires a path${NC}"; exit 2; }
            AGGREGATOR_FILE="$2"; shift ;;
        --help|-h)
            echo "Usage: $0 [--json] [--write-status] [--report-only] [--version X.Y.Z]"
            echo "          [--aggregator OWNER/REPO] [--aggregator-file PATH]"
            echo ""
            echo "  --json             Machine-readable output"
            echo "  --write-status     Update the surfaces matrix in the repo's .STATUS"
            echo "  --report-only      Never exit 1 on mismatch; print ALIGNED/DRIFTED per surface, always exit 0"
            echo "  --version X.Y.Z    Check surfaces against this version instead of plugin.json's current version"
            echo "  --aggregator       Data-Wise aggregator marketplace for the Desktop add step"
            echo "  --aggregator-file  Aggregator marketplace.json to verify this plugin's entry (D5 leg)"
            exit 0 ;;
        *) echo -e "${RED}Error: Unknown argument '$1'${NC}"; exit 2 ;;
    esac
    shift
done

REPO_DIR="${SURFACES_REPO_DIR:-$PWD}"
PLUGIN_JSON="$REPO_DIR/.claude-plugin/plugin.json"
MARKETPLACE_JSON="$REPO_DIR/.claude-plugin/marketplace.json"

# D1: only runs when plugin.json is present.
if [[ ! -f "$PLUGIN_JSON" ]]; then
    [[ "$JSON_MODE" == true ]] \
        && echo '{ "applicable": false, "reason": "no .claude-plugin/plugin.json" }' \
        || echo -e "${YELLOW}verify-surfaces:${NC} no .claude-plugin/plugin.json — nothing to verify"
    exit 0
fi

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
# json_get <file> <python-expr-on-d> — print value or empty on any failure
json_get() {
    python3 -c "import json,sys
try:
    d=json.load(open(sys.argv[1]))
    print(${2})
except Exception:
    pass" "$1" 2>/dev/null
}

# json_corrupt <file> — exit 0 if the file EXISTS but is not valid JSON. Lets a
# craft-controlled surface that is present-but-unparseable be treated as a hard
# mismatch (block) instead of being silently indistinguishable from "absent".
json_corrupt() {
    [[ -f "$1" ]] || return 1
    python3 -c "import json,sys; json.load(open(sys.argv[1]))" "$1" 2>/dev/null && return 1
    return 0
}

PLUGIN_NAME="$(json_get "$PLUGIN_JSON" "d['name']")"
SOT_VERSION="$(json_get "$PLUGIN_JSON" "d['version']")"

if [[ -z "$SOT_VERSION" ]]; then
    echo -e "${RED}Error: cannot read version from $PLUGIN_JSON${NC}"
    exit 2
fi
[[ -z "$PLUGIN_NAME" ]] && PLUGIN_NAME="plugin"

# --version promotes what was previously only reachable via env-var overrides
# on individual legs to a first-class "check surfaces against THIS version"
# flag — e.g. `--report-only --version v2.58.0` to diagnose a past release
# without touching plugin.json.
if [[ -n "$VERSION_OVERRIDE" ]]; then
    SOT_VERSION="${VERSION_OVERRIDE#v}"
fi

# ---------------------------------------------------------------------------
# Resolve each leg's version. Echo the version, or empty string if the source
# is absent/unreadable. Each resolver is read-only.
# ---------------------------------------------------------------------------
resolve_marketplace() {
    [[ -f "$MARKETPLACE_JSON" ]] || return 0
    json_corrupt "$MARKETPLACE_JSON" && { echo "__CORRUPT__"; return 0; }
    # Prefer the matching plugin entry; fall back to metadata.version.
    json_get "$MARKETPLACE_JSON" "next((p.get('version') for p in d.get('plugins',[]) if p.get('name')=='${PLUGIN_NAME}'), d.get('metadata',{}).get('version',''))"
}

resolve_git_tag() {
    if [[ -n "${SURFACES_GIT_TAG:-}" ]]; then
        echo "${SURFACES_GIT_TAG#v}"; return 0
    fi
    # Report the LATEST release tag, NOT just "does a v${SOT_VERSION} tag exist".
    # The old `tag --list "v${SOT}"` could only ever return the SOT tag or empty,
    # so a tag lagging plugin.json (e.g. plugin bumped, tag not cut) read as
    # "absent → warn" and the leg could never flag drift. Comparing the newest
    # tag to SOT makes a lagging/ahead tag surface as a real mismatch.
    git -C "$REPO_DIR" tag --list 'v[0-9]*' 2>/dev/null | sed 's/^v//' | sort -rV | head -1
}

# count_releases_behind <lagging_version> <current_version> — how many release
# tags separate the two, by position in the sorted-ascending tag list. Prints
# nothing (not "0") if either version has no matching tag — e.g. a repo that
# isn't tagged yet, or a version older than tagging started — so callers can
# tell "no count available" apart from "zero releases behind".
#
# Why this exists: a WARN-only leg (e.g. Cowork) reporting bare "mismatch" is
# easy to let ride silently for a long time — a quantified "10 releases behind"
# is the detail that forces attention. See craft#199's reopen: the Cowork leg
# sat mismatched across ~10 releases before anyone noticed.
count_releases_behind() {
    local lagging="$1" current="$2"
    [[ -z "$lagging" || -z "$current" ]] && return 0
    local tags
    tags="$(git -C "$REPO_DIR" tag --list 'v[0-9]*' 2>/dev/null | sed 's/^v//' | sort -V)"
    [[ -z "$tags" ]] && return 0
    local lagging_idx="" current_idx="" idx=0 t
    while IFS= read -r t; do
        idx=$((idx + 1))
        [[ "$t" == "$lagging" ]] && lagging_idx=$idx
        [[ "$t" == "$current" ]] && current_idx=$idx
    done <<< "$tags"
    [[ -z "$lagging_idx" || -z "$current_idx" ]] && return 0
    local behind=$((current_idx - lagging_idx))
    [[ $behind -gt 0 ]] && echo "$behind"
}

resolve_tap_formula() {
    local formula="${SURFACES_TAP_FORMULA:-}"
    if [[ -z "$formula" ]]; then
        # Best-effort default locations (local checkout / brew tap).
        for cand in \
            "$HOME/projects/dev-tools/homebrew-tap/Formula/${PLUGIN_NAME}.rb" \
            "$(brew --repository 2>/dev/null)/Library/Taps/data-wise/homebrew-tap/Formula/${PLUGIN_NAME}.rb"; do
            [[ -f "$cand" ]] && { formula="$cand"; break; }
        done
    fi
    [[ -f "$formula" ]] || return 0
    # Version lives in the source-tarball url: .../tags/vX.Y.Z.tar.gz
    grep -oE 'tags/v[0-9]+\.[0-9]+\.[0-9]+\.tar\.gz' "$formula" 2>/dev/null \
        | head -1 | grep -oE '[0-9]+\.[0-9]+\.[0-9]+'
}

resolve_brew() {
    # `brew list --versions` reports the Cellar directory name, which carries
    # a trailing `_N` revision suffix whenever the formula was rebuilt without
    # a version bump (e.g. a dependency-only change) -- "4.6.0_1" is still
    # v4.6.0, not a drifted surface. Strip it so the SOT_VERSION comparison in
    # add_leg() compares plugin.json's bare X.Y.Z against the same shape,
    # regardless of how many times this exact version was rebuilt locally.
    if [[ -n "${SURFACES_BREW_VERSION:-}" ]]; then
        echo "${SURFACES_BREW_VERSION%_*}"; return 0
    fi
    command -v brew >/dev/null 2>&1 || return 0
    brew list --formula --versions "$PLUGIN_NAME" 2>/dev/null | awk '{print $2}' | head -1 | sed -E 's/_[0-9]+$//'
}

resolve_code_registered() {
    local store="${SURFACES_INSTALLED_PLUGINS:-$HOME/.claude/plugins/installed_plugins.json}"
    [[ -f "$store" ]] || return 0
    # The plugin can be registered from several marketplaces. Prefer the entry
    # enabled in settings.json, then @data-wise, then the first one listed.
    python3 - "$store" "$PLUGIN_NAME" <<'PYEOF' 2>/dev/null
import json, os, sys
store, pname = sys.argv[1], sys.argv[2]
plugins = json.load(open(store)).get('plugins', {})
found = [(k, e['version']) for k, entries in plugins.items()
         if k.split('@')[0] == pname for e in entries if e.get('version')]
try:
    settings = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(store))), 'settings.json')
    enabled = json.load(open(settings)).get('enabledPlugins', {})
except Exception:
    enabled = {}
found.sort(key=lambda f: (enabled.get(f[0]) is not True, f[0] != pname + '@data-wise'))
if found:
    print(found[0][1])
PYEOF
}

# GitHub release: report the LATEST published release, not just "does a
# release for vX.Y.Z exist". Same rationale as resolve_git_tag above — asking
# only about the SOT tag can never surface a lagging release as a mismatch.
resolve_github_release() {
    if [[ -n "${SURFACES_GH_RELEASE_VERSION:-}" ]]; then
        echo "${SURFACES_GH_RELEASE_VERSION#v}"; return 0
    fi
    command -v gh >/dev/null 2>&1 || return 0
    local repo="${SURFACES_GH_REPO:-Data-Wise/${PLUGIN_NAME}}"
    gh release list --repo "$repo" --limit 1 --json tagName -q '.[0].tagName' 2>/dev/null \
        | sed 's/^v//'
}

# Docs site: reuse the exact live-site version-poll mechanism from
# .github/workflows/docs.yml's "Verify live site matches deployed version"
# step (single-shot here — this is a report tool, not a deploy gate, so no
# retry/timeout loop like the workflow's 30x30s poll).
#
# Anchor to the version BADGE (version-X.Y.Z), not the first bare vX.Y.Z
# string on the page — same fix as docs.yml and the same root cause as
# scripts/pre-release-check.sh's docs/index.md check (PR #308): the page
# accumulates historical "since vX.Y.Z" prose and a versioned site_description
# meta tag that can render before the real version badge in page order.
resolve_docs_site() {
    if [[ -n "${SURFACES_DOCS_SITE_VERSION:-}" ]]; then
        echo "${SURFACES_DOCS_SITE_VERSION#v}"; return 0
    fi
    command -v curl >/dev/null 2>&1 || return 0
    local url="${SURFACES_DOCS_SITE_URL:-https://data-wise.github.io/${PLUGIN_NAME}/}"
    curl -s --max-time 10 "$url" 2>/dev/null | grep -o 'version-[0-9]\+\.[0-9]\+\.[0-9]\+' | head -1 \
        | sed 's/^version-//'
}

# D5: the aggregator marketplace entry is a 5th craft-controlled leg — only
# evaluated when an aggregator source is configured (env or --aggregator-file).
AGG_FILE="${SURFACES_AGGREGATOR_FILE:-$AGGREGATOR_FILE}"
resolve_aggregator() {
    [[ -f "$AGG_FILE" ]] || return 0   # configured-but-missing -> absent (warn)
    json_corrupt "$AGG_FILE" && { echo "__CORRUPT__"; return 0; }
    # Name-match assertion (#67): if the file has plugins but none carry the
    # expected plugin name, emit a sentinel so the leg BLOCKS rather than going
    # silently "absent". A wrong name in the aggregator is as bad as wrong version.
    python3 - "$AGG_FILE" "${PLUGIN_NAME}" <<'PYEOF'
import json, sys
f, pname = sys.argv[1], sys.argv[2]
d = json.load(open(f))
plugins = d.get('plugins', [])
entry = next((p for p in plugins if p.get('name') == pname), None)
if entry is None and plugins:
    # File has plugins but none match our name — name mismatch
    print('__NAME_MISMATCH__')
elif entry is not None:
    print(entry.get('version', ''))
# else: no plugins at all → empty → absent (warn)
PYEOF
}

# Cowork store: read from SURFACES_COWORK_STORE (injectable override) or glob the
# live Cowork session path. Returns the installed version for this plugin, or
# empty if the store is absent/unreadable. This is WARN-only (never blocks).
resolve_cowork() {
    local store_dir="${SURFACES_COWORK_STORE:-}"
    if [[ -z "$store_dir" ]]; then
        # Live Cowork store: find first matching session directory
        local base="$HOME/Library/Application Support/Claude/local-agent-mode-sessions"
        # Use find with explicit path so we don't fail if the glob matches nothing
        local found
        found=$(find "$base" -maxdepth 4 -name "installed_plugins.json" \
            -path "*/cowork_plugins/*" 2>/dev/null | head -1)
        [[ -n "$found" ]] && store_dir="$(dirname "$found")"
    fi
    [[ -d "$store_dir" ]] || return 0   # no store → absent (warn)
    local installed_file="$store_dir/installed_plugins.json"
    [[ -f "$installed_file" ]] || return 0
    # Shape: { "plugins": { "<plugin>@<mkt>": [ {"version": "X"} ] } }
    python3 - "$installed_file" "${PLUGIN_NAME}" <<'PYEOF' 2>/dev/null
import json, sys
f, pname = sys.argv[1], sys.argv[2]
d = json.load(open(f))
plugins = d.get('plugins', {})
for key, entries in plugins.items():
    if key.split('@')[0] == pname and entries:
        print(entries[0].get('version', ''))
        sys.exit(0)
PYEOF
}

# ---------------------------------------------------------------------------
# Compare and collect results.
#   STATUS arrays carry: label | version | state   (state: ok|mismatch|absent)
# ---------------------------------------------------------------------------
declare -a LEG_LABEL=() LEG_VERSION=() LEG_STATE=()
BLOCK=0

add_leg() {
    local label="$1" version="$2"
    local state
    if [[ "$version" == "__CORRUPT__" ]]; then
        # Present but unparseable on a craft-controlled surface — block, never warn.
        state="corrupt"; BLOCK=1; version="(unparseable)"
    elif [[ "$version" == "__NAME_MISMATCH__" ]]; then
        # Aggregator has plugins but none match our plugin name — block.
        state="name-mismatch"; BLOCK=1; version="(wrong name)"
    elif [[ -z "$version" ]]; then
        state="absent"
    elif [[ "$version" == "$SOT_VERSION" ]]; then
        state="ok"
    else
        state="mismatch"; BLOCK=1
    fi
    LEG_LABEL+=("$label"); LEG_VERSION+=("$version"); LEG_STATE+=("$state")
}

# add_warn_leg — identical display to add_leg but NEVER sets BLOCK=1.
# Use for local copies and manual surfaces (brew, Code, Cowork).
add_warn_leg() {
    local label="$1" version="$2"
    local state
    if [[ "$version" == "__CORRUPT__" ]]; then
        state="corrupt-warn"; version="(unparseable)"
    elif [[ -z "$version" ]]; then
        state="absent"
    elif [[ "$version" == "$SOT_VERSION" ]]; then
        state="ok"
    else
        state="warn"   # mismatch — but WARN only, never BLOCK
    fi
    LEG_LABEL+=("$label"); LEG_VERSION+=("$version"); LEG_STATE+=("$state")
}

add_leg "marketplace"     "$(resolve_marketplace)"
add_leg "git tag"         "$(resolve_git_tag)"
add_leg "tap formula"     "$(resolve_tap_formula)"
add_warn_leg "brew-installed"  "$(resolve_brew)"
add_warn_leg "Code-registered" "$(resolve_code_registered)"
add_leg "github release"  "$(resolve_github_release)"
add_leg "docs site"       "$(resolve_docs_site)"
[[ -n "$AGG_FILE" ]] && add_leg "aggregator" "$(resolve_aggregator)"
# Cowork: WARN-only leg (manual surface, separate GUI store).
COWORK_VERSION="$(resolve_cowork)"
add_warn_leg "cowork" "$COWORK_VERSION"
# Quantify a genuine mismatch (not absent, not corrupt) with a releases-behind
# count — see count_releases_behind's own comment for why this matters.
COWORK_BEHIND=""
if [[ -n "$COWORK_VERSION" && "$COWORK_VERSION" != "__CORRUPT__" && "$COWORK_VERSION" != "$SOT_VERSION" ]]; then
    COWORK_BEHIND="$(count_releases_behind "$COWORK_VERSION" "$SOT_VERSION")"
fi

# ---------------------------------------------------------------------------
# Render
# ---------------------------------------------------------------------------
glyph_for() {
    case "$1" in
        ok)           printf '%b' "${GREEN}[OK]${NC}" ;;
        mismatch)     printf '%b' "${RED}[X ]${NC}" ;;
        corrupt)      printf '%b' "${RED}[!X]${NC}" ;;
        name-mismatch) printf '%b' "${RED}[X ]${NC}" ;;
        absent)       printf '%b' "${YELLOW}[!]${NC}" ;;
        warn)         printf '%b' "${YELLOW}[!]${NC}" ;;
        corrupt-warn) printf '%b' "${YELLOW}[!]${NC}" ;;
    esac
}

if [[ "$JSON_MODE" == true ]]; then
    printf '{\n'
    printf '  "applicable": true,\n'
    printf '  "plugin": "%s",\n' "$PLUGIN_NAME"
    printf '  "version": "%s",\n' "$SOT_VERSION"
    printf '  "legs": [\n'
    for i in "${!LEG_LABEL[@]}"; do
        sep=","; [[ $i -eq $((${#LEG_LABEL[@]} - 1)) ]] && sep=""
        if [[ "${LEG_LABEL[$i]}" == "cowork" ]]; then
            behind_json="null"; [[ -n "$COWORK_BEHIND" ]] && behind_json="$COWORK_BEHIND"
            printf '    {"surface": "%s", "version": "%s", "state": "%s", "releasesBehind": %s}%s\n' \
                "${LEG_LABEL[$i]}" "${LEG_VERSION[$i]}" "${LEG_STATE[$i]}" "$behind_json" "$sep"
        else
            printf '    {"surface": "%s", "version": "%s", "state": "%s"}%s\n' \
                "${LEG_LABEL[$i]}" "${LEG_VERSION[$i]}" "${LEG_STATE[$i]}" "$sep"
        fi
    done
    printf '  ],\n'
    printf '  "desktop": "info",\n'
    printf '  "reportOnly": %s,\n' "$([[ "$REPORT_ONLY" == true ]] && echo true || echo false)"
    printf '  "blocked": %s\n' "$([[ $BLOCK -eq 1 ]] && echo true || echo false)"
    printf '}\n'
else
    echo -e "${CYAN}Surfaces for ${PLUGIN_NAME} v${SOT_VERSION}${NC}"
    printf '  %b plugin.json      %s  (source of truth)\n' "$(glyph_for ok)" "$SOT_VERSION"
    for i in "${!LEG_LABEL[@]}"; do
        local_ver="${LEG_VERSION[$i]:-—}"
        case "${LEG_STATE[$i]}" in
            ok)           note="" ;;
            mismatch)     note="  <- MISMATCH (blocks release)" ;;
            corrupt)      note="  <- CORRUPT JSON (blocks release)" ;;
            name-mismatch) note="  <- NAME MISMATCH (blocks release)" ;;
            absent)       note="  (unreadable — not verified)"; local_ver="N/A" ;;
            warn)
                note="  <- MISMATCH (warn only)"
                [[ "${LEG_LABEL[$i]}" == "cowork" ]] && note="  (warn only — manual surface)"
                if [[ "${LEG_LABEL[$i]}" == "cowork" && -n "$COWORK_BEHIND" ]]; then
                    note="  (warn only — manual surface, ${COWORK_BEHIND} release(s) behind)"
                fi
                ;;
            corrupt-warn) note="  (unparseable — warn only)"; local_ver="N/A" ;;
        esac
        printf '  %b %-16s %s%s\n' "$(glyph_for "${LEG_STATE[$i]}")" "${LEG_LABEL[$i]}" "$local_ver" "$note"
    done
    # Desktop/Cowork — always info (manual, one-time).
    add_target="${AGGREGATOR:-Data-Wise/${PLUGIN_NAME}}"
    printf '  %b %-16s manual — add once: claude plugin marketplace add %s\n' \
        "$(printf '%b' "${CYAN}[i]${NC}")" "Desktop/Cowork" "$add_target"
    echo ""
    if [[ $BLOCK -eq 1 ]]; then
        echo -e "${RED}BLOCKED${NC} — a craft-controlled surface disagrees with plugin.json (v${SOT_VERSION})."
    else
        echo -e "${GREEN}ALIGNED${NC} — every release surface that could be read matches v${SOT_VERSION}."
    fi

    # --report-only: same checks, additive per-surface ALIGNED/DRIFTED/ABSENT/WARN
    # line for EVERY surface (not just the craft-controlled blocking ones) —
    # never affects the BLOCK/ALIGNED summary above, only the exit code (see EOF).
    if [[ "$REPORT_ONLY" == true ]]; then
        echo ""
        echo -e "${CYAN}--report-only (never blocks):${NC}"
        for i in "${!LEG_LABEL[@]}"; do
            case "${LEG_STATE[$i]}" in
                ok)                            word="ALIGNED" ;;
                mismatch|corrupt|name-mismatch) word="DRIFTED" ;;
                absent)                        word="ABSENT" ;;
                warn|corrupt-warn)             word="WARN" ;;
            esac
            printf '  %-16s %s\n' "${LEG_LABEL[$i]}" "$word"
        done
    fi
fi

# ---------------------------------------------------------------------------
# .STATUS surfaces matrix (the only file this script writes; opt-in).
# Replaces an existing "## Surfaces" block or appends one — idempotent.
# ---------------------------------------------------------------------------
if [[ "$WRITE_STATUS" == true ]]; then
    STATUS_FILE="$REPO_DIR/.STATUS"
    code_ver=""
    for i in "${!LEG_LABEL[@]}"; do
        [[ "${LEG_LABEL[$i]}" == "Code-registered" ]] && code_ver="${LEG_VERSION[$i]:-n/a}"
    done
    [[ -z "$code_ver" ]] && code_ver="n/a"
    drift="no"; [[ $BLOCK -eq 1 ]] && drift="yes"
    # A stale local copy does not block, but the matrix still shows it as drift.
    for i in "${!LEG_LABEL[@]}"; do
        case "${LEG_LABEL[$i]}:${LEG_STATE[$i]}" in
            brew-installed:warn|Code-registered:warn) drift="yes" ;;
        esac
    done

    block="## Surfaces (v${SOT_VERSION})

| plugin | code | desktop | released | drift |
|--------|------|---------|----------|-------|
| ${PLUGIN_NAME} | ${code_ver} | manual | ${SOT_VERSION} | ${drift} |"

    python3 - "$STATUS_FILE" "$block" <<'PY'
import sys, re, os
path, block = sys.argv[1], sys.argv[2]
existing = open(path).read() if os.path.exists(path) else ""
# Strip any prior "## Surfaces" section (up to next "## " or EOF).
stripped = re.sub(r'\n*## Surfaces.*?(?=\n## |\Z)', '', existing, flags=re.DOTALL).rstrip()
out = (stripped + "\n\n" + block + "\n") if stripped else (block + "\n")
open(path, 'w').write(out)
PY
    [[ "$JSON_MODE" != true ]] && echo -e "${CYAN}.STATUS surfaces matrix updated${NC}"
fi

# --report-only never blocks the caller — the checks above all still ran and
# reported real state (including in --json's "blocked" field), but the exit
# code is forced to 0 so this can run as a diagnostic without failing a pipeline.
[[ "$REPORT_ONLY" == true ]] && exit 0
exit "$BLOCK"
