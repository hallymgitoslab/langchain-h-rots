import asyncio

import pytest
from h_rots import convert
from langchain_core.documents import Document
from langchain_core.documents.transformers import BaseDocumentTransformer

from langchain_h_rots import HROTSTransformer

TABLE = """<table>
<thead><tr><th rowspan="2">Department</th><th colspan="2">2026</th></tr>
<tr><th>Applications</th><th>Admissions</th></tr></thead>
<tbody><tr><th>Computer Science</th><td>120</td><td>40</td></tr></tbody>
</table>"""

NESTED = """<table><tr><th>Student</th><td>
<table><tr><th>Subject</th><td>AI</td></tr></table>
</td></tr></table>"""


@pytest.mark.parametrize("mode", ["fullpath", "compact"])
def test_delegates_to_public_h_rots_api(mode):
    transformer = HROTSTransformer(mode=mode)
    assert isinstance(transformer, BaseDocumentTransformer)
    result = transformer.transform_documents([Document(page_content=TABLE)])
    expected = convert(TABLE, mode=mode).strip()
    assert expected
    assert result[0].page_content == expected


def test_preserves_document_id_metadata_and_input():
    original = Document(id="doc-1", page_content=TABLE,
                        metadata={"source": "example.html", "page": 1})
    transformed = HROTSTransformer().transform_documents([original])[0]
    assert transformed.id == original.id
    assert transformed.metadata == original.metadata
    assert transformed.metadata is not original.metadata
    assert transformed is not original
    assert original.page_content == TABLE


def test_no_table_documents_and_empty_input():
    docs = [Document(page_content="A < B & C"),
            Document(page_content="<p>ordinary HTML</p>"),
            Document(page_content="")]
    transformer = HROTSTransformer()
    assert transformer.transform_documents(docs) == docs
    assert transformer.transform_documents([]) == []


def test_multiple_tables_and_surrounding_text():
    second = TABLE.replace("Computer Science", "Mathematics")
    html = "<h1>Report</h1><p>Before <b>the</b> table.</p>" + TABLE
    html += "<p>Between tables.</p>" + second + "<p>After tables.</p>"
    result = HROTSTransformer().transform_documents(
        [Document(page_content=html)]
    )[0].page_content
    expected = ["Report", "Before the table.", convert(TABLE).strip(),
                "Between tables.", convert(second).strip(), "After tables."]
    assert all(part in result for part in expected)
    assert [result.index(part) for part in expected] == sorted(
        result.index(part) for part in expected
    )
    assert "<table" not in result


@pytest.mark.parametrize("mode", ["fullpath", "compact"])
def test_nested_tables_converted_only_once(mode):
    actual = HROTSTransformer(mode).transform_documents(
        [Document(page_content=NESTED)]
    )[0].page_content
    assert actual == convert(NESTED, mode=mode).strip()


def test_captions_follow_upstream():
    html = TABLE.replace("<table>", "<table><caption>Admissions</caption>")
    actual = HROTSTransformer().transform_documents(
        [Document(page_content=html)]
    )[0].page_content
    assert actual == convert(html).strip()


def test_preserves_batch_order_and_async_parity():
    docs = [Document(id="1", page_content=TABLE),
            Document(id="2", page_content="Plain text")]
    transformer = HROTSTransformer("compact")
    sync = transformer.transform_documents(docs)
    async_result = asyncio.run(transformer.atransform_documents(docs))
    assert async_result == sync
    assert [doc.id for doc in async_result] == ["1", "2"]


def test_invalid_mode():
    with pytest.raises(ValueError, match="mode"):
        HROTSTransformer("invalid")


def test_empty_conversion_fallback(monkeypatch):
    monkeypatch.setattr("langchain_h_rots.transformers.convert",
                        lambda html, mode: "")
    doc = Document(page_content="<table><tr><td>value</td></tr></table>")
    assert HROTSTransformer().transform_documents([doc])[0].page_content == "value"


def test_unscoped_dynamic_headers_under_rowspan():
    html = """<table>
      <thead><tr><th>Server</th><th>CPU</th><th>Memory</th></tr></thead>
      <tbody>
        <tr><th rowspan="3">Server A</th><td>16 cores</td><td>64 GB</td></tr>
        <tr><th>Storage</th><th>Network</th></tr>
        <tr><td>2 TB</td><td>10 Gbps</td></tr>
      </tbody>
    </table>"""
    actual = HROTSTransformer(mode="fullpath").transform_documents(
        [Document(page_content=html)]
    )[0].page_content
    assert "CPU: 16 cores" in actual
    assert "Memory: 64 GB" in actual
    assert "Storage: 2 TB" in actual
    assert "Network: 10 Gbps" in actual
    assert "CPU: Storage" not in actual
    assert "Memory: Network" not in actual
