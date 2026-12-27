# CampusMindAI – Local AI Assistant and University Readiness Analysis

## Project Overview

CampusMindAI is a local AI-based project developed to demonstrate document question answering, evaluation of a small language model, and analysis of Indian private universities for AI-enabled campus development.

The project focuses on running AI locally, retrieving information from public documents, providing source-page references, and evaluating answer quality.

## Part A – Local Document Question-Answering Assistant

### Objective
Build an AI assistant that answers questions from a public document and identifies the source page for each answer.

### Dataset
- Document: AISHE Final Report 2023–24
- Publisher: Ministry of Education, Government of India
- Document length: 337 PDF pages

### Technology Stack
- Python 3.12
- Ollama
- Qwen 2.5 1.5B – local answer-generation model
- Nomic Embed Text – local embedding model
- Streamlit – user interface
- PyMuPDF – PDF text extraction
- Manual cosine similarity and keyword-based retrieval

### Main Features
- Local document question answering.
- Page-aware text chunking.
- Semantic and keyword-based retrieval.
- Source-page references.
- Refusal of unsupported questions.

## Part B – Evaluation and Failure Analysis

The assistant was evaluated using 25 questions:
- 10 easy questions
- 10 hard questions
- 5 unanswerable questions

### Final Evaluation Results

| Metric | Result |
|---|---:|
| Questions completed | 25/25 |
| Correct answers | 25 |
| Accuracy | 100% |
| Average response time | 2.74 seconds |
| Average Python process memory increase | 0.06 MB |
| Unanswerable hallucinations | 0 |

### Before-and-After Comparison

| Metric | Previous | Final |
|---|---:|---:|
| Accuracy | 68% | 100% |
| Average response time | 7.43 sec | 2.74 sec |
| Python memory increase | 0.04 MB | 0.06 MB |
| Unanswerable hallucinations | 1 | 0 |

The final system improved accuracy and reduced average response time on the selected test set.

Memory figures represent Python process memory increase, not total Ollama model memory.

See `failure_analysis.md` for failure cases, improvements, and evaluation limitations.

## Part C – Private University Readiness Analysis

A scoring framework was developed to assess 25 Indian private universities for AI-enabled campus development.

### Scoring Criteria

| Criterion | Weight |
|---|---:|
| AI and CSE programmes | 25 |
| AI research and laboratories | 25 |
| Placements and industry connections | 20 |
| Digital infrastructure | 15 |
| Institutional reputation and accreditation | 15 |
| **Total** | **100** |

The accompanying Excel workbook contains university scores, evidence summaries, methodology, top-five rationale, and a UGC eligibility verification tracker.

Scores are preliminary research assessments and should be checked against current official records before final use.

## Installation and Setup

### Prerequisites
- Windows, macOS, or Linux
- Python 3.12
- Ollama installed and running
- Git (for cloning the repository)

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd CampusMindAI
```

### 2. Create a Virtual Environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Download the Local Models

```bash
ollama pull qwen2.5:1.5b
ollama pull nomic-embed-text
```

Ensure Ollama is running before launching the application.

### 5. Run the Application

```bash
streamlit run app.py
```

Open the local URL displayed in the terminal, normally:

`http://localhost:8501`

The repository includes pre-generated chunks and embeddings, so you do not need to repeat PDF extraction and embedding generation for the normal application workflow.

## Rebuilding the Document Data

To rebuild the data from the original PDF:

```bash
python extract_text.py
python chunk_text.py
python create_embeddings.py
```

Run these commands in order. Regenerating chunks requires regenerating embeddings afterward.

## Repository Structure

```text
CampusMindAI/
│
├── app.py
├── search.py
├── evaluate.py
├── extract_text.py
├── chunk_text.py
├── create_embeddings.py
├── check_pages.py
│
├── AISHE_2023_24.pdf
├── extracted_text.txt
├── chunks.json
├── embeddings.json
│
├── evaluation_questions.json
├── evaluation_results.json
├── failure_analysis.md
│
├── requirements.txt
└── .gitignore
```

The Part C university scoring workbook is maintained as a separate submission artifact.

## Privacy and Model Usage

- Answer generation runs locally using Ollama.
- Embeddings are generated locally.
- No paid cloud LLM API is required.
- Document questions and answers are processed by the local application and model.

## Limitations

- Answer quality depends on the supplied document and retrieval process.
- The evaluation contains only 25 predefined questions.
- Response times depend on the computer and system load.
- University scores are research-based assessments, not official institutional ratings.

## Acknowledgement

The AISHE 2023–24 report is published by the Ministry of Education, Government of India.

This project was developed as part of an internship assignment using publicly available information and open-source tools.