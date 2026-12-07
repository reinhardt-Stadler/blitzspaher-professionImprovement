# -*- coding: utf-8 -*-
"""Mechanical check: repository hygiene / tracked build artifacts.

Chain role: EV-07 (version binding), C-F (doc consistency).
Finds tracked compiled/cache artifacts, pyc files whose source is gone,
sensitive-looking files, and .gitignore rules that do not take effect.

Read-only; never reads file contents of sensitive candidates.

Usage:
  python checks/check_repo_artifacts.py --root <project> [--json]
"""

from __future__ import annotations

import argparse
import fnmatch
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _lib import add_common_args, emit, filter_severity, git_ls_files, main_guard, read_text

# category -> (glob patterns matched against posix relative path, severity, rule)
CATEGORIES = [
    ("python-cache", ["**/__pycache__/**", "**/*.pyc", "**/*.pyo", "**/*.pyd"], "major", "EV-07"),
    ("vendor-dir", ["**/node_modules/**", "**/.venv/**", "**/venv/**", "**/*.egg-info/**"], "major", "EV-07"),
    ("build-output", ["**/dist/**", "**/build/**", "**/.next/**", "**/coverage/**"], "minor", "EV-07"),
    ("log-file", ["**/*.log", "**/*.sqlite3", "**/*.db"], "minor", "EV-07"),
]
SECRET_NAMES = [".env", ".env.*", "*.pem", "*.key", "id_rsa*", "*.pfx", "*.p12",
                "key.txt", "keys.txt", "secrets.*", "secret.*", "token*", "credential*"]
SECRET_ALLOW = {".env.example", ".env.sample", ".env.template"}


def match_any(path: str, patterns: list[str]) -> bool:
    return any(fnmatch.fnmatch(path, pat) or fnmatch.fnmatch(path, pat.lstrip("*/"))
               for pat in patterns)


def check_gitignore(root: Path, category_globs: list[str]) -> tuple[bool, list[str]]:
    gi = root / ".gitignore"
    if not gi.exists():
        return False, []
    lines = [ln.strip() for ln in read_text(gi).splitlines()
             if ln.strip() and not ln.strip().startswith("#")]
    covered = []
    for glob in category_globs:
        token = glob.strip("*/").split("/")[0].replace("**/", "")
        if token.endswith(".*"):
            token = token[:-2]
        for line in lines:
            l = line.strip("!/")
            if not l:
                continue
            if token and (token in l or l.strip("*") in token or fnmatch.fnmatch(token, l.strip("*/"))):
                covered.append(f"{token} <- {line}")
                break
    return True, covered


def main() -> int:
    ap = argparse.ArgumentParser(description="Check tracked build artifacts and repo hygiene")
    add_common_args(ap)
    args = ap.parse_args()

    root = Path(args.root).resolve()
    tracked = git_ls_files(root)
    if tracked is None:
        print("[skip] git not available or not a repository")
        return 0

    findings = []
    for cat, globs, sev, rule in CATEGORIES:
        for path in tracked:
            if match_any(path, globs):
                findings.append({
                    "severity": sev, "rule": rule,
                    "message": f"tracked {cat} artifact: {path}",
                    "file": path, "line": "",
                })

    # pyc whose source is gone (sourceless compiled module)
    for path in tracked:
        if path.endswith(".pyc") and "__pycache__/" in path:
            folder, name = path.rsplit("/", 1)
            parts = name.split(".")
            src_name = parts[0] + ".py"
            src = root / folder.replace("/__pycache__", "") / src_name
            if not src.exists():
                findings.append({
                    "severity": "major", "rule": "EV-07",
                    "message": f"tracked .pyc has no source file on disk: {path} (expected {src.relative_to(root).as_posix()})",
                    "file": path, "line": "",
                })

    # sensitive-looking names (existence only; contents are never read)
    for path in tracked:
        base = Path(path).name
        if base in SECRET_ALLOW:
            continue
        if any(fnmatch.fnmatch(base, pat) for pat in SECRET_NAMES):
            findings.append({
                "severity": "blocking", "rule": "RED-03/RED-09",
                "message": f"tracked sensitive-looking file: {path} (contents not read; verify manually)",
                "file": path, "line": "",
            })

    # .gitignore effectiveness for categories that produced findings
    gi_present, covered = check_gitignore(root, [g for _, gs, _, _ in CATEGORIES for g in gs])
    summary = {
        "tracked_files": len(tracked),
        "artifact_findings": len([f for f in findings if "artifact" in f["message"]]),
        "sourceless_pyc": len([f for f in findings if "no source file" in f["message"]]),
        "secret_findings": len([f for f in findings if "sensitive-looking" in f["message"]]),
        "gitignore_present": gi_present,
        "gitignore_covered_tokens": len(covered),
    }
    if gi_present and not covered:
        findings.append({
            "severity": "minor", "rule": "EV-07",
            "message": ".gitignore exists but does not appear to cover common artifact patterns",
            "file": ".gitignore", "line": "",
        })
    return emit("repo-artifacts", filter_severity(findings, args.severity_min), summary, args.json)


if __name__ == "__main__":
    main_guard(main)
