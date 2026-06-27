"""Tests for vector store data classes and factory."""

import pytest

from app.vectordb.vector_store import SearchResult, VectorDBType, VectorStore


class TestSearchResult:
    def test_basic_fields(self):
        sr = SearchResult(id="r1", content="hello", score=0.9)
        assert sr.id == "r1"
        assert sr.content == "hello"
        assert sr.score == 0.9

    def test_document_id_property(self):
        sr = SearchResult(id="r1", content="x", score=0.5, metadata={"document_id": "doc-1"})
        assert sr.document_id == "doc-1"

    def test_document_id_missing(self):
        sr = SearchResult(id="r1", content="x", score=0.5)
        assert sr.document_id is None

    def test_chunk_index_property(self):
        sr = SearchResult(id="r1", content="x", score=0.5, metadata={"chunk_index": 3})
        assert sr.chunk_index == 3

    def test_page_number_property(self):
        sr = SearchResult(id="r1", content="x", score=0.5, metadata={"page_number": 7})
        assert sr.page_number == 7

    def test_default_metadata(self):
        sr = SearchResult(id="r1", content="x", score=0.5)
        assert sr.metadata == {}


class TestVectorDBType:
    def test_chromadb(self):
        assert VectorDBType("chromadb") == VectorDBType.CHROMADB

    def test_pinecone(self):
        assert VectorDBType("pinecone") == VectorDBType.PINECONE

    def test_faiss(self):
        assert VectorDBType("faiss") == VectorDBType.FAISS

    def test_invalid(self):
        with pytest.raises(ValueError):
            VectorDBType("invalid")


class TestVectorStoreFactory:
    def test_create_chromadb(self):
        store = VectorStore.create(
            db_type="chromadb",
            collection_name="test",
            dimension=128,
            persist_directory="/tmp/test_chroma",
        )
        assert store is not None
        assert store.collection_name == "test"
        assert store.dimension == 128

    def test_create_faiss_not_implemented(self):
        with pytest.raises(NotImplementedError):
            VectorStore.create(db_type="faiss")

    def test_create_pinecone_not_implemented(self):
        with pytest.raises(NotImplementedError):
            VectorStore.create(db_type="pinecone")

    def test_create_invalid(self):
        with pytest.raises(ValueError):
            VectorStore.create(db_type="invalid")
