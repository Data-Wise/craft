#!/usr/bin/env python3
"""Find what is out of date in a repo's project files. Report only: writes nothing.

    project_files_check.py [instructions] [memory] [status] [roadmap]

Without arguments, all four. Used by /craft:finish (references/done.md) in any repo.
Prints one line per finding and nothing when all is current or a file does not exist.
Findings are candidates: read the line before changing it.

Switches: SKIP_PROJECT_FILES_CHECK=1 (everything), SKIP_CLAUDE_MD_SYNC=1
(instructions), SKIP_MEMORY_OPTIMIZE=1 (memory).
"""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import unquote

INSTRUCTIONS = ("CLAUDE.md", ".claude/CLAUDE.md", "AGENTS.md")
ROADMAPS = ("ROADMAP.md", "docs/ROADMAP.md", "docs/specs/ROADMAP.md")
SESSION = "4 hours ago"  # the same window as Step 1 of done.md
STALE_DAYS = 90
# Repeats are bounded where a match can start anywhere, or long lines take minutes.
VERSION = r"\d{1,9}(?:\.\d{1,9})+(?:[-+]\w+(?:\.\w+)*)?"
# A claim about this project starts the line: "Version: 1.2.3", a table cell or
# "Current version 1.2.3". "Version 1.2.3" alone is history or another product.
VERSION_CLAIM = re.compile(
    r"^[\s>*_|#-]*(?:(?:current|plugin|package)\s+version|version(?=[\s*_]*[:|]))[\s*_:|]*"
    r"v?(" + VERSION + ")", re.I)
DATED_HEADING = re.compile(r"\s*#.*\d{4}-\d\d-\d\d")
LINK = re.compile(r"\]\(\s{0,9}(<[^>]{0,500}>|[^)\s]{1,500})(?:\s{1,9}[\"'][^)]{0,300})?\s{0,9}\)")
COUNT = re.compile(r"(?<!\d)(\d{1,9})\*{0,2}\s{1,9}(commands|skills|agents|hooks|tests)\b", re.I)
RUN = r"(?:^|&&|;)\s*(?:\$\s+)?"
MAKE = re.compile(RUN + r"make\s+([A-Za-z][\w.-]*)(?=\s|$)")
NPM = re.compile(RUN + r"npm\s+run\s+([A-Za-z][\w:.-]*)(?=\s|$)")


def read(path):
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def git(root, *args):
    try:
        r = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True,
                           errors="replace", timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return r.stdout if r.returncode == 0 else ""


# ── what the repo itself says ────────────────────────────────────────────────

def load_json(path):
    try:
        data = json.loads(read(path) or "")
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


def manifest_versions(root):
    """[(file, version)] from the manifests in the repo's root."""
    found = []
    for name in (".claude-plugin/plugin.json", "package.json"):
        found.append((name, load_json(root / name).get("version")))
    project = re.search(r"^\[project\]\s*$(.*?)(?=^\[|\Z)", read(root / "pyproject.toml") or "",
                        re.M | re.S)
    if project and re.search(r"^dynamic\s*=\s*\[[^\]]*[\"']version[\"']", project.group(1), re.M):
        return []  # set at build time; another manifest here is for something else
    line = re.search(r"^version\s*=\s*[\"']([^\"']+)", project.group(1), re.M) if project else None
    found.append(("pyproject.toml", line and line.group(1)))
    line = re.search(r"^Version:\s*(\S+)", read(root / "DESCRIPTION") or "", re.M)
    found.append(("DESCRIPTION", line and line.group(1)))
    return [(f, v) for f, v in found if isinstance(v, str) and v != "0.0.0"]


def short(version):
    """2.1.0 -> 2.1, which many files write for the same release."""
    return re.sub(r"^(\d+\.\d+)\.0$", r"\1", version)


def wrong_version(claim, manifests):
    if manifests and short(claim) not in [short(v) for _, v in manifests]:
        return f"version {claim}, but {manifests[0][0]} says {manifests[0][1]}"
    return None


