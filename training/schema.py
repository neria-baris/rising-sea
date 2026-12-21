"""Shared contracts of the pipeline. Every module codes against these types and interfaces; see ARCHITECTURE.md.

Python 3.9, standard library only. Records, proposals and verdicts are stored as JSONL, one object per line.
"""
import dataclasses
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Protocol, Tuple, Type, TypeVar

ROOT = Path(__file__).resolve().parent.parent
CONFIG = json.loads((ROOT / "training" / "config.json").read_text(encoding="utf-8"))


@dataclass
class Record:
    id: str
    work: str
    author: str
    group: str
    situation: str
    reference: str
    examples: List[str]
    nonexamples: List[str]
    forbidden_terms: List[str] = field(default_factory=list)
    old_notion: str = ""
    term: str = ""
    page: Optional[str] = None
    move: str = ""
    guiding_question: str = ""
    split: str = "train"          # "train" | "test" | "ood"
    flags: Dict[str, object] = field(default_factory=dict)  # set by filters: {"recalled": bool, "underspecified": bool}


@dataclass
class Proposal:
    record_id: str
    model: str
    sample_idx: int
    raw: str
    analysis: str = ""
    definition: str = ""
    parse_ok: bool = False


@dataclass
class Verdict:
    record_id: str
    sample_idx: int
    reward: float                 # 0..1
    passed: bool
    stages: Dict[str, object] = field(default_factory=dict)  # {"v1": {...}, "v2": {...}, "v3": {...}}
    escalations: int = 0
    cost: float = 0.0


def parse_proposal(raw: str, record_id: str, model: str, sample_idx: int) -> Proposal:
    """Parse the policy output format <analysis>...</analysis><definition>...</definition>."""
    a = re.search(r"<analysis>(.*?)</analysis>", raw, re.S)
    d = re.search(r"<definition>(.*?)</definition>", raw, re.S)
    return Proposal(record_id, model, sample_idx, raw, a.group(1).strip() if a else "",
                    d.group(1).strip() if d else "", bool(d and d.group(1).strip()))


class Judge(Protocol):
    def decide(self, question: str, options: List[str]) -> Tuple[str, float]:
        """Pick one of options; return (label, confidence in 0..1)."""

    def grade(self, prompt: str) -> dict:
        """Free-form grading call that returns a JSON object."""


class Policy(Protocol):
    name: str

    def generate(self, prompts: List[str], n: int) -> List[List[str]]:
        """n raw completions for each prompt."""


T = TypeVar("T")


def read_jsonl(path, cls: Type[T]) -> List[T]:
    names = {f.name for f in dataclasses.fields(cls)}
    out = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            obj = json.loads(line)
            out.append(cls(**{k: v for k, v in obj.items() if k in names}))
    return out


def write_jsonl(path, items: Iterable) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        for it in items:
            fh.write(json.dumps(dataclasses.asdict(it) if dataclasses.is_dataclass(it) else it, ensure_ascii=False) + "\n")
