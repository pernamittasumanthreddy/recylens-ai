"""Static compliance scanner enforcing RecycLens AI Zero External API policy."""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCAN_DIRS = ["backend", "ml_engine", "frontend/src"]
EXTS = {".py", ".ts", ".tsx", ".js", ".jsx"}
SKIP_DIRS = {"node_modules", "__pycache__", "dist", "migrations", "datasets", "trained_models"}

FORBIDDEN_PATTERNS = [
    r"api\.openai\.com",
    r"generativelanguage\.googleapis\.com",
    r"api\.anthropic\.com",
    r"vision\.googleapis\.com",
    r"maps\.googleapis\.com",
    r"rekognition",
    r"import\s+openai",
    r"import\s+anthropic",
    r"api-inference\.huggingface\.co",
]


def scan() -> list[tuple[str, int, str]]:
    hits: list[tuple[str, int, str]] = []
    compiled = [re.compile(p, re.IGNORECASE) for p in FORBIDDEN_PATTERNS]
    for sub in SCAN_DIRS:
        base = ROOT / sub
        if not base.exists():
            continue
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for fn in filenames:
                fp = Path(dirpath) / fn
                if fp.suffix.lower() not in EXTS:
                    continue
                rel = str(fp.relative_to(ROOT))
                with open(fp, "r", encoding="utf-8", errors="ignore") as fh:
                    for idx, line in enumerate(fh, 1):
                        for rx in compiled:
                            if rx.search(line):
                                hits.append((rel, idx, rx.pattern))
    return hits


def main() -> None:
    hits = scan()
    if hits:
        print("ZERO-API POLICY VIOLATIONS DETECTED:")
        for rel, line_no, pat in hits:
            print(f"  {rel}:{line_no} matched {pat}")
        sys.exit(1)
    print("PASS: Zero external cloud/AI API references detected across backend, ml_engine, and frontend/src.")


if __name__ == "__main__":
    main()
