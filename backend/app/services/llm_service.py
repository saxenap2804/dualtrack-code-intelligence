import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


def build_fallback_answer(question: str, chunks: list[dict]) -> str:
    if not chunks:
        return "No relevant information found in the repository."

    answer_lines = []
    sources = []

    for chunk in chunks[:5]:
        file_path = chunk.get("file_path", "")
        name = chunk.get("name", "")
        chunk_type = chunk.get("type", "")

        sources.append(f"{file_path} ({chunk_type}: {name})")

        text = chunk.get("text", "")
        filtered = [
            line for line in text.split("\n")
            if not line.startswith("File:")
            and not line.startswith("Type:")
            and not line.startswith("Name:")
        ]

        snippet = "\n".join(filtered[:5])
        answer_lines.append(snippet)

    answer = "\n\n".join(answer_lines)
    sources_text = "\n".join(set(sources))

    return f"""
Answer (retrieval-based):

{answer}

Sources used:
{sources_text}
""".strip()


def answer_with_llm(question: str, retrieved_chunks: list[dict]) -> str:
    return build_fallback_answer(question, retrieved_chunks)