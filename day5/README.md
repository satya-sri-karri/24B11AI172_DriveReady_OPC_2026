# Day 5 — EventNest AI PDF RAG and Conversation Memory

## Objective
Ask questions about event rental policies and venue rules described in uploaded PDFs, using retrieval-augmented generation and separate conversation threads.

## Concepts
- Read uploaded PDFs using `PyPDFLoader`
- Divide text into overlapping chunks
- Create Hugging Face embeddings and store them in Chroma
- Retrieve relevant passages through a LangChain tool
- Use `InMemorySaver` to keep organiser-a and organiser-b conversations separate

## Setup in Google Colab
1. Configure `GROQ_API_KEY` in Colab Secrets.
2. Install `langchain langchain-groq langchain-community langchain-chroma langchain-huggingface langchain-text-splitters langgraph pypdf sentence-transformers`.
3. Upload `task.py` and run `%run task.py`.
4. Upload an authorised, text-selectable event planning PDF when prompted.
5. Use `switch` to try a second conversation and `exit` to finish.

## Notes
Document answers should cite file and page numbers and acknowledge when evidence is missing. No live stock or rental booking integration exists. Chroma retrieval and model behaviour require testing with your credentials and PDFs.
