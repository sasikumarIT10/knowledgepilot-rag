"""Tests for text chunking module."""

import pytest

from app.chunking.chunker import Chunk, ChunkingStrategy, Chunker
from app.chunking.recursive_chunker import RecursiveCharacterChunker
from app.chunking.sliding_window_chunker import SlidingWindowChunker
from app.chunking.semantic_chunker import SemanticChunker


# ---------------------------------------------------------------------------
# Chunk dataclass
# ---------------------------------------------------------------------------

class TestChunk:
    def test_char_count(self):
        chunk = Chunk(content="hello world", index=0, start_char=0, end_char=11)
        assert chunk.char_count == 11

    def test_word_count(self):
        chunk = Chunk(content="one two three", index=0, start_char=0, end_char=13)
        assert chunk.word_count == 3

    def test_empty_content(self):
        chunk = Chunk(content="", index=0, start_char=0, end_char=0)
        assert chunk.char_count == 0
        assert chunk.word_count == 0

    def test_metadata_default(self):
        chunk = Chunk(content="x", index=0, start_char=0, end_char=1)
        assert chunk.metadata == {}


# ---------------------------------------------------------------------------
# Chunker factory
# ---------------------------------------------------------------------------

class TestChunkerFactory:
    def test_create_recursive(self):
        chunker = Chunker.create(ChunkingStrategy.RECURSIVE)
        assert isinstance(chunker, RecursiveCharacterChunker)

    def test_create_sliding_window(self):
        chunker = Chunker.create(ChunkingStrategy.SLIDING_WINDOW)
        assert isinstance(chunker, SlidingWindowChunker)

    def test_create_semantic(self):
        chunker = Chunker.create(ChunkingStrategy.SEMANTIC)
        assert isinstance(chunker, SemanticChunker)

    def test_create_from_string(self):
        chunker = Chunker.create("recursive")
        assert isinstance(chunker, RecursiveCharacterChunker)

    def test_create_invalid_strategy(self):
        with pytest.raises(ValueError):
            Chunker.create("nonexistent")

    def test_custom_chunk_size(self):
        chunker = Chunker.create(ChunkingStrategy.RECURSIVE, chunk_size=500, chunk_overlap=50)
        assert chunker.chunk_size == 500
        assert chunker.chunk_overlap == 50


# ---------------------------------------------------------------------------
# RecursiveCharacterChunker
# ---------------------------------------------------------------------------

class TestRecursiveCharacterChunker:
    def test_short_text_single_chunk(self):
        chunker = RecursiveCharacterChunker(chunk_size=500, chunk_overlap=50)
        chunks = chunker.chunk("Short text.")
        assert len(chunks) == 1
        assert chunks[0].content == "Short text."
        assert chunks[0].index == 0

    def test_empty_text(self):
        chunker = RecursiveCharacterChunker(chunk_size=500)
        chunks = chunker.chunk("")
        assert chunks == []

    def test_whitespace_only(self):
        chunker = RecursiveCharacterChunker(chunk_size=500)
        chunks = chunker.chunk("   \n\n  ")
        assert chunks == []

    def test_splits_long_text(self, long_text):
        chunker = RecursiveCharacterChunker(chunk_size=200, chunk_overlap=30)
        chunks = chunker.chunk(long_text)
        assert len(chunks) > 1
        for chunk in chunks:
            assert isinstance(chunk, Chunk)
            assert len(chunk.content) > 0

    def test_metadata_propagated(self):
        chunker = RecursiveCharacterChunker(chunk_size=500)
        metadata = {"source": "test"}
        chunks = chunker.chunk("Hello world.", metadata)
        assert chunks[0].metadata["source"] == "test"

    def test_chunk_indices_sequential(self, long_text):
        chunker = RecursiveCharacterChunker(chunk_size=200, chunk_overlap=30)
        chunks = chunker.chunk(long_text)
        for i, chunk in enumerate(chunks):
            assert chunk.index == i

    def test_paragraphs_split_on_double_newline(self, sample_text):
        chunker = RecursiveCharacterChunker(chunk_size=150, chunk_overlap=20)
        chunks = chunker.chunk(sample_text)
        assert len(chunks) > 1

    def test_split_by_characters_fallback(self):
        text = "a" * 500
        chunker = RecursiveCharacterChunker(chunk_size=100, chunk_overlap=0)
        chunks = chunker.chunk(text)
        assert len(chunks) > 1


# ---------------------------------------------------------------------------
# SlidingWindowChunker
# ---------------------------------------------------------------------------

