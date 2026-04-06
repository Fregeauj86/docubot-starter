# docubot.py
import os
import re
from dataset import load_fallback_documents

STOP_WORDS = {
    "the", "and", "if", "is", "a", "an", "to", "in", "of", "for", "on",
    "with", "without", "from", "that", "this", "these", "those", "it",
    "its", "as", "are", "be", "or", "have", "has", "was", "were",
    "will", "would", "can", "could", "should", "may", "might", "by",
    "at", "up", "out", "so", "do", "does", "did"
}

try:
    from llm_client import GeminiClient
except Exception:
    GeminiClient = None


def clean_words(text):
    """Normalize text and return tokens without stop words."""
    tokens = re.findall(r"[a-z0-9_/<>-]+", text.lower())
    return [token for token in tokens if token not in STOP_WORDS]


def score_text(query, text):
    """Score a chunk based on query overlap, with heading/code boosts."""
    query_tokens = clean_words(query)
    chunk_tokens = clean_words(text)
    if not query_tokens or not chunk_tokens:
        return 0

    query_freq = {}
    chunk_freq = {}
    for token in query_tokens:
        query_freq[token] = query_freq.get(token, 0) + 1
    for token in chunk_tokens:
        chunk_freq[token] = chunk_freq.get(token, 0) + 1

    overlap_score = sum(
        min(query_freq[token], chunk_freq.get(token, 0))
        for token in query_freq
    )
    if overlap_score == 0:
        return 0

    heading_bonus = 2 if re.match(r"^\s*#+\s+", text) else 1
    code_bonus = 2 if re.search(r"`[^`]+`", text) else 1

    return overlap_score * heading_bonus * code_bonus


def split_into_chunks(text, max_words=150):
    """Split text into chunks while preserving section headings."""
    chunks = []
    sections = re.split(r'(?m)^(?=#)', text)
    for sec in sections:
        sec = sec.strip()
        if not sec:
            continue

        words = sec.split()
        heading = ""
        if sec.startswith("#"):
            first_line_end = sec.find("\n")
            heading = sec if first_line_end == -1 else sec[:first_line_end].strip()

        if len(words) <= max_words:
            chunks.append(sec)
            continue

        for start in range(0, len(words), max_words):
            chunk_words = words[start:start + max_words]
            if start == 0:
                chunk_text = " ".join(chunk_words)
            else:
                chunk_text = f"{heading} {' '.join(chunk_words)}" if heading else " ".join(chunk_words)
            chunks.append(chunk_text)

    return chunks


def fake_llm_call(question, context_chunks):
    """Simulate an LLM response using retrieved context chunks."""
    context_text = "\n---\n".join([f"[{fname}]\n{chunk}" for fname, chunk in context_chunks])
    return (
        f"(Simulated LLM answer using top {len(context_chunks)} retrieved chunks)\n\n"
        f"Question: {question}\n\nContext used:\n{context_text}"
    )


class DocuBot:
    def __init__(self, docs_folder="docs", use_llm=True):
        self.docs_folder = docs_folder
        self.documents = self.load_documents()
        self.llm_client = self._initialize_llm() if use_llm else None

    def _initialize_llm(self):
        if GeminiClient is None:
            return None
        try:
            return GeminiClient()
        except RuntimeError:
            return None

    def load_documents(self):
        """Load markdown documents or fallback docs if the docs folder is unavailable."""
        docs = []
        folder = os.path.expanduser(self.docs_folder)

        if os.path.isdir(folder):
            for fname in sorted(os.listdir(folder)):
                if fname.lower().endswith(".md"):
                    path = os.path.join(folder, fname)
                    try:
                        with open(path, "r", encoding="utf-8") as f:
                            docs.append((fname, f.read()))
                    except OSError:
                        continue

        if not docs:
            docs = load_fallback_documents()

        return docs

    def retrieve(self, query, top_k=3, min_score=1):
        """Retrieve the top chunks relevant to a query."""
        scored = []
        for fname, text in self.documents:
            for chunk in split_into_chunks(text):
                score = score_text(query, chunk)
                if score >= min_score:
                    scored.append((score, fname, chunk))

        scored.sort(reverse=True, key=lambda item: item[0])
        return [(fname, chunk) for _, fname, chunk in scored[:top_k]]

    def query(self, question):
        """Retrieval-only response using the best matching snippets."""
        results = self.retrieve(question)
        if not results:
            return "I do not know based on these docs."

        response_lines = []
        for fname, snippet in results:
            response_lines.append(f"[{fname}]\n{snippet}")
        return "\n---\n".join(response_lines)

    def rag_query(self, question, top_k=3):
        """Retrieve relevant chunks and answer with a grounded LLM response."""
        results = self.retrieve(question, top_k=top_k)
        if not results:
            return "I do not know based on these docs."

        if self.llm_client:
            return self.llm_client.answer_from_snippets(question, results)

        return fake_llm_call(question, results)

    def naive_query(self, question, top_k=3):
        """Naive LLM answer over the full doc corpus."""
        if self.llm_client:
            full_text = "\n\n".join(text for _, text in self.documents)
            return self.llm_client.naive_answer_over_full_docs(question, full_text)

        all_chunks = []
        for fname, text in self.documents:
            for chunk in split_into_chunks(text):
                score = score_text(question, chunk)
                if score > 0:
                    all_chunks.append((score, fname, chunk))

        all_chunks.sort(reverse=True, key=lambda item: item[0])
        top_chunks = [(fname, chunk) for _, fname, chunk in all_chunks[:top_k]]
        if not top_chunks:
            return "I do not know based on these docs."

        return fake_llm_call(question, top_chunks)