def make_targets(root):
    """Target names, or None when they cannot be known from this file alone."""
    for name in ("GNUmakefile", "makefile", "Makefile"):
        text = read(root / name)
        if text is None:
            continue
        if re.search(r"^\s*-?s?include\s", text, re.M):
            return None
        targets = set()
        for m in re.finditer(r"^([^\s:#=][^:#=\n]*):(?!=)", text, re.M):
            targets.update(m.group(1).split())
        return None if any("%" in t or "$" in t for t in targets) else targets
    return None


# ── markdown ─────────────────────────────────────────────────────────────────

def parse(text):
    """(prose, spans, shell): prose lines without code and comments, inline code as
    (line number, text), and lines of shell blocks as (line number, text), without
    those after a "cd": they run in another folder."""
    prose, shell, fence, lang, moved = [], [], None, "", False
    for number, line in enumerate(text.splitlines(), 1):
        mark = re.match(r"\s*(`{3,}|~{3,})\s*(\w*)", line)
        if fence:
            if mark and mark.group(1).startswith(fence) and not mark.group(2):
                fence = None
            elif lang in ("bash", "sh", "shell", "zsh", "console"):
                moved = moved or bool(re.match(r"\s*(?:\$\s+)?cd\s", line))
                if not moved:
                    shell.append((number, line))
            prose.append("")
        elif mark:
            fence, lang, moved = mark.group(1), mark.group(2).lower(), False
            prose.append("")
        else:
            prose.append(line)
    spans = []

    def take(m):
        spans.append((m.start(), m.group(2)))
        return " " * len(m.group(0))

    joined = re.sub(r"(?<!`)(`+)(?!`)([^\n]*?[^`\n])\1(?!`)", take, "\n".join(prose))
    comments = [m.span() for m in re.finditer(r"<!--.*?(?:-->|\Z)", joined, re.S)]
    spans = [(joined.count("\n", 0, at) + 1, code) for at, code in spans
             if not any(a <= at < b for a, b in comments)]
    for a, b in reversed(comments):
        joined = joined[:a] + re.sub(r"[^\n]", " ", joined[a:b]) + joined[b:]
    return joined.split("\n"), spans, shell


def path_tokens(code):
    """Words of an inline code span that name a file in a folder, literally."""
    for word in code.split():
        word = re.sub(r"(:\d+(-\d+)?|#.*)$", "", word.strip("\"'(),;")).rstrip(".:")
        if re.fullmatch(r"\.?[\w@+-][\w@+.-]*(/[\w@+.-]+)+/?", word) and "..." not in word \
                and not re.search(r"X\.Y|YYYY", word) and re.search(r"/$|\.\w+$", word):
            yield word  # without an extension or a last slash it may be a branch


# ── sections ─────────────────────────────────────────────────────────────────

