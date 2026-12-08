"""Codebase indexing, PR diff security review, and HITL-gated patch proposals."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
import re
from typing import Dict, List


SECURITY_RULES = [
    ("high", "hardcoded_secret", re.compile(r"(api_key|secret|password)\s*=\s*['\"][^'\"]{6,}['\"]", re.I)),
    ("high", "unsafe_eval", re.compile(r"\beval\s*\(")),
    ("medium", "bare_except", re.compile(r"^\+\s*except\s*:", re.M)),
]


@dataclass
class PatchProposal:
    patch_id: str
    target_file: str
    description: str
    diff: str
    approved: bool = False


class CodebaseAutopilot:
    def __init__(self) -> None:
        self.files: Dict[str, str] = {}
        self.proposals: Dict[str, PatchProposal] = {}

    def index_file(self, path: str, content: str) -> None:
        self.files[path] = content

    def search(self, query: str, top_k: int = 3) -> List[Dict[str, object]]:
        q_toks = set(re.findall(r"[a-z0-9_]+", query.lower()))
        hits: List[Dict[str, object]] = []
        for path, text in self.files.items():
            f_toks = Counter(re.findall(r"[a-z0-9_]+", text.lower()))
            score = sum(f_toks[t] for t in q_toks if t in f_toks)
            if score > 0:
                hits.append({"path": path, "score": score})
        hits.sort(key=lambda x: x["score"], reverse=True)
        return hits[:top_k]

    @staticmethod
    def review_diff(diff_text: str) -> List[Dict[str, str]]:
        return [
            {"severity": sev, "rule": rule}
            for sev, rule, rx in SECURITY_RULES
            if rx.search(diff_text)
        ]

    def propose_patch(self, patch_id: str, target_file: str, description: str, diff: str) -> PatchProposal:
        prop = PatchProposal(patch_id=patch_id, target_file=target_file, description=description, diff=diff)
        self.proposals[patch_id] = prop
        return prop

    def approve_patch(self, patch_id: str) -> PatchProposal:
        if patch_id not in self.proposals:
            raise KeyError(f"Unknown patch_id: {patch_id}")
        self.proposals[patch_id].approved = True
        return self.proposals[patch_id]
