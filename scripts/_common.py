"""Shared helpers for the pm-for-sdlc scripts (stdlib-only, Python 3.8+).

Provides:
  - CSV path resolution: bundled data/ first (portable), then a Research/ fallback.
  - load_csv: csv -> list[dict] (handles quoted multiline fields).
  - load_clusters: the 34-cluster SDLC taxonomy keyed by cluster id and by folded task id.
  - tokenize / char_shingles / jaccard: light text utilities for the text scripts.

No third-party dependencies. The skill vendors frozen copies under data/ so every
script runs self-contained regardless of where the repo is checked out.
"""
from __future__ import annotations

import csv
import os
import re
import sys
from typing import Dict, List, Optional

# Canonical source CSVs (vendored under data/; a Research/ copy is used if fresher).
TASK_CSV_NAME = "pm_microtask_database.csv"     # 222 classic T-/O- tasks
CLUSTER_CSV_NAME = "sdlc_clusters.csv"          # 34-cluster taxonomy + stamps


def skill_root() -> str:
    """The pm-for-sdlc/ directory (parent of scripts/)."""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def bundled_path(name: str) -> str:
    """Path to a vendored file under the skill's data/ directory."""
    return os.path.join(skill_root(), "data", name)


def _candidate_starts(start: Optional[str]) -> List[str]:
    starts = []
    if start:
        starts.append(os.path.abspath(start))
    starts.append(os.path.dirname(os.path.abspath(__file__)))  # scripts/
    starts.append(os.getcwd())
    return starts


def find_research_dir(start: Optional[str] = None) -> Optional[str]:
    """Walk upward from plausible roots to find a dir containing Research/<task csv>."""
    seen = set()
    for base in _candidate_starts(start):
        cur = base
        while cur and cur not in seen:
            seen.add(cur)
            if os.path.isfile(os.path.join(cur, "Research", TASK_CSV_NAME)):
                return os.path.join(cur, "Research")
            parent = os.path.dirname(cur)
            if parent == cur:
                break
            cur = parent
    return None


def resolve_csv(explicit: Optional[str], default_name: str) -> str:
    """Resolve a CSV path: explicit override -> bundled data/ -> Research/ fallback."""
    if explicit:
        if not os.path.isfile(explicit):
            raise FileNotFoundError(f"CSV not found: {explicit}")
        return explicit
    bundled = bundled_path(default_name)
    if os.path.isfile(bundled):
        return bundled
    research = find_research_dir()
    if research is not None:
        path = os.path.join(research, default_name)
        if os.path.isfile(path):
            return path
    raise FileNotFoundError(
        f"Could not find {default_name} in bundled data/ or Research/. "
        "Pass an explicit path (e.g. --csv)."
    )


def load_csv(path: str) -> List[Dict[str, str]]:
    """Load a CSV into a list of dict rows (utf-8, handles quoted multiline fields)."""
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def load_clusters(explicit: Optional[str] = None) -> Dict[str, Dict[str, str]]:
    """Load the SDLC cluster taxonomy keyed by UPPER cluster id (e.g. 'SDLC-04').

    Returns {} if the file is absent (callers degrade gracefully to per-task data).
    """
    try:
        path = resolve_csv(explicit, CLUSTER_CSV_NAME)
    except FileNotFoundError:
        return {}
    return {(r.get("cluster_id") or "").strip().upper(): r for r in load_csv(path)}


def cluster_for_task(task_id: str, clusters: Dict[str, Dict[str, str]]) -> Optional[Dict[str, str]]:
    """Find the cluster whose semicolon-delimited fold_ids contains this task id."""
    want = (task_id or "").strip().upper()
    if not want:
        return None
    for row in clusters.values():
        folds = {f.strip().upper() for f in (row.get("fold_ids") or "").split(";") if f.strip()}
        if want in folds:
            return row
    return None


_WORD_RE = re.compile(r"[a-z0-9]+")

# Small stoplist so keyword scoring focuses on signal words.
STOPWORDS = frozenset(
    """a an the of to and or for in on with without into from by as is are be this that
    it its at vs your you our we their how what when which who whom run build write make
    set design new use using used per not no do does done can could should would""".split()
)


def tokenize(text: str, drop_stop: bool = True) -> List[str]:
    """Lowercase word tokens; optionally drop common stopwords."""
    toks = _WORD_RE.findall((text or "").lower())
    if drop_stop:
        toks = [t for t in toks if t not in STOPWORDS and len(t) > 1]
    return toks


def char_shingles(text: str, k: int = 5) -> set:
    """Character k-shingles of normalized text (for near-dup / Jaccard)."""
    norm = re.sub(r"\s+", " ", (text or "").lower().strip())
    if len(norm) <= k:
        return {norm} if norm else set()
    return {norm[i : i + k] for i in range(len(norm) - k + 1)}


def jaccard(a: set, b: set) -> float:
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    inter = len(a & b)
    union = len(a | b)
    return inter / union if union else 0.0


def eprint(*args, **kwargs) -> None:
    print(*args, file=sys.stderr, **kwargs)
