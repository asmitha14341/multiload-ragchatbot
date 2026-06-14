# Agents

## 1. Retriever Agent
- Role: Fetches top-k relevant chunks from the Chroma vector store using similarity search.
- Input: User query, k value
- Output: List of (Document, similarity_score) pairs

## 2. Summarizer Agent
- Role: Combines retrieved chunks into a single context block, tagging each chunk with its source page.
- Input: Retrieved results
- Output: Formatted context string

## 3. Answering Agent
- Role: Generates a final answer using the local LLM, grounded in the provided context.
- Input: Query + context
- Output: Answer text

## 4. Validator Agent
- Role: Cross-checks whether the generated answer is supported by the retrieved context.
- Input: Answer + context
- Output: VALID or UNSUPPORTED verdict

## 5. Coordinator Agent
- Role: Orchestrates the full pipeline — retriever, summarizer, answering, and optional validator.
- Input: User query
- Output: Final structured response (answer, sources, validation)