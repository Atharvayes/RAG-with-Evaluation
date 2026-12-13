# Citation-Aware RAG Assistant with LLM Evaluation

A document-grounded Retrieval-Augmented Generation (RAG) chatbot built with LangChain, Groq, Hugging Face embeddings, and DeepEval. The application ingests PDF documents, converts them into Markdown, creates structured chunks with source metadata, retrieves relevant chunks, and uses an LLM to answer questions. A Streamlit interface exposes the chat history, retrieved context, and answer-quality evaluation.

## Features

- **PDF ingestion:** extracts text from PDF files and converts each page into Markdown while retaining page markers.
- **Structured chunking:** parses Markdown sections and creates LangChain `Document` chunks with source and page metadata.
- **Semantic retrieval:** embeds chunks with `sentence-transformers/all-MiniLM-L6-v2` and indexes them in an in-memory LangChain vector store.
- **RAG agent:** uses a LangChain agent with a retrieval tool and the Groq-hosted `openai/gpt-oss-20b` model.
- **Grounded responses:** instructs the assistant to rely on retrieved document context and say when the documents do not contain enough information.
- **Interactive UI:** Streamlit chat interface with multiple conversations, chat history, and expandable retrieved-context panels.
- **LLM evaluation:** evaluates generated answers with DeepEval metrics for answer relevancy, faithfulness, contextual relevancy, citation relevancy, and correctness (correctness requires an expected answer).
- **Evaluation records:** includes a script for generating question/answer/context records in JSONL format.

## Architecture

```text
PDF documents
     |
     v
PDF-to-Markdown conversion
     |
     v
Markdown parsing and structured chunking
     |
     v
Hugging Face sentence embeddings
     |
     v
In-memory vector store
     |
User question --> LangChain agent --> Retrieval tool
                              |              |
                              |<-- top-k chunks
                              v
                     Groq-hosted LLM
                              |
                              v
                    Generated answer
                              |
                  +-----------+-----------+
                  |                       |
                  v                       v
             Streamlit UI          DeepEval evaluation
                                      |
                                      v
                              Metric scores/reasons
```

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| LLM inference | Groq API — `openai/gpt-oss-20b` |
| Orchestration and tools | LangChain |
| Embeddings | Hugging Face `sentence-transformers/all-MiniLM-L6-v2` |
| Vector store | LangChain `InMemoryVectorStore` |
| PDF processing | PyMuPDF |
| Chat interface | Streamlit |
| Evaluation | DeepEval |
| Configuration | python-dotenv |

## Repository Structure

```text
RAG-with-Evaluation/
├── RAGstructure/
│   ├── __init__.py
│   ├── agent.py             # Groq-backed LangChain RAG agent
│   ├── app.py               # Streamlit chatbot interface
│   ├── eval_model.py        # Custom Groq model adapter for DeepEval
│   ├── evaluation.py        # Evaluation metrics and evaluation function
│   ├── file_reader.py       # PDF conversion, Markdown parsing and chunking
│   ├── indexing.py          # Embedding model and vector-store construction
│   ├── objects.py           # Pydantic response model
│   ├── prompts.py           # System prompt for grounded responses
│   └── tools.py             # Retrieval tool used by the agent
├── pdfs/                    # Source PDF documents
├── markdown/                # Generated Markdown documents
├── single_test/             # Standalone evaluation script(s)
├── generate_results.py      # Generates RAG test results in JSONL format
├── results.jsonl            # Result output (if populated)
├── results1.jsonl           # Example/generated result output
├── evaluated_results1.jsonl # Example/generated evaluation output
├── req.txt                  # Python dependencies
└── README.md
```

## Prerequisites

