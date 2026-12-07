# -*- coding: utf-8 -*-
"""Mechanical check: API contract (docs) <-> implemented routes.

Chain role: EV-06 (end-to-end trace), C-F (doc consistency).
Finds routes promised by documentation but missing in code, and routes
implemented but absent from documentation. Read-only; no code execution.

Usage:
  python checks/check_api_contract.py --root <project> [--docs-dir docs] [--api-dir backend/app] [--json]
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _lib import add_common_args, emit, filter_severity, iter_files, main_guard, norm_route, read_text

METHODS = "GET|POST|PUT|PATCH|DELETE"
DOC_ENDPOINT_RE = re.compile(rf"\b({METHODS})\s+(/api/[A-Za-z0-9_{{}}\-./:]+)", re.IGNORECASE)
DOC_HEADER_RE = re.compile(rf"^#{{1,6}}\s*({METHODS})\s+(/api/[A-Za-z0-9_{{}}\-./:]+)", re.MULTILINE | re.IGNORECASE)
DECORATOR_RE = re.compile(rf"@(?:router|app)\.(?:{'|'.join(m.lower() for m in METHODS.split('|'))})\(\s*[\"']([^\"']+)[\"']")
INCLUDE_RE = re.compile(r"include_router\(\s*([A-Za-z0-9_]+)\.router\s*(?:,\s*prefix\s*=\s*[\"']([^\"']*)[\"'])?")


LOG_LINE_RE = re.compile(r'(HTTP/\d|\b\d{2}/\w{3}/\d{4}:|\bT\d{2}:\d{2}:\d{2})')
HEALTH_RE = re.compile(r"/(health|ping|readyz?|liveness)\b", re.IGNORECASE)


def collect_doc_endpoints(docs_dir: Path):
    found = {}
    if not docs_dir.is_dir():
        return found
    for md in sorted(docs_dir.rglob("*.md")):
        text = read_text(md)
        for regex in (DOC_HEADER_RE, DOC_ENDPOINT_RE):
            for m in regex.finditer(text):
                # skip HTTP request samples quoted inside log excerpts
                line_start = text.rfind("\n", 0, m.start()) + 1
                line_end = text.find("\n", m.end())
                line = text[line_start: line_end if line_end != -1 else len(text)]
                if LOG_LINE_RE.search(line):
                    continue
                method, path = m.group(1).upper(), norm_route(m.group(2))
                found.setdefault((method, path), []).append(str(md.relative_to(docs_dir.parent)))
    return found


def module_prefix_map(api_dir: Path):
    """Parse include_router(..., prefix=...) from main.py if present."""
    mapping = {}
    for py in api_dir.rglob("*.py"):
        if py.name not in {"main.py", "app.py", "server.py"}:
            continue
        text = read_text(py)
        for m in INCLUDE_RE.finditer(text):
            mapping[m.group(1)] = m.group(2) or ""
    return mapping


def resolve_dirs(root: Path, docs_dir: str | None, api_dir: str | None):
    docs = Path(docs_dir) if docs_dir else root / "docs"
    if not docs.is_dir():
        for cand in root.rglob("docs"):
            if (cand / "01-产品需求文档.md").exists() or any(cand.glob("*.md")):
                docs = cand
                break
    api = Path(api_dir) if api_dir else None
    if api is None:
        for cand in [root / "backend" / "app", root / "app", root / "src", root]:
            if (cand / "main.py").exists() or (cand / "api").is_dir():
                api = cand
                break
    return docs, api or root


def build_route_key(handler_text: str) -> tuple[str, str]:
    """Return (METHOD, norm_path) for a decorator line, method from decorator name."""
    m = re.search(r"@(?:router|app)\.(get|post|put|patch|delete)\(\s*[\"']([^\"']+)[\"']", handler_text)
    if not m:
        return "", ""
    return m.group(1).upper(), norm_route(m.group(2))


def collect_impl(db: dict, api_dir: Path, root: Path):
    prefixes = module_prefix_map(api_dir)
    impl = {}
    for py in iter_files(api_dir, {".py"}):
        text = read_text(py)
        prefix = prefixes.get(py.stem, "")
        for m in re.finditer(r"@(?:router|app)\.(get|post|put|patch|delete)\(\s*[\"']([^\"']+)[\"']", text):
            method = m.group(1).upper()
            path = m.group(2)
            full = norm_route((prefix + path) if path.startswith("/") else "/" + path)
            line = text[: m.start()].count("\n") + 1
            impl.setdefault((method, full), []).append(f"{py.relative_to(root).as_posix()}:{line}")
    return impl


def main() -> int:
    ap = argparse.ArgumentParser(description="Check API contract docs vs implemented routes")
    add_common_args(ap)
    ap.add_argument("--docs-dir", default=None)
    ap.add_argument("--api-dir", default=None)
    args = ap.parse_args()

    root = Path(args.root).resolve()
    docs, api = resolve_dirs(root, args.docs_dir, args.api_dir)
    if not api.is_dir():
        print(f"[error] api dir not found: {api}")
        return 2

    doc_eps = collect_doc_endpoints(docs)
    impl_eps = collect_impl({}, api, root)

    if not doc_eps and not impl_eps:
        print("[n/a] no HTTP API contract found (CLI or service without routes) - "
              "contract check not applicable, not 'clean'")
        return 0

    findings = []
    for (method, path), refs in doc_eps.items():
        if (method, path) not in impl_eps:
            findings.append({
                "severity": "major", "rule": "C-F/EV-06",
                "message": f"documented endpoint {method} {path} has no implementation",
                "file": refs[0], "line": "",
            })
    for (method, path), locs in impl_eps.items():
        if (method, path) not in doc_eps:
            findings.append({
                "severity": "minor", "rule": "C-F/EV-06",
                "message": f"implemented route {method} {path} is not documented in {docs.name}/",
                "file": locs[0], "line": "",
            })

    findings = [f for f in findings if not HEALTH_RE.search(f["message"])]
    findings.sort(key=lambda f: 0 if f["severity"] == "blocking" else 1 if f["severity"] == "major" else 2)
    summary = {
        "docs_dir": str(docs.relative_to(root)) if docs.is_dir() else str(docs),
        "api_dir": str(api.relative_to(root)),
        "doc_endpoints": len(doc_eps),
        "impl_routes": len(impl_eps),
        "doc_only": len([f for f in findings if "no implementation" in f["message"]]),
        "impl_only": len([f for f in findings if "not documented" in f["message"]]),
    }
    return emit("api-contract", filter_severity(findings, args.severity_min), summary, args.json)


if __name__ == "__main__":
    main_guard(main)
