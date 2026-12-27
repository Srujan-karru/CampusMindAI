
import json
import requests
import math
import time
import re


# ==========================================
# 1. LOAD DOCUMENT DATA
# ==========================================

with open("chunks.json", "r", encoding="utf-8") as file:
    chunks = json.load(file)

with open("embeddings.json", "r", encoding="utf-8") as file:
    embeddings = json.load(file)


# ==========================================
# 2. COSINE SIMILARITY
# ==========================================

def cosine_similarity(vector_a, vector_b):

    dot_product = sum(a * b for a, b in zip(vector_a, vector_b))

    magnitude_a = math.sqrt(sum(a * a for a in vector_a))
    magnitude_b = math.sqrt(sum(b * b for b in vector_b))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0

    return dot_product / (magnitude_a * magnitude_b)


# ==========================================
# 3. TEXT NORMALIZATION
# ==========================================

def normalize_categories(text):

    text = text.lower()

    replacements = {
        "scheduled castes": "sc",
        "scheduled caste": "sc",
        "scheduled tribes": "st",
        "scheduled tribe": "st",
        "gross enrolment ratio": "ger",
        "gross enrollment ratio": "ger"
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    return text


def tokenize(text):

    text = normalize_categories(text)

    return set(re.findall(r"\b[a-z0-9.]+\b", text))


# ==========================================
# 4. KEYWORD SIMILARITY
# ==========================================

def keyword_similarity(question, passage):

    question_words = tokenize(question)
    passage_words = tokenize(passage)

    stop_words = {
        "what", "is", "are", "was", "were",
        "the", "in", "of", "for", "to",
        "and", "a", "an", "how", "many",
        "much", "does", "do", "during",
        "between", "from", "with", "students",
        "student"
    }

    question_words -= stop_words
    passage_words -= stop_words

    if not question_words:
        return 0

    overlap = question_words.intersection(passage_words)

    return len(overlap) / len(question_words)


# ==========================================
# 5. DOCUMENT RETRIEVAL
# ==========================================

def search_documents(question):

    response = requests.post(
        "http://127.0.0.1:11434/api/embeddings",
        json={
            "model": "nomic-embed-text",
            "prompt": question
        },
        timeout=120
    )

    response.raise_for_status()

    question_embedding = response.json()["embedding"]

    question_words = tokenize(question)

    scores = []

    for index, passage_embedding in enumerate(embeddings):

        passage_text = chunks[index]["text"]
        passage_words = tokenize(passage_text)
        passage_lower = passage_text.lower()

        semantic_score = cosine_similarity(
            question_embedding,
            passage_embedding
        )

        keyword_score = keyword_similarity(
            question,
            passage_text
        )

        final_score = (
            0.65 * semantic_score
            + 0.35 * keyword_score
        )

        # SC and ST retrieval
        if "sc" in question_words and "sc" in passage_words:
            final_score += 0.12

        if "st" in question_words and "st" in passage_words:
            final_score += 0.12

        # Male GER retrieval
        if "male" in question_words and "female" not in question_words:

            if "for male students, ger is" in passage_lower:
                final_score += 1.00

            elif "male ger" in passage_lower:
                final_score += 0.50

        # Female GER retrieval
        if "female" in question_words:

            if "female ger has increased" in passage_lower:
                final_score += 0.50

            elif "for female students, it is" in passage_lower:
                final_score += 0.50

        # Female-male comparison retrieval
        if (
            "female" in question_words
            and "male" in question_words
            and "difference" in question_words
        ):

            if "for male students, ger is" in passage_lower:
                final_score += 1.50

            if "for female students, it is" in passage_lower:
                final_score += 1.50

        # SC-ST comparison retrieval
        if (
            "sc" in question_words
            and "st" in question_words
            and "difference" in question_words
        ):

            if "sc student ger" in passage_lower:
                final_score += 1.00

            if "st student ger" in passage_lower:
                final_score += 1.00

        # Private university retrieval
        if "private" in question_words and "university" in question_words:

            if "privately managed universities" in passage_lower:
                final_score += 1.00

            elif "private universities" in passage_lower:
                final_score += 0.50

        # Government university retrieval
        if "government" in question_words and "university" in question_words:

            if "government owned/managed universities" in passage_lower:
                final_score += 1.00

            elif "government universities" in passage_lower:
                final_score += 0.50

        # GER retrieval
        if "ger" in question_words and "ger" in passage_words:
            final_score += 0.05

        scores.append((final_score, index))

    scores.sort(reverse=True)

    # ======================================
    # MALE GER FILTER
    # ======================================

    if (
        "male" in question_words
        and "female" not in question_words
        and "ger" in question_words
    ):

        matching_scores = []

        for score, index in scores:

            passage = chunks[index]["text"].lower()

            if "for male students, ger is" in passage:
                matching_scores.append((score, index))

        if matching_scores:
            scores = matching_scores

    # ======================================
    # FEMALE-MALE COMPARISON FILTER
    # ======================================

    if (
        "female" in question_words
        and "male" in question_words
        and "difference" in question_words
    ):

        matching_scores = []

        for score, index in scores:

            passage = chunks[index]["text"].lower()

            if (
                "for male students, ger is" in passage
                and "for female students, it is" in passage
            ):
                matching_scores.append((score, index))

        if matching_scores:
            scores = matching_scores

    # ======================================
    # SC-ST COMPARISON FILTER
    # ======================================

    if (
        "sc" in question_words
        and "st" in question_words
        and "difference" in question_words
    ):

        matching_scores = []

        for score, index in scores:

            passage = chunks[index]["text"].lower()

            if (
                "sc student ger" in passage
                and "st student ger" in passage
            ):
                matching_scores.append((score, index))

        if matching_scores:
            scores = matching_scores

    # ======================================
    # SELECT TOP 5 PASSAGES
    # ======================================

    results = scores[:5]

    context = ""

    for score, index in results:

        context += (
            f"\nSource page: {chunks[index]['page']}\n"
            f"{chunks[index]['text']}\n"
        )

    return context, results


# ==========================================
# 6. ANSWER GENERATION
# ==========================================

def generate_answer(question, context):

    question_lower = question.lower()
    question_words = tokenize(question)

    # ======================================
    # PREVENT UNSUPPORTED WI-FI ANSWERS
    # ======================================

    asks_about_wifi = (
        "wi-fi" in question_lower
        or "wifi" in question_lower
        or "wireless" in question_lower
    )

    asks_for_fastest = (
        "fastest" in question_lower
        or "highest speed" in question_lower
        or "maximum speed" in question_lower
    )

    if asks_about_wifi and asks_for_fastest:

        explicit_wifi_speed = re.search(
            r"(?:fastest|highest|maximum)\s+.{0,30}(?:wi[\s-]?fi|wireless)"
            r"|(?:wi[\s-]?fi|wireless).{0,30}(?:fastest|highest|maximum)",
            context,
            re.IGNORECASE
        )

        if not explicit_wifi_speed:
            return "I cannot find this information in the provided document."

    # ======================================
    # MALE GER: PRECISE EXTRACTION
    # ======================================

    if (
        "male" in question_words
        and "female" not in question_words
        and "ger" in question_words
    ):

        male_match = re.search(
            r"for male students,\s*ger is\s*([0-9]+(?:\.[0-9]+)?)",
            context,
            re.IGNORECASE
        )

        if male_match:

            male_value = float(male_match.group(1))

            return (
                f"The GER for male students in 2023-24 is "
                f"{male_value:.1f}."
            )

        return "I cannot find this information in the provided document."

    # ======================================
    # SC-ST GER DIFFERENCE: PRECISE EXTRACTION
    # ======================================

    if (
        "sc" in question_words
        and "st" in question_words
        and "difference" in question_words
        and "ger" in question_words
    ):

        sc_match = re.search(
            r"\bSC\s+student\s+GER\s+has\s+increased\s+to\s+"
            r"([0-9]+(?:\.[0-9]+)?)\s+in\s+2023[-–]24",
            context,
            re.IGNORECASE
        )

        st_match = re.search(
            r"\bST\s+student\s+GER\s+is\s+"
            r"([0-9]+(?:\.[0-9]+)?)\s+in\s+2023[-–]24",
            context,
            re.IGNORECASE
        )

        if sc_match and st_match:

            sc_value = float(sc_match.group(1))
            st_value = float(st_match.group(1))

            difference = abs(sc_value - st_value)

            return (
                f"The SC GER in 2023-24 is {sc_value:.1f}, "
                f"and the ST GER is {st_value:.1f}. "
                f"The difference is {difference:.1f} percentage points."
            )

        return "I cannot find this information in the provided document."

    # ======================================
    # NORMAL LLM ANSWER GENERATION
    # ======================================

    prompt = f"""
You are a careful document-based question-answering assistant.

Answer the question using ONLY the supplied passages
from the AISHE 2023-24 report.

STRICT RULES:

1. Never use outside knowledge.
2. Never invent statistics, names, facts or rankings.
3. Every answer must be supported by the supplied passages.
4. Match every number with its correct category.
5. SC means Scheduled Caste.
6. ST means Scheduled Tribe.
7. Do not confuse male, female, SC, ST, government or private data.
8. Use the correct academic year.
9. Do not assume that two similar-looking figures refer to the same category.
10. If the answer cannot be established from the passages,
    reply exactly:
    "I cannot find this information in the provided document."
11. If conflicting figures cannot be resolved using the passages,
    refuse to answer.
12. Give a short and clear answer.

COMPARISON QUESTIONS:

1. Identify both values from the supplied passages.
2. Confirm that both values refer to the same academic year.
3. Confirm that both values refer to the requested categories.
4. Calculate the difference by subtracting the smaller value
   from the larger value.
5. For percentage values, express the difference in
   percentage points.
6. Never use a value from a different year or category.
7. If either value is missing, refuse to calculate.

UNANSWERABLE QUESTIONS:

1. Do not infer an answer from an unrelated list.
2. A university appearing in a list does not prove that
   it has the largest AI research laboratory.
3. Do not invent rankings, salaries, income figures
   or external statistics.
4. If the requested information is not explicitly supported
   by the passages, refuse.

SOURCE PASSAGES:

{context}

QUESTION:

{question}

ANSWER:
"""

    response = requests.post(
        "http://127.0.0.1:11434/api/generate",
        json={
            "model": "qwen2.5:1.5b",
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0
            }
        },
        timeout=300
    )

    response.raise_for_status()

    return response.json()["response"].strip()


# ==========================================
# 7. MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    question = input(
        "Ask a question about the AISHE report: "
    )

    start_time = time.time()

    context, results = search_documents(question)

    answer = generate_answer(question, context)

    end_time = time.time()

    print("\nAI ANSWER:")
    print(answer)

    print("\nSOURCES:")

    for score, index in results:

        print(
            f"Page {chunks[index]['page']} "
            f"(Relevance: {score:.4f})"
        )

    print(
        f"\nResponse time: {end_time - start_time:.2f} seconds"
    )
