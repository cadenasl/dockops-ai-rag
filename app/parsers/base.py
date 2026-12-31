from typing import Protocol

from app.schemas.document import ExtractedPage


class DocumentParser(Protocol):

    def parse(self, content: bytes) -> list[ExtractedPage]:
        ...