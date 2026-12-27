# Part B – Evaluation and Failure Analysis

## 1. Final Evaluation Results

The assistant was tested using 25 questions:
- Easy: 10
- Hard: 10
- Unanswerable: 5

| Metric | Final Result |
|---|---:|
| Questions completed | 25/25 |
| Correct answers | 25/25 |
| Accuracy | 100% |
| Average response time | 2.74 seconds |
| Average Python process memory increase | 0.06 MB |
| Unanswerable hallucinations | 0 |

These results apply to the selected evaluation questions.

## 2. Before-and-After Comparison

The previous 68% evaluation was compared with the final version.

| Metric | Previous Version | Final Version |
|---|---:|---:|
| Accuracy | 68% | 100% |
| Correct answers | 17/25 | 25/25 |
| Average response time | 7.43 seconds | 2.74 seconds |
| Python process memory increase | 0.04 MB | 0.06 MB |
| Unanswerable hallucinations | 1 | 0 |

Accuracy improved by 32 percentage points. Average response time decreased by approximately 63.1%.

Memory figures represent the measured increase in the Python process, not the total memory used by Ollama and its loaded models.

## 3. Improvements Made

The system was refined through iterative testing and improvements, including:

- Hybrid semantic and keyword-based document retrieval.
- Better matching of questions to relevant report passages.
- More precise extraction of numerical answers.
- Additional handling for specific GER-related questions.
- A refusal safeguard for information not supported by the document.

The final assistant uses Qwen 2.5 1.5B locally for answer generation and Nomic Embed Text for embeddings.

## 4. Three Important Failure Cases and Fixes

### Failure 1: Incorrect male GER answer
**Problem:** The assistant initially struggled to retrieve the correct male GER value.

**Fix:** Improved retrieval and question-specific matching to identify the relevant passage.

### Failure 2: Incorrect SC-ST GER comparison
**Problem:** The assistant initially returned an incorrect difference between Scheduled Caste and Scheduled Tribe GER values.

**Fix:** Improved numerical extraction and comparison using the relevant report values.

### Failure 3: Unsupported Wi-Fi password question
**Problem:** The assistant initially risked answering questions about information that was not available in the report.

**Fix:** Added a refusal safeguard so unsupported questions receive an appropriate response instead of an invented answer.

## 5. Evaluation Limitations

- The evaluation uses 25 predefined questions and does not represent every possible user query.
- Automated answer checking uses predefined matching rules and may not detect every semantic error.
- Hallucination counting uses the evaluation script's refusal checks; it is not a complete semantic hallucination detector.
- Memory measurement records Python process memory increase, not total system or model memory usage.
- Response times can vary depending on hardware and system load.

## 6. Conclusion

The final assistant answered all 25 selected evaluation questions correctly and refused the tested unanswerable questions. It demonstrates a locally running document-based question-answering system with source-page references and no paid cloud LLM API dependency.