# DocuBot Model Card

This model card is a short reflection on your DocuBot system. Fill it out after you have implemented retrieval and experimented with all three modes:

1. Naive LLM over full docs  
2. Retrieval only  
3. RAG (retrieval plus LLM)

Use clear, honest descriptions. It is fine if your system is imperfect.

---

## 1. System Overview

What is DocuBot trying to do?
DocuBot is designed to answer developer questions about a codebase or documentation folder. It aims to provide grounded, evidence-based answers by retrieving relevant information and optionally generating natural language explanations.

What inputs does DocuBot take?

User question (text string)
Local documentation files (Markdown) in a specified folder
Optional environment variables like DATABASE_URL or GEMINI_API_KEY for LLM powered features

What outputs does DocuBot produce?

Retrieval only: relevant snippets from the docs
Naive LLM: generated answer using all docs (simulated)
RAG: generated answer grounded in the top retrieved snippets

---

## 2. Retrieval Design

How does your retrieval system work?

All Markdown documents are loaded and split into chunks (max ~150 words).
Each chunk is scored by counting overlapping words with the query, with bonus weights for headings or inline code.
Top k chunks with the highest scores are returned for further use.

What tradeoffs did you make?

Speed vs precision: Simple word overlap scoring is fast but may miss context or synonyms.
Simplicity vs accuracy: No semantic embeddings used; the system is fully lexical and explainable, but may not capture nuanced queries.

---

## 3. Use of the LLM (Gemini)

When does DocuBot call the LLM and when does it not?

Naive LLM mode: Uses the LLM to generate answers over the entire docs corpus (simulated).
Retrieval only mode: No LLM; returns only top matching snippets.
RAG mode: Retrieves top chunks, then calls the LLM to generate a grounded answer using only those snippets.

What instructions do you give the LLM to keep it grounded?

Only use the retrieved snippets.
If an answer cannot be derived from the snippets, respond: “I do not know based on these docs.”
Cite file names when referencing information from the docs.

---

## 4. Experiments and Comparisons

I ran the same set of queries across all three modes and observed the following patterns:

Query: Where is the auth token generated?
Naive LLM: Helpful but broad; may miss details.
Retrieval only: Helpful; shows exact snippets from [AUTH.md].
RAG: Helpful; synthesizes multiple snippets into a clear, grounded explanation.
Query: How do I connect to the database?
Naive LLM: Helpful but can hallucinate.
Retrieval only: Helpful; returns [DATABASE.md] snippet.
RAG: Helpful; explains using [DATABASE.md] and [SETUP.md], balancing clarity and evidence.
Query: Which endpoint lists all users?
Naive LLM: Helpful but weakly grounded.
Retrieval only: Helpful; lists [API_REFERENCE.md] snippet.
RAG: Helpful; concise explanation citing the exact file.
Query: How does a client refresh an access token?
Naive LLM: Potentially misleading; may invent steps.
Retrieval only: Helpful; snippet only, but hard to interpret alone.
RAG: Helpful; synthesized answer with citations from [AUTH.md], avoids overgeneralization.

Patterns observed:

Naive LLM can look impressive but may include unsupported statements.
Retrieval only is accurate but often disjointed and hard to interpret.
RAG balances readability and grounding, giving clear answers supported by evidence.

---

## 5. Failure Cases and Guardrails

Question: “Explain OAuth flow”
Behavior: Naive LLM gave plausible-sounding steps, but [AUTH.md] doesn’t fully cover OAuth.
Expected: Should refuse or clarify “not covered in docs.”

When should DocuBot say “I do not know based on the docs I have”?

Query references features or APIs not documented in the files.
User asks implementation details not present in the Markdown docs.

What guardrails did you implement?

Minimum score threshold for retrieval.
Limit on number of retrieved snippets (top_k).
LLM must respond “I do not know” if no relevant snippet exists.
Headings and code bonuses to favor meaningful content.

---

## 6. Limitations and Future Improvements

Current limitations

Retrieval uses simple lexical matching, missing synonyms or semantic meaning.
Naive LLM mode can hallucinate without grounding.
RAG quality depends heavily on retrieval; poor chunking may omit relevant info.

Future improvements

Use semantic embeddings or vector search for better retrieval.
Connect RAG to a real LLM like Gemini or OpenAI for live responses.
Improve chunking and scoring to better capture context and tables.

---

## 7. Responsible Use

Where could this system cause real world harm if used carelessly?

Providing inaccurate instructions for authentication or database operations could break applications or leak sensitive data.
Users may over-trust generated answers without consulting actual code or docs.

What instructions would you give real developers who want to use DocuBot safely?

Always cross-check answers against original documentation.
Do not use generated instructions for production operations without verification.
Understand that RAG improves grounding but is not perfect; check for missing or outdated info.

---
