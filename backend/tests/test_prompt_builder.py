"""Tests for the RAG prompt builder."""

from app.rag.prompt_builder import PromptBuilder, PromptTemplate


class TestPromptTemplate:
    def test_format_system(self):
        tpl = PromptTemplate(system="Hello {name}", user="Q: {q}")
        assert tpl.format_system(name="World") == "Hello World"

    def test_format_user(self):
        tpl = PromptTemplate(system="sys", user="Q: {q}")
        assert tpl.format_user(q="What?") == "Q: What?"


class TestPromptBuilderContext:
    def test_empty_chunks(self):
        pb = PromptBuilder()
        assert pb.build_context([]) == ""

    def test_single_chunk(self, retrieved_chunks):
        pb = PromptBuilder()
        ctx = pb.build_context(retrieved_chunks[:1])
        assert "AI Handbook" in ctx
        assert "92" in ctx  # relevance percentage
        assert "Machine learning" in ctx

    def test_multiple_chunks(self, retrieved_chunks):
        pb = PromptBuilder()
        ctx = pb.build_context(retrieved_chunks)
        assert "[Document 1]" in ctx
        assert "[Document 2]" in ctx
        assert "[Document 3]" in ctx

    def test_max_tokens_limit(self, retrieved_chunks):
        pb = PromptBuilder()
        ctx = pb.build_context(retrieved_chunks, max_tokens=1)
        # max_tokens=1 → max_chars=4; should stop early
        chunks_included = ctx.count("[Document")
        assert chunks_included <= 1

    def test_missing_metadata_defaults(self):
        pb = PromptBuilder()
        chunks = [{"content": "Some content", "score": 0.5, "metadata": {}}]
        ctx = pb.build_context(chunks)
        assert "Unknown" in ctx
        assert "N/A" in ctx


class TestPromptBuilderHistory:
    def test_empty_history(self):
        pb = PromptBuilder()
        result = pb.build_history([])
        assert result == "No previous conversation."

    def test_formats_messages(self):
        pb = PromptBuilder()
        messages = [
            {"role": "user", "content": "Hello"},
            {"role": "assistant", "content": "Hi there"},
        ]
        result = pb.build_history(messages)
        assert "User: Hello" in result
        assert "Assistant: Hi there" in result

    def test_max_messages(self):
        pb = PromptBuilder()
        messages = [{"role": "user", "content": f"Msg {i}"} for i in range(20)]
        result = pb.build_history(messages, max_messages=3)
        assert "Msg 17" in result
        assert "Msg 0" not in result


class TestPromptBuilderMessages:
    def test_no_context_returns_empty(self):
        pb = PromptBuilder()
        msgs = pb.build_messages("Question?", [])
        assert msgs == []

    def test_default_template(self, retrieved_chunks):
        pb = PromptBuilder()
        msgs = pb.build_messages("What is ML?", retrieved_chunks)
        assert len(msgs) == 2
        assert msgs[0]["role"] == "system"
        assert msgs[1]["role"] == "user"
        assert "What is ML?" in msgs[1]["content"]

    def test_conversation_template(self, retrieved_chunks):
        pb = PromptBuilder()
        history = [{"role": "user", "content": "Previous question"}]
        msgs = pb.build_messages("Follow-up?", retrieved_chunks, conversation_history=history)
        assert len(msgs) == 2
        assert "Previous question" in msgs[0]["content"]
        assert "Conversation History" in msgs[0]["content"]


class TestEstimateTokens:
    def test_estimation(self):
        pb = PromptBuilder()
        assert pb.estimate_tokens("abcd") == 1
        assert pb.estimate_tokens("a" * 400) == 100
        assert pb.estimate_tokens("") == 0
