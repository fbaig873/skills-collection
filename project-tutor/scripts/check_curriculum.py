"""Check a learning plan against its project: python check_curriculum.py <project-root> <learning-folder>"""

import fnmatch
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

SKIP_DIRS = {"node_modules", "vendor", "dist", "build", "target", "venv", "__pycache__"}
SKIP_SUFFIXES = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf", ".zip", ".jar", ".lock",
    ".woff", ".woff2", ".ttf", ".otf", ".mp3", ".mp4", ".so", ".dll", ".exe", ".class", ".pyc",
}
FIELDS = ("Needs", "Time", "New concepts", "Study", "Build", "Done when", "Check yourself")
HEADING = re.compile(r"^### Objective (\d+)\.(\d+)\b.*$", re.M)
LINK = re.compile(r"\]\(<?([^)>\s]+)>?(?:\s+\"[^\"]*\")?\)")
FENCE = re.compile(r"^(```|~~~).*?^\1", re.M | re.S)


def project_files(root, learn):
    try:
        out = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            capture_output=True, check=True,
        ).stdout.decode("utf-8")
        paths = [root / p for p in out.split("\0") if p]
    except (OSError, subprocess.CalledProcessError):
        paths = list(root.rglob("*"))
    files = []
    for path in paths:
        if not path.is_file() or path.resolve().is_relative_to(learn):
            continue
        relative = path.relative_to(root)
        if any(part in SKIP_DIRS or part.startswith(".") for part in relative.parts):
            continue
        if path.suffix.lower() not in SKIP_SUFFIXES:
            files.append(relative.as_posix())
    return sorted(files)


def local_links(text, source):
    for target in LINK.findall(FENCE.sub("", text)):
        target = unquote(target.split("#")[0])
        target = re.sub(r":\d+$", "", target)
        if target and not re.match(r"[a-z][a-z0-9+.-]+:", target, re.I):
            yield target, (source.parent / target).resolve()


def excluded_patterns(plan):
    section = re.search(r"^## Not covered\s*$(.*?)(?=^## |\Z)", plan, re.M | re.S)
    return re.findall(r"`([^`]+)`", section.group(1)) if section else []


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    root, learn = (Path(a).resolve() for a in sys.argv[1:])
    plan_path = learn / "00-plan.md"
    problems = []
    for required in ("00-plan.md", "progress.md", "answers.md"):
        if not (learn / required).is_file():
            problems.append(f"missing file: {required}")

    covered, objectives = set(), []
    for page in sorted(learn.glob("*.md")):
        text = page.read_text(encoding="utf-8-sig")
        for target, resolved in local_links(text, page):
            if not resolved.exists():
                problems.append(f"{page.name}: broken link {target}")
        matches = list(HEADING.finditer(text))
        for i, match in enumerate(matches):
            end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            body = text[match.end():end]
            key = (int(match.group(1)), int(match.group(2)))
            objectives.append((key, page, body))
            covered.update(resolved for _, resolved in local_links(body, page))

    if not objectives:
        problems.append("no '### Objective <stage>.<number>' headings found")

    known = {key for key, _, _ in objectives}
    seen = set()
    for key, page, body in sorted(objectives, key=lambda o: o[0]):
        name = f"{key[0]}.{key[1]}"
        if key in seen:
            problems.append(f"{page.name}: duplicate objective {name}")
        seen.add(key)
        for field in FIELDS:
            if not re.search(rf"^\*\*{field}:\*\*", body, re.M):
                problems.append(f"{page.name}: objective {name} lacks '{field}'")
        needs = re.search(r"^\*\*Needs:\*\*(.*)$", body, re.M)
        for a, b in re.findall(r"(\d+)\.(\d+)", needs.group(1) if needs else ""):
            need = (int(a), int(b))
            if need not in known:
                problems.append(f"{page.name}: objective {name} needs unknown {a}.{b}")
            elif need >= key:
                problems.append(f"{page.name}: objective {name} needs later objective {a}.{b}")

    plan = plan_path.read_text(encoding="utf-8-sig") if plan_path.is_file() else ""
    patterns = excluded_patterns(plan)
    files = project_files(root, learn)
    uncovered = [
        f for f in files
        if (root / f).resolve() not in covered
        and not any(fnmatch.fnmatch(f, p) for p in patterns)
    ]
    problems += [f"not covered: {f}" for f in uncovered]

    for problem in problems:
        print(problem)
    print(f"{len(objectives)} objectives, {len(files)} project files, {len(problems)} problems")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
