# -*- coding: utf-8 -*-
"""Mechanical check: API handlers that are empty stubs / echo handlers.

Chain role: C-A (claim vs implementation), RED-04 boundary (self-report
evidence). A route handler that only echoes its request body or returns
hardcoded constants proves "skeleton exists", not "feature works".

Read-only, AST-based, never imports or executes target code.

Usage:
  python checks/check_api_stubs.py --root <project> [--api-dir backend/app] [--json]
"""

from __future__ import annotations

import argparse
import ast
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _lib import (SEVERITY_RANK, add_common_args, emit, filter_severity, iter_files,
                  main_guard, read_text)

ROUTE_DECORATORS = {"get", "post", "put", "patch", "delete"}
# constant responses that are legitimate by design
SKIP_NAME_HINT = re.compile(r"(health|ping|readyz?|liveness|metadata|version$)", re.IGNORECASE)
TRIVIAL_NODES = (
    ast.Constant, ast.Dict, ast.List, ast.Tuple, ast.Set,
    ast.BinOp, ast.UnaryOp, ast.Starred,
)


def decorator_route(node) -> str | None:
    for dec in node.decorator_list:
        if isinstance(dec, ast.Call) and isinstance(dec.func, ast.Attribute):
            attr = dec.func.attr.lower()
            if attr in ROUTE_DECORATORS and dec.args and isinstance(dec.args[0], ast.Constant):
                return f"{attr.upper()} {dec.args[0].value}"
    return None


def params_of(node) -> set[str]:
    return {a.arg for a in node.args.args + node.args.kwonlyargs}


def has_spread(node: ast.AST) -> bool:
    for sub in ast.walk(node):
        if isinstance(sub, ast.Dict) and any(k is None for k in sub.keys):
            return True
    return False


def trivial_expression(node: ast.AST, params: set[str]) -> bool:
    """True when the expression contains no calls/attributes/subscripts/loops."""
    for sub in ast.walk(node):
        if isinstance(sub, (ast.Call, ast.Attribute, ast.Subscript, ast.comprehension,
                            ast.Await, ast.Lambda)):
            return False
        if isinstance(sub, ast.Name) and sub.id not in params:
            return False
    return True


def contains_empty_container(node: ast.AST) -> bool:
    for sub in ast.walk(node):
        if isinstance(sub, (ast.List, ast.Tuple, ast.Set)) and not sub.elts:
            return True
        if isinstance(sub, ast.Dict) and not sub.keys:
            return True
    return False


def uses_params(node: ast.AST, params: set[str]) -> bool:
    return any(isinstance(sub, ast.Name) and sub.id in params for sub in ast.walk(node))


def classify(node, params) -> str:
    """Return 'echo' | 'empty' | 'constant' | 'pass' | '' (real logic)."""
    stmts = [s for s in node.body
             if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant)
                     and isinstance(s.value.value, str))]
    if not stmts:
        return "pass"
    if len(stmts) != 1 or not isinstance(stmts[0], ast.Return) or stmts[0].value is None:
        return ""
    ret = stmts[0].value
    if not trivial_expression(ret, params):
        return ""
    if has_spread(ret):
        return "echo"
    if contains_empty_container(ret):
        return "empty"
    if uses_params(ret, params):
        return "echo"
    return "constant"


def main() -> int:
    ap = argparse.ArgumentParser(description="Detect stub / echo API handlers")
    add_common_args(ap)
    ap.add_argument("--api-dir", default=None)
    ap.add_argument("--max-rows", type=int, default=12, help="max finding rows to print")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    api = Path(args.api_dir) if args.api_dir else None
    if api is None:
        for cand in [root / "backend" / "app", root / "app", root / "src", root]:
            if (cand / "api").is_dir() or (cand / "main.py").exists():
                api = cand
                break
    api = api or root
    if not api.is_dir():
        print(f"[error] api dir not found: {api}")
        return 2

    findings = []
    total_routes = 0
    for py in iter_files(api, {".py"}):
        text = read_text(py)
        try:
            tree = ast.parse(text)
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            route = decorator_route(node)
            if not route:
                continue
            if SKIP_NAME_HINT.search(node.name) or SKIP_NAME_HINT.search(route):
                continue
            total_routes += 1
            kind = classify(node, params_of(node))
            if not kind:
                continue
            sev = "major" if kind in {"echo", "empty"} else "minor"
            findings.append({
                "severity": sev, "rule": "C-A/RED-04",
                "message": f"route handler is a {kind} stub: {route} {node.name}()",
                "file": py.relative_to(root).as_posix(), "line": node.lineno,
            })

    if total_routes == 0:
        print("[n/a] no HTTP route handlers found (CLI or non-web project) - "
              "stub check not applicable, not 'clean'")
        return 0

    counts = {"echo": 0, "empty": 0, "constant": 0}
    for f in findings:
        for kind in counts:
            if f" {kind} stub" in f["message"]:
                counts[kind] += 1
    findings.sort(key=lambda f: SEVERITY_RANK.get(f["severity"], 0), reverse=True)
    summary = {
        "api_dir": str(api.relative_to(root)),
        "route_handlers": total_routes,
        "stub_handlers": len(findings),
        "echo_stubs": counts["echo"],
        "empty_stubs": counts["empty"],
        "constant_stubs": counts["constant"],
    }
    return emit("api-stubs", filter_severity(findings, args.severity_min), summary, args.json,
                max_rows=args.max_rows)


if __name__ == "__main__":
    main_guard(main)