def check_instructions(root):
    out, seen, claims = [], set(), {}
    manifests, targets = manifest_versions(root), make_targets(root)
    scripts = load_json(root / "package.json").get("scripts")
    tracked = git(root, "ls-files", "-z").split("\0")
    for name in INSTRUCTIONS:
        path = root / name
        real = path.resolve()
        text = read(path)
        # A link out of the repo is a global file, which /finish never touches.
        if text is None or real in seen or root not in real.parents:
            continue
        seen.add(real)
        prose, spans, shell = parse(text)
        found, versions, counts = [], set(), {}
        for number, line in enumerate(prose, 1):
            for m in LINK.finditer(line):
                target = m.group(1).strip("<>")
                if re.match(r"[a-z][a-z0-9+.-]*:|[/#~]", target, re.I) or re.search(r"[{}$*<]", target):
                    continue
                target = unquote(re.split(r"[#?]", target)[0])
                if target and not (path.parent / target).exists():
                    found.append((number, f"link target missing: {target}"))
            m = VERSION_CLAIM.match(line)
            if m and not DATED_HEADING.match(line):
                versions.add(m.group(1))
                wrong = wrong_version(m.group(1), manifests)
                if wrong:
                    found.append((number, wrong))
            for m in COUNT.finditer(line):
                counts.setdefault(m.group(2).lower(), set()).add(m.group(1))
        for number, code in spans:
            for word in path_tokens(code):
                # The first folder must exist, or this is a branch, a repo or a URL.
                if not (root / word.split("/")[0]).is_dir() or (root / word).exists() \
                        or (path.parent / word).exists() or git(root, "check-ignore", "--", word):
                    continue
                base = "/" + word.rstrip("/").split("/")[-1]
                same = [f for f in tracked if ("/" + f).endswith(base)]
                hint = f" (same name: {same[0]})" if len(same) == 1 else ""
                found.append((number, f"path missing: {word}{hint}"))
        for number, code in spans + shell:
            if re.search(r"\bcd\s", code):
                continue  # runs in another folder
            for m in MAKE.finditer(code):
                if targets is not None and m.group(1) not in targets:
                    found.append((number, f"make target missing: {m.group(1)}"))
            for m in NPM.finditer(code):
                if isinstance(scripts, dict) and m.group(1) not in scripts:
                    found.append((number, f"npm script missing: {m.group(1)}"))
        out += [f"{name}:{number}: {what}" for number, what in sorted(set(found))]
        claims[name] = (versions, counts)
    if "AGENTS.md" in claims:
        agents = claims["AGENTS.md"]
        for name in INSTRUCTIONS[:2]:
            if name not in claims:
                continue
            versions, counts = claims[name]
            head = f"{name} and AGENTS.md differ: "
            if versions and agents[0] and not {short(v) for v in versions} & {short(v) for v in agents[0]}:
                out.append(f"{head}version {'/'.join(sorted(versions))} "
                           f"against {'/'.join(sorted(agents[0]))}")
            for noun in sorted(set(counts) & set(agents[1])):
                if not counts[noun] & agents[1][noun]:
                    out.append(f"{head}{'/'.join(sorted(counts[noun]))} {noun} "
                               f"against {'/'.join(sorted(agents[1][noun]))} {noun}")
    return out


def memory_folder(root):
    base = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "projects"
    # Exact names only: a partial match could pick another project (proj, proj-wt).
    # Claude Code uses the main checkout's folder, also in a worktree or subfolder,
    # so that comes first; the others are for repos where it does not exist.
    main_checkout = git(root, "worktree", "list", "--porcelain").partition("\n")[0]
    for place in (main_checkout.replace("worktree ", "", 1), str(root), os.getcwd()):
        folder = base / re.sub(r"[^a-zA-Z0-9]", "-", place) / "memory"
        if (folder / "MEMORY.md").is_file():
            return folder
    return None


