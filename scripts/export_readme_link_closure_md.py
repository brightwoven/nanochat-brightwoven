#!/usr/bin/env python3
"""
Build a .zip of .md files reachable by following markdown links from README.md
(transitive closure), for a small "methodology README spine" export.

Rules:
  - Start: repo-root README.md only.
  - Follow only local .md targets (skip http(s), mailto, anchors-only).
  - Skip paths matching transcript-style globs in .gitignore (training_chat_checkin_*, etc.).
  - Do not spider outbound links from DOC_REVIEW_PACKAGE.md (that file is included if
    reached, but it is a full catalog and would balloon the set).
  - Parent workspace README (../README.md when linked) is included as WORKSPACE_README.md.

Output (under export/):
  README_LINK_CLOSURE_MD_MANIFEST.txt
  README_LINK_CLOSURE_MD_PACKAGE_YYYYMMDD.zip  (default date: today)
"""
from __future__ import annotations

import argparse
import fnmatch
import re
import shutil
import sys
import zipfile
from collections import deque
from datetime import date
from pathlib import Path

LINK_RE = re.compile(r"\]\(([^)]+)\)")

DEFAULT_IGNORE_GLOBS = [
    "collaborative_journals/shared/training_chat_checkin_step_*.md",
    "collaborative_journals/shared/training_conversation_step_*.md",
    "collaborative_journals/shared/training_chat_checkin_*_run.md",
    "collaborative_journals/shared/training_conversation_step_*_full.md",
    "collaborative_journals/shared/training_conversation_step_*_summary.md",
    "collaborative_journals/shared/training_conversation_step_*_analysis.md",
]

NO_SPIDER = {"collaborative_journals/shared/DOC_REVIEW_PACKAGE.md"}


def rel_to_repo(path: Path, repo: Path) -> str:
    return path.resolve().relative_to(repo).as_posix()


def is_ignored(rel: str, globs: list[str]) -> bool:
    return any(fnmatch.fnmatch(rel, g) for g in globs)


def normalize_href(href: str) -> str | None:
    href = href.strip()
    if not href or href.startswith("#"):
        return None
    if href.startswith(("http://", "https://", "mailto:")):
        return None
    if "#" in href:
        href = href.split("#")[0]
    return href or None


def resolve_target(from_file: Path, href: str, repo: Path, workspace_readme: Path) -> Path | None:
    href = normalize_href(href)
    if href is None:
        return None
    target = (from_file.parent / href).resolve()
    if not target.is_file() or target.suffix.lower() != ".md":
        return None
    try:
        target.relative_to(repo)
        return target
    except ValueError:
        if target == workspace_readme.resolve():
            return target
    return None


def spider(root_readme: Path, repo: Path, workspace_readme: Path, globs: list[str]) -> set[Path]:
    visited: set[Path] = set()
    queue: deque[Path] = deque([root_readme])
    while queue:
        p = queue.popleft().resolve()
        if p in visited:
            continue
        if p == workspace_readme.resolve():
            visited.add(p)
            continue
        rel = rel_to_repo(p, repo)
        if is_ignored(rel, globs):
            continue
        visited.add(p)
        if rel in NO_SPIDER:
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        for m in LINK_RE.finditer(text):
            t = resolve_target(p, m.group(1), repo, workspace_readme)
            if t and t not in visited:
                if t == workspace_readme.resolve():
                    visited.add(t)
                elif not is_ignored(rel_to_repo(t, repo), globs):
                    queue.append(t)
    return visited


def main() -> int:
    ap = argparse.ArgumentParser(description="Export README-linked .md closure as a .zip.")
    ap.add_argument(
        "--repo",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="nanoChat-Brightwoven root (default: parent of scripts/)",
    )
    args = ap.parse_args()
    repo = args.repo.resolve()
    root_readme = repo / "README.md"
    workspace_readme = repo.parent / "README.md"
    export_dir = repo / "export"
    export_dir.mkdir(exist_ok=True)
    stamp = date.today().strftime("%Y%m%d")
    staging = export_dir / "_link_closure_staging"
    if staging.exists():
        shutil.rmtree(staging)
    staging.mkdir(parents=True)

    if not root_readme.is_file():
        print("Missing README.md at", root_readme, file=sys.stderr)
        return 1

    visited = spider(root_readme, repo, workspace_readme, DEFAULT_IGNORE_GLOBS)
    for p in sorted(x for x in visited if x != workspace_readme.resolve()):
        dest = staging / p.relative_to(repo)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dest)
    if workspace_readme.resolve() in visited and workspace_readme.is_file():
        shutil.copy2(workspace_readme, staging / "WORKSPACE_README.md")

    out_zip = export_dir / f"README_LINK_CLOSURE_MD_PACKAGE_{stamp}.zip"
    lines = sorted(
        x.relative_to(staging).as_posix() for x in staging.rglob("*.md")
    )
    with zipfile.ZipFile(
        out_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6
    ) as zf:
        for fp in staging.rglob("*.md"):
            arc = fp.relative_to(staging).as_posix()
            zf.write(fp, arcname=arc)
    (export_dir / "README_LINK_CLOSURE_MD_MANIFEST.txt").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )
    shutil.rmtree(staging)
    print(out_zip)
    print(len(lines), "markdown files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
