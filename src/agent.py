from typing import Callable

from .store import EmbeddingStore


class KnowledgeBaseAgent:
    """
    An agent that answers questions using a vector knowledge base.

    Retrieval-augmented generation (RAG) pattern:
    1. Retrieve top-k relevant chunks from the store.
    2. Build a prompt with the chunks as context.
    3. Call the LLM to generate an answer.
    """

    def __init__(self, store: EmbeddingStore, llm_fn: Callable[[str], str]) -> None:
        self.store = store
        self.llm_fn = llm_fn

    def answer(self, question: str, top_k: int = 3) -> str:
        results = self.store.search(question, top_k=top_k)

        if results:
            context_parts: list[str] = []
            for i, item in enumerate(results, start=1):
                content = item.get("content", "")
                score = item.get("score", 0.0)
                context_parts.append(f"[Chunk {i} | score={score:.4f}]\n{content}")
            context = "\n\n".join(context_parts)
        else:
            context = "No relevant context found in the knowledge base."

        prompt = (
            "You are a helpful assistant answering questions using the provided knowledge base context.\n"
            "Answer based only on the context when possible.\n"
            "If the context is insufficient, say what is missing clearly.\n\n"
            f"Question:\n{question}\n\n"
            f"Context:\n{context}\n\n"
            "Answer:"
        )

        return self.llm_fn(prompt)