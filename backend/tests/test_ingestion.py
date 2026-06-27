"""Tests for document ingestion loaders."""

import pytest
from pathlib import Path

from app.ingestion.base_loader import DocumentContent
from app.ingestion.text_loader import TextLoader
from app.ingestion.markdown_loader import MarkdownLoader
from app.ingestion.html_loader import HTMLLoader
from app.ingestion.document_processor import DocumentProcessor


# ---------------------------------------------------------------------------
# DocumentContent dataclass
# ---------------------------------------------------------------------------

class TestDocumentContent:
    def test_page_count_with_pages(self):
        dc = DocumentContent(text="hello", pages=[{"page_number": 1}, {"page_number": 2}])
        assert dc.page_count == 2

    def test_page_count_without_pages(self):
        dc = DocumentContent(text="hello")
        assert dc.page_count == 1

    def test_word_count(self):
        dc = DocumentContent(text="one two three four")
        assert dc.word_count == 4

    def test_empty_text(self):
        dc = DocumentContent(text="")
        assert dc.word_count == 0


# ---------------------------------------------------------------------------
# BaseLoader.can_handle
# ---------------------------------------------------------------------------

class TestBaseLoaderCanHandle:
    def test_text_loader_handles_txt(self):
        assert TextLoader.can_handle("document.txt") is True

    def test_text_loader_rejects_pdf(self):
        assert TextLoader.can_handle("document.pdf") is False

    def test_markdown_loader_handles_md(self):
        assert MarkdownLoader.can_handle("readme.md") is True

    def test_markdown_loader_handles_markdown(self):
        assert MarkdownLoader.can_handle("readme.markdown") is True

    def test_html_loader_handles_html(self):
        assert HTMLLoader.can_handle("page.html") is True

    def test_html_loader_handles_htm(self):
        assert HTMLLoader.can_handle("page.htm") is True

    def test_path_objects(self):
        assert TextLoader.can_handle(Path("dir/file.txt")) is True

    def test_case_insensitive(self):
        assert TextLoader.can_handle("FILE.TXT") is True


# ---------------------------------------------------------------------------
# TextLoader
# ---------------------------------------------------------------------------

class TestTextLoader:
    @pytest.mark.asyncio
    async def test_load(self, tmp_dir):
        file_path = tmp_dir / "test.txt"
        file_path.write_text("Line one\n\nLine two\n\nLine three")
        loader = TextLoader()
        content = await loader.load(file_path)
        assert "Line one" in content.text
        assert content.metadata["file_name"] == "test.txt"
        assert content.page_count >= 1

    @pytest.mark.asyncio
    async def test_extract_metadata(self, tmp_dir):
        file_path = tmp_dir / "meta.txt"
        file_path.write_text("Title Line\nBody text here.")
        loader = TextLoader()
        meta = await loader.extract_metadata(file_path)
        assert meta["file_name"] == "meta.txt"
        assert meta["title"] == "Title Line"

    def test_create_pages_by_paragraphs(self):
        loader = TextLoader()
        text = "Para one.\n\nPara two.\n\nPara three."
        pages = loader._create_pages(text)
        assert len(pages) == 3
        assert pages[0]["page_number"] == 1
        assert pages[2]["page_number"] == 3

    def test_create_pages_single_block(self):
        loader = TextLoader()
        text = "Just one block of text with no double newlines."
        pages = loader._create_pages(text)
        assert len(pages) >= 1


# ---------------------------------------------------------------------------
# MarkdownLoader
# ---------------------------------------------------------------------------

class TestMarkdownLoader:
    @pytest.mark.asyncio
    async def test_load(self, tmp_dir, sample_markdown):
        file_path = tmp_dir / "test.md"
        file_path.write_text(sample_markdown)
        loader = MarkdownLoader()
        content = await loader.load(file_path)
        assert "Introduction" in content.text
        assert content.metadata["file_name"] == "test.md"
        assert content.page_count >= 1

    @pytest.mark.asyncio
    async def test_extract_metadata(self, tmp_dir, sample_markdown):
        file_path = tmp_dir / "meta.md"
        file_path.write_text(sample_markdown)
        loader = MarkdownLoader()
        meta = await loader.extract_metadata(file_path)
        assert meta["title"] == "Test Document"
        assert meta["author"] == "Test Author"

    def test_extract_frontmatter(self):
        loader = MarkdownLoader()
        content = "---\ntitle: My Title\nauthor: Me\n---\n# Hello"
        meta = loader._extract_frontmatter(content)
        assert meta["title"] == "My Title"
        assert meta["author"] == "Me"

    def test_no_frontmatter(self):
        loader = MarkdownLoader()
        meta = loader._extract_frontmatter("# Just a heading")
        assert meta == {}

    def test_extract_sections(self):
        loader = MarkdownLoader()
        content = "# Section 1\nContent 1\n## Section 2\nContent 2"
        sections = loader._extract_sections(content)
        assert len(sections) == 2
        assert sections[0]["title"] == "Section 1"
        assert sections[0]["level"] == 1
        assert sections[1]["title"] == "Section 2"
        assert sections[1]["level"] == 2

    def test_no_headers(self):
        loader = MarkdownLoader()
        sections = loader._extract_sections("Just plain text.")
        assert len(sections) == 1
        assert sections[0]["title"] == ""


