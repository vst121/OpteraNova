"""Lightweight, safe source processing for the ingestion boundary."""
from __future__ import annotations

import ipaddress
import socket
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlparse
from urllib.request import Request, build_opener

from opteranova.ingestion.document_content import DocumentContent
from opteranova.ingestion.website_content import WebsiteContent


class _TextParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self.title: list[str] = []
        self._skip = 0
        self._in_title = False
    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"script", "style", "nav", "footer", "header", "aside"}: self._skip += 1
        if tag == "title": self._in_title = True
        if tag in {"p", "div", "li", "h1", "h2", "h3", "br"} and not self._skip: self.parts.append("\n")
    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style", "nav", "footer", "header", "aside"}: self._skip = max(0, self._skip - 1)
        if tag == "title": self._in_title = False
    def handle_data(self, data: str) -> None:
        if self._in_title: self.title.append(data)
        elif not self._skip: self.parts.append(data)


class DocumentProcessor:
    _types = {".txt": "text/plain", ".md": "text/markdown", ".markdown": "text/markdown", ".pdf": "application/pdf", ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document"}
    def process(self, path: str | Path, media_type: str | None = None) -> DocumentContent:
        p = Path(path)
        if not p.is_file(): raise ValueError(f"Document does not exist: {p}")
        suffix = p.suffix.lower()
        if suffix not in self._types: raise ValueError(f"Unsupported document type: {suffix or 'unknown'}")
        try:
            if suffix in {".txt", ".md", ".markdown"}: text = p.read_text(encoding="utf-8")
            elif suffix == ".pdf":
                from pypdf import PdfReader
                pages = [page.extract_text() or "" for page in PdfReader(str(p)).pages]
                text = "\n\n".join(f"[Page {i + 1}]\n{value}" for i, value in enumerate(pages))
            else:
                from docx import Document
                text = "\n\n".join(x.text for x in Document(str(p)).paragraphs)
        except Exception as exc:
            raise ValueError(f"Unable to read document '{p.name}': {exc}") from exc
        if not text.strip(): raise ValueError(f"Document '{p.name}' contains no extractable text")
        return DocumentContent(filename=p.name, content=text, media_type=media_type or self._types[suffix])


class WebsiteProcessor:
    def __init__(self, timeout: float = 10.0, max_bytes: int = 2_000_000) -> None:
        self.timeout, self.max_bytes = timeout, max_bytes
    def _validate(self, url: str) -> None:
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname: raise ValueError("Only HTTP and HTTPS URLs are allowed")
        try:
            for family, _, _, _, address in socket.getaddrinfo(parsed.hostname, None):
                ip = ipaddress.ip_address(address[0])
                if ip.is_private or ip.is_loopback or ip.is_link_local: raise ValueError("Private or local destinations are not allowed")
        except socket.gaierror as exc: raise ValueError(f"Unable to resolve website host: {parsed.hostname}") from exc
    def process(self, url: str) -> WebsiteContent:
        self._validate(url)
        opener = build_opener()
        try:
            response = opener.open(Request(url, headers={"User-Agent": "OpteraNova/0.1"}), timeout=self.timeout)
            final_url = response.geturl(); self._validate(final_url)
            raw = response.read(self.max_bytes + 1)
            if len(raw) > self.max_bytes: raise ValueError("Website response exceeds the size limit")
            parser = _TextParser(); parser.feed(raw.decode(response.headers.get_content_charset() or "utf-8", errors="replace"))
        except ValueError: raise
        except Exception as exc: raise ValueError(f"Unable to fetch website: {exc}") from exc
        text = " ".join(" ".join(parser.parts).split())
        if not text: raise ValueError("Website contains no extractable text")
        return WebsiteContent(website_url=final_url, content=text, title=" ".join(parser.title).strip() or None)