class TestSlidingWindowChunker:
    def test_short_text_single_chunk(self):
        chunker = SlidingWindowChunker(chunk_size=500, chunk_overlap=50)
        chunks = chunker.chunk("Short text.")
        assert len(chunks) == 1
        assert chunks[0].content == "Short text."

    def test_empty_text(self):
        chunker = SlidingWindowChunker(chunk_size=500)
        chunks = chunker.chunk("")
        assert chunks == []

    def test_whitespace_only(self):
        chunker = SlidingWindowChunker(chunk_size=500)
        chunks = chunker.chunk("   \n  ")
        assert chunks == []

    def test_splits_long_text(self, long_text):
        chunker = SlidingWindowChunker(chunk_size=200, chunk_overlap=40)
        chunks = chunker.chunk(long_text)
        assert len(chunks) > 1

    def test_word_boundary_respected(self):
        text = "word " * 200
        chunker = SlidingWindowChunker(
            chunk_size=100, chunk_overlap=20, respect_word_boundaries=True,
        )
        chunks = chunker.chunk(text.strip())
        for chunk in chunks:
            assert not chunk.content.startswith(" ")

    def test_word_boundary_disabled(self):
        text = "word " * 200
        chunker = SlidingWindowChunker(
            chunk_size=100, chunk_overlap=20, respect_word_boundaries=False,
        )
        chunks = chunker.chunk(text.strip())
        assert len(chunks) > 1

    def test_metadata_propagated(self):
        chunker = SlidingWindowChunker(chunk_size=500)
        chunks = chunker.chunk("Hello.", {"key": "val"})
        assert chunks[0].metadata["key"] == "val"

    def test_chunk_positions(self, long_text):
        chunker = SlidingWindowChunker(chunk_size=200, chunk_overlap=40)
        chunks = chunker.chunk(long_text)
        for chunk in chunks:
            assert chunk.start_char >= 0
            assert chunk.end_char > chunk.start_char


# ---------------------------------------------------------------------------
# SemanticChunker
# ---------------------------------------------------------------------------

class TestSemanticChunker:
    def test_short_text_single_chunk(self):
        chunker = SemanticChunker(chunk_size=500, min_chunk_size=5)
        chunks = chunker.chunk("One short sentence.")
        assert len(chunks) == 1

    def test_splits_on_sentences(self, sample_text):
        chunker = SemanticChunker(chunk_size=150, chunk_overlap=20, min_chunk_size=10)
        chunks = chunker.chunk(sample_text)
        assert len(chunks) > 1

    def test_empty_text(self):
        chunker = SemanticChunker(chunk_size=500)
        chunks = chunker.chunk("")
        assert chunks == []

    def test_long_sentence_split(self):
        sentence = "word " * 300
        chunker = SemanticChunker(chunk_size=200, chunk_overlap=20)
        chunks = chunker.chunk(sentence.strip())
        assert len(chunks) > 1

    def test_metadata_propagated(self):
        chunker = SemanticChunker(chunk_size=500, min_chunk_size=3)
        chunks = chunker.chunk("Test sentence here.", {"src": "unit"})
        assert len(chunks) == 1
        assert chunks[0].metadata["src"] == "unit"

    def test_min_chunk_size_merging(self):
        text = "Short. Another short."
        chunker = SemanticChunker(chunk_size=500, min_chunk_size=100)
        chunks = chunker.chunk(text)
        assert len(chunks) <= 1

    def test_paragraph_breaks(self):
        text = "First paragraph here.\n\nSecond paragraph here.\n\nThird paragraph here."
        chunker = SemanticChunker(chunk_size=50, chunk_overlap=10, min_chunk_size=5)
        chunks = chunker.chunk(text)
        assert len(chunks) >= 2


# ---------------------------------------------------------------------------
# BaseChunker.chunk_with_pages
# ---------------------------------------------------------------------------

class TestChunkWithPages:
    def test_preserves_page_numbers(self):
        chunker = RecursiveCharacterChunker(chunk_size=500, chunk_overlap=0)
        pages = [
            {"text": "Page one content.", "page_number": 1},
            {"text": "Page two content.", "page_number": 2},
        ]
        chunks = chunker.chunk_with_pages(pages)
        assert len(chunks) == 2
        assert chunks[0].metadata["page_number"] == 1
        assert chunks[1].metadata["page_number"] == 2

    def test_skips_empty_pages(self):
        chunker = RecursiveCharacterChunker(chunk_size=500)
        pages = [
            {"text": "", "page_number": 1},
            {"text": "Content.", "page_number": 2},
        ]
        chunks = chunker.chunk_with_pages(pages)
        assert len(chunks) == 1
        assert chunks[0].metadata["page_number"] == 2

    def test_section_title_in_metadata(self):
        chunker = RecursiveCharacterChunker(chunk_size=500)
        pages = [
            {"text": "Content.", "page_number": 1, "title": "Introduction"},
        ]
        chunks = chunker.chunk_with_pages(pages)
        assert chunks[0].metadata["section_title"] == "Introduction"

    def test_global_indices_sequential(self):
        chunker = RecursiveCharacterChunker(chunk_size=500)
        pages = [
            {"text": "First.", "page_number": 1},
            {"text": "Second.", "page_number": 2},
            {"text": "Third.", "page_number": 3},
        ]
        chunks = chunker.chunk_with_pages(pages)
        for i, chunk in enumerate(chunks):
            assert chunk.index == i
