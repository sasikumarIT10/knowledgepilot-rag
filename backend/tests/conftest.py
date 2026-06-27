"""Shared test fixtures and configuration."""

import tempfile
from pathlib import Path

import pytest


@pytest.fixture
def tmp_dir():
    """Provide a temporary directory for test files."""
    with tempfile.TemporaryDirectory() as d:
        yield Path(d)


@pytest.fixture
def sample_text():
    """Provide sample text for chunking and ingestion tests."""
    return (
        "Machine learning is a subset of artificial intelligence. "
        "It involves training algorithms on data to make predictions. "
        "Deep learning is a further subset that uses neural networks.\n\n"
        "Natural language processing deals with understanding human language. "
        "It powers applications like chatbots and translation systems. "
        "Modern NLP relies heavily on transformer architectures.\n\n"
        "Computer vision enables machines to interpret visual data. "
        "Convolutional neural networks are widely used in this field. "
        "Applications include image classification and object detection."
    )


@pytest.fixture
def long_text():
    """Provide a long text that exceeds typical chunk sizes."""
    paragraphs = []
    for i in range(20):
        paragraphs.append(
            f"This is paragraph {i + 1} of the test document. "
            f"It contains enough text to exceed a typical chunk size. "
            f"The paragraph discusses topic number {i + 1} in detail. "
            f"Additional context is provided to make the text longer. "
            f"Each paragraph should contribute meaningfully to the total length."
        )
    return "\n\n".join(paragraphs)


@pytest.fixture
def sample_markdown():
    """Provide sample markdown content."""
    return """---
title: Test Document
author: Test Author
---

# Introduction

This is the introduction section of the document.

## Background

Some background information is provided here.

## Methods

The methods section describes the approach taken.

# Results

The results are presented in this section.
"""


@pytest.fixture
def sample_html():
    """Provide sample HTML content."""
    return """<!DOCTYPE html>
<html>
<head>
    <title>Test Page</title>
    <meta name="author" content="Test Author">
    <meta name="description" content="A test page">
</head>
<body>
    <h1>Main Title</h1>
    <p>First paragraph content.</p>
    <h2>Section One</h2>
    <p>Section one content goes here.</p>
    <h2>Section Two</h2>
    <p>Section two content goes here.</p>
    <script>alert('ignored');</script>
</body>
</html>"""


@pytest.fixture
def retrieved_chunks():
    """Provide sample retrieved chunks for prompt builder tests."""
    return [
        {
            "id": "chunk-1",
            "content": "Machine learning is a branch of AI focused on learning from data.",
            "score": 0.92,
            "metadata": {
                "document_id": "doc-1",
                "document_name": "AI Handbook",
                "page_number": 5,
            },
        },
        {
            "id": "chunk-2",
            "content": "Deep learning uses neural networks with many layers.",
            "score": 0.85,
            "metadata": {
                "document_id": "doc-1",
                "document_name": "AI Handbook",
                "page_number": 12,
            },
        },
        {
            "id": "chunk-3",
            "content": "NLP enables computers to understand human language.",
            "score": 0.78,
            "metadata": {
                "document_id": "doc-2",
                "document_name": "NLP Guide",
                "page_number": 3,
            },
        },
    ]
