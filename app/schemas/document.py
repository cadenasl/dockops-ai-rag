from pydantic import BaseModel, Field


class ExtractedPage(BaseModel):
    page_number: int = Field(ge=1)
    text: str = ""
    tables: list[ExtractedTable] = Field(default_factory=list)
class ExtractedTable(BaseModel):
    table_index: int = Field(ge=0)
    markdown: str = Field(min_length=1)