from .coordinator import ExtractionCoordinator
from .chunking import SourceChunker
from opteranova.llm import LLMSettings, create_llm_client

def create_extraction_coordinator(*, settings: LLMSettings | None = None, chunker: SourceChunker | None = None) -> ExtractionCoordinator:
    """Create the extraction pipeline from configured provider settings."""
    resolved = settings or LLMSettings.from_env()
    return ExtractionCoordinator(create_llm_client(resolved), chunker=chunker)