def check_memory(root):
    folder = memory_folder(root)
    if folder is None:
        return []
    out, stale, words = [], [], {}

    def links(name):
        found = []
        for t in re.findall(r"\]\(([^)\n]{1,500})\)", read(folder / name) or ""):
            t = re.sub(r"\s+[\"'].*$", "", t).strip("<> ").split("#")[0]
            if t.endswith(".md") and "://" not in t:
                found.append(os.path.normpath(unquote(t)))
        return found

    index = links("MEMORY.md")
    # Notes moved to an indexed ARCHIVE*.md were taken out of the index on purpose.
    archives = [t for t in dict.fromkeys(index) if t.startswith("ARCHIVE")]
    index += [t for a in archives for t in links(a)]
    notes = sorted(p for p in folder.glob("*.md") if p.name != "MEMORY.md" and p.name not in archives)
    out += [f"not in the index: {p.name}" for p in notes if p.name not in index]
    out += [f"index entry without a file: {t}" for t in dict.fromkeys(index)
            if not (folder / t).exists()]
    for note in notes:
        head = re.match(r"---\n(.*?)\n---", read(note) or "", re.S)
        head = head.group(1) if head else ""
        fields = {f: re.search(rf"^{p}{f}:[ \t]*(\S.*)", head, re.M)
                  for f, p in (("name", ""), ("description", ""), ("type", r"\s*"))}
        lacks = [f for f, m in fields.items() if not m]
        if lacks:
            out.append(f"{note.name} lacks {', '.join(lacks)}")
        if fields["type"] and fields["type"].group(1).strip() == "project" \
                and time.time() - note.stat().st_mtime > STALE_DAYS * 86400:
            stale.append(note.name)
        if fields["description"]:
            words[note.name] = set(re.findall(r"\w+", fields["description"].group(1).lower()))
    if stale:
        out.append(f"may be stale (project, over {STALE_DAYS} days): {', '.join(stale)}")
    names = sorted(n for n in words if len(words[n]) > 3)
    for i, a in enumerate(names):
        out += [f"possible duplicates: {a}, {b}" for b in names[i + 1:]
                if len(words[a] & words[b]) > 0.8 * len(words[a] | words[b])]
    return ([f"memory folder: {folder}"] + [f"memory: {line}" for line in out]) if out else []


def check_status(root):
    for number, line in enumerate((read(root / ".STATUS") or "").splitlines(), 1):
        m = re.match(rf"version:\s*[\"']?v?({VERSION})", line)
        if m:
            wrong = wrong_version(m.group(1), manifest_versions(root))
            return [f".STATUS:{number}: {wrong}"] if wrong else []
    return []


def key_words(text):
    return {re.sub(r"s$", "", w) for w in re.findall(r"[a-z][a-z0-9]{3,}", text.lower())}


def check_roadmap(root):
    out = []
    tags = [t.lstrip("v") for t in git(root, "tag").split() if re.fullmatch(r"v?\d+(\.\d+)+", t)]
    tags.sort(key=lambda t: [int(n) for n in t.split(".")])
    log = git(root, "log", f"--since={SESSION}", "--no-merges", "--format=%h %s").splitlines()
    for name in ROADMAPS:
        text = read(root / name)
        if text is None:
            continue

        def mentions(tag):
            return re.search(rf"(?<![\d.]){re.escape(short(tag))}(?:\.0)?(?!\.?\d)", text)

        # Only a roadmap that lists releases is expected to list the last one.
        if tags and not mentions(tags[-1]) and any(mentions(t) for t in tags):
            out.append(f"{name}: released version {tags[-1]} is not mentioned")
        for number, line in enumerate(text.splitlines(), 1):
            m = re.match(r"\s*[-*+] \[[ /]\] (.+)", line)
            wanted = key_words(m.group(1)) if m else set()
            for commit in log if len(wanted) > 1 else ():
                both = wanted & key_words(commit)
                if len(both) > 1 and len(both) >= 0.6 * len(wanted):
                    out.append(f"{name}:{number}: may be finished: {m.group(1)} ({commit})")
                    break
    return out


SECTIONS = {"instructions": (check_instructions, "SKIP_CLAUDE_MD_SYNC"),
            "memory": (check_memory, "SKIP_MEMORY_OPTIMIZE"),
            "status": (check_status, None),
            "roadmap": (check_roadmap, None)}


def main(args):
    unknown = [a for a in args if a not in SECTIONS]
    if unknown:
        print(f"unknown section: {', '.join(unknown)}; use {', '.join(SECTIONS)}", file=sys.stderr)
        return 2
    if os.environ.get("SKIP_PROJECT_FILES_CHECK"):
        return 0
    root = Path(git(".", "rev-parse", "--show-toplevel").rstrip("\n") or ".").resolve()
    for name in args or SECTIONS:
        check, switch = SECTIONS[name]
        if not (switch and os.environ.get(switch)):
            for line in check(root):
                print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
