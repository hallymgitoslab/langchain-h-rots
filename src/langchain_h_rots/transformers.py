"""Adapt H-ROTS HTML table conversion to LangChain documents."""

import asyncio
from collections.abc import Sequence
from typing import Any, Literal

from bs4 import BeautifulSoup
from h_rots import convert
from langchain_core.documents import Document
from langchain_core.documents.transformers import BaseDocumentTransformer

Mode = Literal["fullpath", "compact"]

# Add boundaries for blocks without splitting adjacent inline text nodes.
_BLOCK_TAGS = (
    "address", "article", "aside", "blockquote", "div", "dl", "dt", "dd",
    "fieldset", "figcaption", "figure", "footer", "form", "h1", "h2", "h3",
    "h4", "h5", "h6", "header", "hr", "li", "main", "nav", "ol", "p",
    "pre", "section", "ul",
)


class HROTSTransformer(BaseDocumentTransformer):
    """Transform HTML tables into semantic text before splitting or indexing.

    Documents without tables are returned unchanged. Documents with tables
    become plain text; each top-level table is converted by H-ROTS, including
    any supported nested tables. Visible surrounding text and document order
    are retained, but HTML markup and exact source whitespace are not.

    Args:
        mode: H-ROTS serialization mode, either fullpath or compact.
    """

    def __init__(self, mode: Mode = "fullpath") -> None:
        if mode not in ("fullpath", "compact"):
            raise ValueError("mode must be 'fullpath' or 'compact'")
        self.mode: Mode = mode

    def transform_documents(
        self, documents: Sequence[Document], **kwargs: Any
    ) -> list[Document]:
        """Return one document per input, preserving IDs and metadata values."""
        return [self._transform_document(document) for document in documents]

    async def atransform_documents(
        self, documents: Sequence[Document], **kwargs: Any
    ) -> list[Document]:
        """Run the synchronous CPU-only transformation in a worker thread."""
        return await asyncio.to_thread(
            self.transform_documents, documents, **kwargs
        )

    def _transform_document(self, document: Document) -> Document:
        # Fast path for ordinary text; HTML parsing can alter literal markup.
        if "<table" not in document.page_content.lower():
            return document

        soup = BeautifulSoup(document.page_content, "html.parser")
        tables = [
            table for table in soup.find_all("table")
            if table.find_parent("table") is None
        ]
        if not tables:
            return document

        for table in tables:
            text = convert(str(table), mode=self.mode)
            # Avoid dropping visible cell text if a structure yields no records.
            if not text.strip():
                text = table.get_text(separator=" ", strip=True)
            table.replace_with(soup.new_string("\n\n" + text + "\n\n"))

        for tag in soup.find_all(["script", "style", "template", "head"]):
            tag.decompose()
        for tag in soup.find_all("br"):
            tag.replace_with(soup.new_string("\n"))
        for tag in soup.find_all(_BLOCK_TAGS):
            tag.insert_before(soup.new_string("\n"))
            tag.append(soup.new_string("\n"))

        return document.model_copy(
            update={
                "page_content": soup.get_text().strip(),
                "metadata": dict(document.metadata),
            }
        )
