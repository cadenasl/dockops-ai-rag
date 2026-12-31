class DocumentParserError(Exception):
    pass


class InvalidDocumentError(DocumentParserError):
    pass


class EncryptedDocumentError(DocumentParserError):
    pass


class NoExtractableTextError(DocumentParserError):
    pass