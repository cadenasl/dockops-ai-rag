
import pymupdf

from app.schemas.document import ExtractedPage, ExtractedTable
from app.parsers.exceptions import (
    InvalidDocumentError,
    EncryptedDocumentError,
    NoExtractableTextError,
)


class PDFParser:
    def _extract_tables(self, page) -> tuple[list[ExtractedTable], list[pymupdf.Rect]]:
        extracted_tables:list[ExtractedTable] = []
        table_rectangles: list[pymupdf.Rect] = []
    
        # TODO: Find tables
        table_finder = page.find_tables()
        for table_index,table in enumerate(table_finder.tables):
            markdown = table.to_markdown().strip()
            if not markdown:
                continue

            extracted_tables.append(
                ExtractedTable(
                    table_index=table_index,
                    markdown=markdown
                )
            )
            table_rectangles.append(pymupdf.Rect(table.bbox))

        return extracted_tables, table_rectangles
    def _extract_text_outside_tables(
        self,
        page: pymupdf.Page,
        table_rectangles: list[pymupdf.Rect],
    ) -> str:
        # TODO: Extract words
        if not table_rectangles:
            text = page.get_text()
            if not isinstance(text, str):
                raise TypeError(
                    "Expected PDF extraction to return a string"
                )
            return text.strip()
        lines:dict[tuple[int, int], list[str]] = {}
        words = page.get_text("words")
        for word in words:
            x0, y0, x1, y1, text, block_no, line_no, word_no = word
            if not (
                isinstance(x0, (int, float))
                and isinstance(y0, (int, float))
                and isinstance(x1, (int, float))
                and isinstance(y1, (int, float))
    ):
                raise TypeError("Expected numeric word coordinates")
            center=pymupdf.Point((x0 + x1) / 2, (y0 + y1) / 2)
            inside_table=any(rect.contains(center) for rect in table_rectangles)
            if inside_table:
                continue
            if not isinstance(block_no, int) or not isinstance(line_no, int):
                raise TypeError("Expected integer block and line numbers")
            key = (block_no, line_no)
            lines.setdefault(key, []).append(text)
        return "\n".join(
        " ".join(words)
        for words in lines.values()
    ).strip()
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

                for page_index in range(doc.page_count): 
                    page = doc.load_page(page_index)
                    page_number = page_index + 1
                    tables, table_rectangles = self._extract_tables(page)
                    text = self._extract_text_outside_tables(
                        page,
                        table_rectangles,
                             )

                    if not isinstance(text, str):
                        raise TypeError(
                            "Expected PDF extraction to return a string"
                        )
                    if not text and not tables:
                        continue

                    extracted_pages.append(
                        ExtractedPage(
                            page_number=page_number,
                            text=text,
                            tables=tables,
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