- Python 3.10 or newer (Python 3.12 is a suitable choice for this project).
- A Groq API key.
- Internet access for Groq inference and the first download of the Hugging Face embedding model.

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/<your-repository>.git
cd <your-repository>
```

### 2. Create and activate a virtual environment

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

Install the packages listed in the repository and the packages directly imported by the UI and evaluation modules:

```bash
pip install -r req.txt
pip install streamlit deepeval groq
```

If an installation fails because of a package-version conflict, use a clean virtual environment and install compatible versions rather than mixing packages from another project environment.

### 4. Configure the Groq API key

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

Do not commit `.env` or expose your API key. The repository's `.gitignore` is configured to ignore environment files.

### 5. Add documents

Place the PDF files you want to query in:

```text
pdfs/
```

The ingestion code converts PDFs into Markdown files in `markdown/`. Page markers are retained during conversion so page metadata can be associated with chunks. The project also includes a sample PDF in its `pdfs/` directory.

## Run the chatbot

From the repository root, run:

```bash
streamlit run RAGstructure/app.py
```

Streamlit will print a local URL (typically `http://localhost:8501`). Open it in your browser, start a conversation, and ask a question about the documents in `pdfs/`.

The first startup may take longer because the embedding model needs to be downloaded and the documents need to be converted, chunked, embedded, and indexed. The current implementation builds an **in-memory** vector store when the indexing module is initialized; the index is rebuilt when the application process starts and is not persisted between restarts.

## Run from the command line

You can also ask one question without starting the Streamlit UI:

```bash
python -m RAGstructure.agent
```

The command prompts for a question and prints the generated answer and retrieved context.

## Evaluation

The evaluation module uses a custom `GroqJudge` adapter to call the Groq API from DeepEval. The configured threshold is `0.7`.

| Metric | What it assesses |
|---|---|
| Answer Relevancy | Whether the response addresses the user's question |
| Faithfulness | Whether the answer is supported by the retrieved context |
| Contextual Relevancy | Whether the retrieved context is relevant to the question |
| Citation Relevancy | Whether citations in the answer are supported by the retrieved context |
| Correctness | Whether the answer matches the question and supplied expected answer |

Correctness evaluation is skipped when no expected answer is provided. In the Streamlit interface, use the answer evaluation controls to evaluate an answer; an expected answer can be supplied for correctness evaluation. Metric scores and reasons are displayed in the application.

### Generate a test-results JSONL file

The repository includes a small test-question set in `generate_results.py`. Run:

```bash
python generate_results.py
```

This invokes the RAG agent for each configured question and writes the question, generated answer, expected answer, and retrieved context to `results1.jsonl`.

The JSONL output is useful as input to an evaluation workflow or for inspecting retrieval and answer quality. The script measures latency during generation, but the current record-writing code does not include that latency in each JSONL record.

## Important implementation notes

- The current vector store is in-memory; it is not a persistent Chroma database.
- The retrieval tool requests the four most similar chunks for each query.
- The current app evaluates answers through its evaluation controls; it does not automatically regenerate low-scoring answers or run a multi-attempt correction loop.
- Source and page metadata are attached to chunks. The prompt asks the model to include the source document and page when available, but citation formatting and citation correctness should be checked with the evaluation metric.
- Keep confidential, personal, or regulated documents out of this project unless you have authorization to process them with the configured external inference service. Requests sent to the Groq API leave your local machine.

## Troubleshooting

**`GROQ_API_KEY is missing`**

- Confirm that `.env` is in the repository root.
- Confirm that the variable is spelled `GROQ_API_KEY` and that the key is valid.
- Restart the Streamlit process after changing environment variables.

**No PDF or Markdown files found**

- Add at least one `.pdf` file to `pdfs/`.
- Ensure the process is started from the project root when running the command-line scripts.
- Check that the PDF contains extractable text; scanned PDFs may require OCR, which is not configured here.

**The application is slow on first startup**

- The embedding model may need to download on its first use.
- PDF conversion, chunking, embedding, and in-memory indexing occur during initialization.

**Groq rate-limit or API errors**

- Check your Groq account's model availability and rate limits.
- Retry after the provider's indicated cooldown period, or reduce the frequency of requests.

## Security

- Never commit API keys, `.env` files, credentials, or private documents.
- Review the data-handling requirements of your organization before sending document content to an external LLM provider.
- The included `.gitignore` excludes common virtual environments, model artifacts, caches, logs, and local vector-store directories.

## License

No license file was included in the supplied project archive. Add a `LICENSE` file before presenting the repository as open source, and choose a license appropriate to your intended use.
