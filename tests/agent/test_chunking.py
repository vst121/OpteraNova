from datetime import UTC, datetime

import pytest

from opteranova.agent import SourceChunker
from opteranova.ingestion.models import SourceContent, SourceType

def make_source(content: str) -> SourceContent:
    return SourceContent(id="source_1", assessment_id="assessment_1", source_type=SourceType.DOCUMENT,
        source_reference="document:test.txt", title="Test", content=content, retrieved_at=datetime.now(UTC))

def test_chunking_preserves_provenance_and_pdf_page_location():
    context = SourceChunker(max_characters=30, overlap_characters=5).chunk(make_source("[Page 1]\nFirst page content.\n[Page 2]\nSecond page content."))
    assert context.source_id == "source_1"
    assert {chunk.location for chunk in context.chunks} == {"page 1", "page 2"}
    assert all(chunk.source_id == "source_1" and chunk.assessment_id == "assessment_1" for chunk in context.chunks)

def test_chunking_bounds_text_and_rejects_empty_source():
    context = SourceChunker(max_characters=20, overlap_characters=2).chunk(make_source("word " * 20))
    assert all(len(chunk.content) <= 20 for chunk in context.chunks)
    with pytest.raises(ValueError, match="no chunkable"):
        SourceChunker().chunk(make_source("x").model_copy(update={"content": "   "}))

def test_invalid_chunker_configuration_is_rejected():
    with pytest.raises(ValueError): SourceChunker(max_characters=10, overlap_characters=10)
