"""Authoritative sources registry loader and citation verification."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Dict, List, Set, Tuple

from crisis_sop.config import DATA_DIR
from crisis_sop.models import SourceRecord


CITATION_PATTERN = re.compile(r"\[(SRC-[A-Z0-9-]+)\]")


class SourceRegistry:
    """In-memory index of verified legal, regulatory, and clinical sources."""

    def __init__(self, records: List[SourceRecord]) -> None:
        self._records: Dict[str, SourceRecord] = {r.source_id: r for r in records}

    @classmethod
    def load_default(cls, path: Path | None = None) -> "SourceRegistry":
        registry_path = path or (DATA_DIR / "sources_registry.json")
        raw = json.loads(registry_path.read_text(encoding="utf-8"))
        records = [SourceRecord(**item) for item in raw]
        return cls(records)

    def all_sources(self) -> List[SourceRecord]:
        return list(self._records.values())

    def get(self, source_id: str) -> SourceRecord | None:
        return self._records.get(source_id)

    def contains(self, source_id: str) -> bool:
        return source_id in self._records

    def sources_for_chapter(self, chapter_id: str) -> List[SourceRecord]:
        return [r for r in self._records.values() if chapter_id in r.applicable_chapters]

    def extract_citations(self, text: str) -> List[str]:
        """Return unique [SRC-*] identifiers in order of appearance."""
        seen: Set[str] = set()
        ordered: List[str] = []
        for match in CITATION_PATTERN.finditer(text):
            cid = match.group(1)
            if cid not in seen:
                seen.add(cid)
                ordered.append(cid)
        return ordered

    def verify_citations(
        self, text: str, required_source_ids: List[str]
    ) -> Tuple[List[str], List[str], List[str]]:
        """Verify cited sources in text.

        Returns:
            (cited_valid_ids, missing_required_ids, unknown_cited_ids)
        """
        cited = self.extract_citations(text)
        valid = [cid for cid in cited if self.contains(cid)]
        unknown = [cid for cid in cited if not self.contains(cid)]
        missing = [req for req in required_source_ids if req not in cited]
        return valid, missing, unknown

    def format_bibliography_markdown(self, source_ids: List[str] | None = None) -> str:
        """Render authoritative sources as a markdown reference table."""
        items = (
            [self._records[sid] for sid in source_ids if sid in self._records]
            if source_ids is not None
            else self.all_sources()
        )
        lines = [
            "| Source ID | Authority & Title | Date | Provision / Page | Official URL |",
            "|---|---|---|---|---|",
        ]
        for s in items:
            lines.append(
                f"| `{s.source_id}` | {s.authority} — *{s.title}* | {s.publication_date} | "
                f"{s.provision_or_page} | {s.url} |"
            )
        return "\n".join(lines)
