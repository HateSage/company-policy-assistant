# Company Policy Q&A Assistant

A Retrieval-Augmented Generation (RAG) assistant that answers employee questions using company policy documents. The assistant provides citations for its answers and refuses questions when the required information is unavailable in the policy documents.

## Technology Stack

| Technology | Purpose |
|------------|------------|
| Python | Application development |
| FastAPI | REST API |
| Pydantic | Request and response validation |
| Sentence Transformers | Text embeddings |
| NumPy | In-memory vector storage |
| Scikit-learn | Cosine similarity |
| Gemini 3.5 Flash Lite | Answer generation |
| HTTPX | API evaluation |
| Python-dotenv | Environment variable management |

## Setup Instructions

### 1. Create a virtual environment

```bash
python -m venv .venv
```

Activate on Windows:

```powershell
.venv\Scripts\activate
```

Activate on Linux or macOS:

```bash
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file using `.env.example` as a template.

```env
GEMINI_API_KEY=your_api_key_here
PORT=8000
```

A valid Gemini API key is required.

### 4. Start the application

```bash
python main.py
```

The application runs on port 8000 by default.

The embedding model is downloaded automatically on the first run. An internet connection is required.

API documentation: http://localhost:8000/docs

## API Endpoints

### GET /health

Checks whether the service is running.

Response:

```json
{
  "status": "ok"
}
```

### POST /ask

Accepts a question containing between 1 and 1000 characters.

Example request:

```json
{
  "question": "How many unused leave days can I carry over?"
}
```

Example response:

```json
{
  "question": "How many unused leave days can I carry over?",
  "answered": true,
  "answer": "You can carry over up to 5 unused days into the next calendar year.",
  "citations": [
    {
      "doc_id": "01_annual_leave_policy",
      "section": "5",
      "quote": "Up to **5 unused days** may be carried over into the next calendar year."
    }
  ]
}
```

### Refusal Response

```json
{
  "question": "Can I bring my dog to the office?",
  "answered": false,
  "answer": "The policy documents do not contain information about this.",
  "citations": []
}
```

### Status Codes

| Status code | Description |
|---|---|
| 200 | Successful response or valid refusal |
| 422 | Invalid request |
| 500 | Internal processing error |

## Architecture

```mermaid
flowchart TD
    A[Policy Documents] --> B[Document Ingestion]
    B --> C[Section-Based Chunking]
    C --> D[Embedding Model]
    D --> E[In-Memory Vector Store]
    F[Employee Question] --> G[Question Embedding]
    G --> H[Cosine Similarity]
    E --> H
    H --> I[Top 5 Policy Sections]
    I --> J[Prompt Construction]
    F --> J
    J --> K[Gemini LLM]
    K --> L[Citation Validation]
    L --> M[JSON Response]
```

## Models Used

| Model | Purpose |
|---|---|
| all-MiniLM-L6-v2 | Generates 384-dimensional text embeddings |
| gemini-3.5-flash-lite | Generates answers and citations |

## Design Choices

### Document Chunking

The 10 Markdown policy documents are split using their numbered section headings.

Each chunk contains a document ID, section number and section text.

Section-based chunking preserves the context of each policy section and supports accurate section-level citations.

### Embeddings

The `all-MiniLM-L6-v2` embedding model was selected because it is lightweight, runs locally and supports semantic search without requiring an external embedding API.

Document names are included in the text passed to the embedding model to improve retrieval context.

### Vector Storage

Document embeddings are stored in memory using NumPy.

An external vector database is unnecessary for the small collection of policy documents.

### Retrieval

Cosine similarity measures the similarity between the question embedding and the stored document embeddings.

The five highest-ranked sections are retrieved and passed to the language model.

Retrieving multiple sections allows the assistant to answer questions that require information from different policy documents.

### Prompt Design

The prompt instructs the language model to:

- Answer using only the retrieved policy context.
- Avoid guessing or using outside knowledge.
- Include citations for factual claims.
- Answer every part of the question.
- Perform calculations when required.
- Refuse unsupported questions.

Structured JSON output and Pydantic enforce the required response format.

### Citation Validation

Each generated citation is checked against the retrieved policy sections.

The application verifies that:

- The document ID matches a retrieved document.
- The section number matches the source section.
- The quoted text exists in the source after normalization.
- Answered questions contain at least one citation.
- Refused questions contain no citations.

Invalid citations result in an internal processing error.

### Refusal Handling

When the retrieved context does not contain sufficient information, the model is instructed to return:

> The policy documents do not contain information about this.

The response contains `answered: false` and an empty citations list.

Technical failures are returned as HTTP 500 errors rather than policy refusals.

### Retry and Timeout Handling

Temporary provider errors with status codes 500, 502, 503 and 504 are retried using exponential backoff.

The Gemini client is configured with a maximum of three attempts and a 15-second HTTP timeout.

The API applies a 55-second processing timeout.

## Project Structure

```text
company-policy-assistant/
├── policies/
├── ingestion.py
├── retreival.py
├── schemas.py
├── llm.py
├── main.py
├── evaluate.py
├── test_questions.csv
├── results.csv
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Running the Evaluation

Start the API server:

```bash
python main.py
```

In a separate terminal, run:

```bash
python evaluate.py
```

The evaluation script sends all 15 test questions to the API and saves the responses in `results.csv`.

Responses are manually graded against the original policy documents. New evaluation runs require fresh grading.

## Known Limitations

- The application depends on Gemini API availability.
- Document embeddings are rebuilt when the application restarts.
- Retrieving only five sections may exclude relevant information.
- Citation validation verifies source quotes but does not independently verify every factual claim.
- Refusal decisions depend on the model and retrieved context.
- Some answers may omit employee eligibility conditions.
- The evaluation covers only the 15 supplied test questions.

## Evaluation Results

| Outcome | Count |
|---------|--------:|
| Correct answers | 12 |
| Correct refusals | 3 |
| Failures | 0 |
| Total questions | 15 |

**Overall evaluation score: 100% (15/15).**

These results are based on manual grading of the final evaluation run. Detailed responses, citations and outcomes are available in `results.csv`.
