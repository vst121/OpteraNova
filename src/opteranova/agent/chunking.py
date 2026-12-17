from __future__ import annotations

import re
from uuid import uuid4

from opteranova.ingestion.models import SourceContent
from .source_context import SourceChunk, SourceContext

class SourceChunker:
    """Create bounded, provenance-preserving chunks without semantic inference."""
    def __init__(self, max_characters: int = 4000, overlap_characters: int = 400) -> None:
        if max_characters <= 0: raise ValueError("max_characters must be positive")
        if overlap_characters < 0 or overlap_characters >= max_characters: raise ValueError("overlap must be smaller than max_characters")
        self.max_characters, self.overlap_characters = max_characters, overlap_characters

    def chunk(self, source: SourceContent) -> SourceContext:
        sections = self._sections(source.content)
        chunks: list[SourceChunk] = []
        for section_index, (location, text) in enumerate(sections):
            start = 0
            while start < len(text):
                end = min(start + self.max_characters, len(text))
                if end < len(text):
                    boundary = max(text.rfind("\n", start, end), text.rfind(". ", start, end))
                    if boundary > start + self.max_characters // 2: end = boundary + (1 if text[boundary] == "." else 0)
                value = text[start:end].strip()
                if value:
                    chunks.append(SourceChunk(id=f"chunk_{uuid4().hex}", source_id=source.id, assessment_id=source.assessment_id, source_type=source.source_type, source_reference=source.source_reference, title=source.title, content=value, location=location or f"section {section_index + 1}", retrieved_at=source.retrieved_at))
                if end >= len(text): break
                start = max(end - self.overlap_characters, start + 1)
        if not chunks: raise ValueError("Source contains no chunkable content")
        return SourceContext(source_id=source.id, assessment_id=source.assessment_id, source_type=source.source_type, source_reference=source.source_reference, title=source.title, chunks=chunks)

    @staticmethod
    def _sections(content: str) -> list[tuple[str | None, str]]:
        matches = list(re.finditer(r"\[Page\s+(\d+)\]\s*", content, flags=re.IGNORECASE))
        if not matches: return [(None, content)]
        sections = []
        for index, match in enumerate(matches):
            end = matches[index + 1].start() if index + 1 < len(matches) else len(content)
            sections.append((f"page {match.group(1)}", content[match.end():end]))
        return sections
