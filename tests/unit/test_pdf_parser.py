
import pymupdf
import pytest

from app.parsers.exceptions import InvalidDocumentError, EncryptedDocumentError, NoExtractableTextError
from app.parsers.pdf_parser import PDFParser
@pytest.fixture
def parser():
    return PDFParser()

def create_pdf(pages: list[str]) -> bytes:
    with pymupdf.open() as doc:
        for text in pages:
            page = doc.new_page()

            if text:
                page.insert_text((72, 72), text)

        return doc.tobytes()
def encrypting_pdf(pdf_bytes: bytes, password: str) -> bytes:
    with pymupdf.open(stream=pdf_bytes, filetype="pdf") as doc:
        return doc.tobytes(
            encryption=pymupdf.PDF_ENCRYPT_AES_256,
            owner_pw=password,
            user_pw=password,
        )
def test_extract_single_page(parser):
    pdf_bytes = create_pdf(["Hello, world!"])
    pages = parser.parse(pdf_bytes)
    assert [(page.page_number, page.text) for page in pages] == [
        (1, "Hello, world!"),
    ]

def test_extract_multiple_pages(parser):
    pdf_bytes = create_pdf(["Hello, world!", "Goodbye, world!"])
    pages = parser.parse(pdf_bytes)
    assert [(page.page_number, page.text) for page in pages] == [
        (1, "Hello, world!"),
        (2, "Goodbye, world!"),
    ]
    
def test_skip_blank_pages(parser):
    pdf_bytes = create_pdf(["Hello, world!", "", "Goodbye, world!"])
    pages = parser.parse(pdf_bytes)
    assert [(page.page_number, page.text) for page in pages] == [
        (1, "Hello, world!"),
        (3, "Goodbye, world!"),
    ]
def test_strip_whitespace(parser):
    pdf_bytes = create_pdf(["  Hello, world!  "])
    pages = parser.parse(pdf_bytes)
    assert [(page.page_number, page.text) for page in pages] == [
        (1, "Hello, world!"),
    ]
def test_empty_content(parser):
    with pytest.raises(InvalidDocumentError):
        parser.parse(b"")
def test_corrupted_pdf(parser):
    with pytest.raises(InvalidDocumentError):
        pdf_bytes = b"%PDF-1.4 corrupted content"
        parser.parse(pdf_bytes)
def test_encrypted_pdf(parser):
    pdf_bytes = create_pdf(["Hello, world!"])
    encrypted_pdf_bytes = encrypting_pdf(pdf_bytes, "password")
    with pytest.raises(EncryptedDocumentError):
        parser.parse(encrypted_pdf_bytes)
def test_no_extractable_text(parser):
    pdf_bytes = create_pdf([""])
    with pytest.raises(NoExtractableTextError):
        parser.parse(pdf_bytes)
def test_exception_chaining(parser):
    with pytest.raises(InvalidDocumentError) as exc_info:
            pdf_bytes = b"%PDF-1.4 corrupted content"
            parser.parse(pdf_bytes) 
    assert isinstance(exc_info.value.__cause__, pymupdf.FileDataError)
    