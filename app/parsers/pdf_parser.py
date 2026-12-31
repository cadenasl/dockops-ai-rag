import pymupdf

from app.schemas.document import ExtractedPage
from app.parsers.exceptions import (
    InvalidDocumentError,
    EncryptedDocumentError,
    NoExtractableTextError,
)


class PDFParser:

    def parse(self, content: bytes) -> list[ExtractedPage]:

        if not content:
            raise InvalidDocumentError(
                "No content provided for the PDF document."
            )

        extracted_pages: list[ExtractedPage] = []

        try:
            with pymupdf.open(
                stream=content,
                filetype="pdf",
            ) as doc:
        
                if not doc.is_pdf:
                    raise InvalidDocumentError(
                        "The provided document is not a PDF."
                    )

                if doc.needs_pass:
                    raise EncryptedDocumentError(
                        "The PDF document requires a password."
                    )

                for page_index in range(len(doc)):
                    page = doc.load_page(page_index)
                    page_number = page_index + 1
                    text = page.get_text()

                    if not isinstance(text, str):
                        raise TypeError(
                            "Expected PDF extraction to return a string"
                        )

                    text = text.strip()

                    if not text:
                        continue

                    extracted_pages.append(
                        ExtractedPage(
                            page_number=page_number,
                            text=text,
                        )
                    )

        except pymupdf.FileDataError as exc:
            raise InvalidDocumentError(
                "The provided document is not a valid PDF."
            ) from exc

        if not extracted_pages:
            raise NoExtractableTextError(
                "No extractable text found in the PDF document."
            )

        return extracted_pages