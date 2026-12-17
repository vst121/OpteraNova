from pathlib import Path

import pytest
from docx import Document

from opteranova.ingestion.processing import DocumentProcessor, WebsiteProcessor


def test_text_and_markdown_documents_are_processed(tmp_path: Path):
    path = tmp_path / "notes.md"
    path.write_text("# Heading\n\nUseful business text", encoding="utf-8")

    result = DocumentProcessor().process(path)

    assert result.filename == "notes.md"
    assert result.media_type == "text/markdown"
    assert "Useful business text" in result.content


def test_docx_document_is_processed(tmp_path: Path):
    path = tmp_path / "brief.docx"
    document = Document()
    document.add_heading("Company brief", level=1)
    document.add_paragraph("Manufacturing capabilities")
    document.save(path)

    result = DocumentProcessor().process(path)

    assert result.filename == "brief.docx"
    assert "Manufacturing capabilities" in result.content


def test_empty_and_unsupported_documents_are_rejected(tmp_path: Path):
    empty = tmp_path / "empty.txt"
    empty.write_text("   ", encoding="utf-8")
    with pytest.raises(ValueError, match="no extractable text"):
        DocumentProcessor().process(empty)

    unsupported = tmp_path / "data.csv"
    unsupported.write_text("a,b", encoding="utf-8")
    with pytest.raises(ValueError, match="Unsupported"):
        DocumentProcessor().process(unsupported)


def test_malformed_pdf_is_reported(tmp_path: Path):
    path = tmp_path / "broken.pdf"
    path.write_bytes(b"not a pdf")
    with pytest.raises(ValueError, match="Unable to read document"):
        DocumentProcessor().process(path)


def test_website_processor_extracts_text_and_title(monkeypatch):
    class Headers:
        def get_content_charset(self): return "utf-8"
    class Response:
        headers = Headers()
        def geturl(self): return "https://example.com/final"
        def read(self, size): return b"<html><title>Example</title><nav>Menu</nav><p>Useful text</p><script>bad</script></html>"
    class Opener:
        def open(self, request, timeout): return Response()

    monkeypatch.setattr("opteranova.ingestion.processing.build_opener", lambda: Opener())
    result = WebsiteProcessor().process("https://example.com")

    assert result.title == "Example"
    assert result.content == "Useful text"
    assert str(result.website_url) == "https://example.com/final"


def test_website_processor_rejects_local_urls():
    with pytest.raises(ValueError, match="Private or local"):
        WebsiteProcessor().process("http://127.0.0.1:8000")