# ---------------------------------------------------------------------------
# HTMLLoader
# ---------------------------------------------------------------------------

class TestHTMLLoader:
    @pytest.mark.asyncio
    async def test_load(self, tmp_dir, sample_html):
        file_path = tmp_dir / "test.html"
        file_path.write_text(sample_html)
        loader = HTMLLoader()
        content = await loader.load(file_path)
        assert "Main Title" in content.text
        assert "Section One" in content.text
        assert "alert" not in content.text  # script removed
        assert content.metadata["file_name"] == "test.html"

    @pytest.mark.asyncio
    async def test_extract_metadata(self, tmp_dir, sample_html):
        file_path = tmp_dir / "meta.html"
        file_path.write_text(sample_html)
        loader = HTMLLoader()
        meta = await loader.extract_metadata(file_path)
        assert meta["title"] == "Test Page"
        assert meta["author"] == "Test Author"
        assert meta["description"] == "A test page"

    @pytest.mark.asyncio
    async def test_sections_extracted(self, tmp_dir, sample_html):
        file_path = tmp_dir / "sec.html"
        file_path.write_text(sample_html)
        loader = HTMLLoader()
        content = await loader.load(file_path)
        assert content.page_count >= 2

    @pytest.mark.asyncio
    async def test_no_headers_html(self, tmp_dir):
        html = "<html><body><p>Just a paragraph.</p></body></html>"
        file_path = tmp_dir / "no_head.html"
        file_path.write_text(html)
        loader = HTMLLoader()
        content = await loader.load(file_path)
        assert content.page_count >= 1
        assert "Just a paragraph" in content.text


# ---------------------------------------------------------------------------
# DocumentProcessor
# ---------------------------------------------------------------------------

class TestDocumentProcessor:
    def test_get_supported_extensions(self):
        dp = DocumentProcessor()
        exts = dp.get_supported_extensions()
        assert "pdf" in exts
        assert "md" in exts
        assert "txt" in exts
        assert "html" in exts
        assert "docx" in exts

    def test_is_supported(self):
        dp = DocumentProcessor()
        assert dp.is_supported("file.txt") is True
        assert dp.is_supported("file.pdf") is True
        assert dp.is_supported("file.xyz") is False

    def test_get_loader_txt(self):
        dp = DocumentProcessor()
        loader = dp.get_loader("file.txt")
        assert isinstance(loader, TextLoader)

    def test_get_loader_md(self):
        dp = DocumentProcessor()
        loader = dp.get_loader("file.md")
        assert isinstance(loader, MarkdownLoader)

    def test_get_loader_html(self):
        dp = DocumentProcessor()
        loader = dp.get_loader("file.html")
        assert isinstance(loader, HTMLLoader)

    def test_get_loader_unknown(self):
        dp = DocumentProcessor()
        assert dp.get_loader("file.xyz") is None

    @pytest.mark.asyncio
    async def test_process(self, tmp_dir):
        file_path = tmp_dir / "test.txt"
        file_path.write_text("Hello from the test file.")
        dp = DocumentProcessor()
        content = await dp.process(file_path)
        assert "Hello" in content.text

    @pytest.mark.asyncio
    async def test_process_file_not_found(self, tmp_dir):
        dp = DocumentProcessor()
        with pytest.raises(FileNotFoundError):
            await dp.process(tmp_dir / "missing.txt")

    @pytest.mark.asyncio
    async def test_process_unsupported(self, tmp_dir):
        file_path = tmp_dir / "file.xyz"
        file_path.write_text("data")
        dp = DocumentProcessor()
        with pytest.raises(ValueError, match="Unsupported"):
            await dp.process(file_path)

    @pytest.mark.asyncio
    async def test_extract_metadata(self, tmp_dir):
        file_path = tmp_dir / "test.txt"
        file_path.write_text("Title\nBody")
        dp = DocumentProcessor()
        meta = await dp.extract_metadata(file_path)
        assert "file_name" in meta

    @pytest.mark.asyncio
    async def test_extract_metadata_unsupported(self, tmp_dir):
        file_path = tmp_dir / "file.xyz"
        file_path.write_text("data")
        dp = DocumentProcessor()
        meta = await dp.extract_metadata(file_path)
        assert meta == {"file_name": "file.xyz"}

    @pytest.mark.asyncio
    async def test_batch_process(self, tmp_dir):
        f1 = tmp_dir / "a.txt"
        f1.write_text("File A")
        f2 = tmp_dir / "b.txt"
        f2.write_text("File B")
        f3 = tmp_dir / "missing.txt"

        dp = DocumentProcessor()
        results = await dp.batch_process([f1, f2, f3])
        assert len(results) == 3
        assert isinstance(results[0][1], DocumentContent)
        assert isinstance(results[1][1], DocumentContent)
        assert isinstance(results[2][1], Exception)
