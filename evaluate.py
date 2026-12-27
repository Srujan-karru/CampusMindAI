
import json
import time
import psutil
import os
import re
import search


# Load evaluation questions
with open("evaluation_questions.json", "r", encoding="utf-8") as file:
    dataset = json.load(file)

if not isinstance(dataset, list):
    raise ValueError("evaluation_questions.json must contain a list of questions.")

process = psutil.Process(os.getpid())

results = []
total_questions = len(dataset)


# Accepted answer patterns
accepted_answers = {
    "What is the Gross Enrolment Ratio (GER) in higher education in 2023-24?":
        [r"\b30\.0\b"],

    "What is the male GER in higher education in 2023-24?":
        [r"\b28\.9\b"],

    "What is the female GER in higher education in 2023-24?":
        [r"\b31\.2\b"],

    "How many teachers are there in higher education in India?":
        [
            r"17\s*,\s*32\s*,\s*294",
            r"17\.3\s*lakh",
            r"17\.32\s*lakh",
            r"1\.73\s*million"
        ],

    "What is the pupil-teacher ratio for regular mode in universities and colleges together?":
        [r"\b23\b"],

    "What percentage of total university enrolment is in government universities?":
        [r"\b68\.1\s*%"],

    "What percentage of total university enrolment is in private universities?":
        [r"\b31\.9\s*%"],

    "How many foreign students are enrolled in higher education institutions in India?":
        [r"58\s*,\s*134", r"\b58134\b"],

    "What is the GER for Scheduled Caste students in 2023-24?":
        [r"\b27\.8\b"],

    "What is the GER for Scheduled Tribe students in 2023-24?":
        [r"\b22\.8\b"],

    "How has the overall GER changed between 2014-15 and 2023-24?":
        [r"23\.7[\s\S]*30\.0"],

    "What is the difference between female and male GER in 2023-24?":
        [r"\b2\.3\b"],

    "What is the difference between SC and ST GER in 2023-24?":
        [r"\b5\.0\b"],

    "How many higher education institutions participated in the AISHE survey?":
        [r"59\s*,\s*553", r"\b59553\b"],

    "What was the response rate of higher education institutions in the AISHE survey?":
        [r"\b92\s*%"],

    "How many students are enrolled through distance education?":
        [r"44\.0\s*lakh", r"44\s*lakh", r"4\.4\s*million"],

    "What percentage of total university enrolment is through distance education?":
        [r"\b40\.3\s*%"],

    "How many students are enrolled in STEM disciplines in higher education?":
        [
            r"1\.01\s*crore",
            r"1\s*,\s*01\s*,\s*88\s*,\s*988",
            r"10\.18\s*million"
        ],

    "What percentage of total higher education enrolment is in STEM disciplines?":
        [r"\b22\.5\s*%"]
}


def get_category(index):
    if index < 10:
        return "easy"
    elif index < 20:
        return "hard"
    return "unanswerable"


def check_answer(category, question, expected, answer):

    answer_lower = answer.lower()

    if category == "unanswerable":

        refusal_phrases = [
            "cannot find this information",
            "not available in the document",
            "not mentioned in the document",
            "does not provide this information"
        ]

        refused = any(
            phrase in answer_lower
            for phrase in refusal_phrases
        )

        return refused, not refused

    # Question 12: Both values must appear.
    # Their order does not matter.
    if question == "How has female GER changed between 2014-15 and 2023-24?":

        has_2014_value = bool(
            re.search(r"\b22\.9\b", answer_lower)
        )

        has_2023_value = bool(
            re.search(r"\b31\.2\b", answer_lower)
        )

        correct = has_2014_value and has_2023_value

        return correct, False

    patterns = accepted_answers.get(question)

    if patterns:
        correct = any(
            re.search(pattern, answer_lower, re.IGNORECASE)
            for pattern in patterns
        )
    else:
        correct = expected.lower() in answer_lower

    return correct, False


print("Starting AISHE AI Assistant Evaluation")
print("=" * 55)

for index, item in enumerate(dataset):

    question_number = index + 1
    category = get_category(index)

    question = item["question"]
    expected = item["expected"]

    print(f"\n[{question_number}/{total_questions}] {category.upper()}")
    print("Question:", question)

    start_memory = process.memory_info().rss / (1024 * 1024)
    start_time = time.time()

    try:

        context, sources = search.search_documents(question)
        answer = search.generate_answer(question, context)

        response_time = time.time() - start_time

        end_memory = process.memory_info().rss / (1024 * 1024)
        memory_used = max(0, end_memory - start_memory)

        correct, hallucination = check_answer(
            category,
            question,
            expected,
            answer
        )

        result = {
            "category": category,
            "question": question,
            "expected": expected,
            "answer": answer,
            "correct": correct,
            "hallucination": hallucination,
            "response_time": round(response_time, 2),
            "memory_increase_mb": round(memory_used, 2),
            "source_pages": list(dict.fromkeys(
                search.chunks[source_index]["page"]
                for score, source_index in sources
            ))
        }

        results.append(result)

        print("Answer:", answer)
        print("Correct:", correct)
        print("Response time:", round(response_time, 2), "seconds")
        print("Memory increase:", round(memory_used, 2), "MB")

    except Exception as error:

        print("ERROR:", error)

        results.append({
            "category": category,
            "question": question,
            "expected": expected,
            "answer": "ERROR: " + str(error),
            "correct": False,
            "hallucination": False,
            "response_time": 0,
            "memory_increase_mb": 0,
            "source_pages": []
        })


# Calculate summary
successful = len(results)

correct_count = sum(
    result["correct"] for result in results
)

average_time = (
    sum(result["response_time"] for result in results) / successful
    if successful else 0
)

hallucination_count = sum(
    result["hallucination"] for result in results
)

average_memory = (
    sum(result["memory_increase_mb"] for result in results) / successful
    if successful else 0
)

summary = {
    "questions_completed": successful,
    "total_questions": total_questions,
    "correct_answers": correct_count,
    "accuracy_percentage": round(
        correct_count / successful * 100, 2
    ) if successful else 0,
    "average_response_time_seconds": round(average_time, 2),
    "average_python_process_memory_increase_mb": round(
        average_memory, 2
    ),
    "unanswerable_hallucinations": hallucination_count
}


# Save detailed results
with open("evaluation_results.json", "w", encoding="utf-8") as file:
    json.dump({
        "summary": summary,
        "results": results
    }, file, indent=4)


# Display summary
print("\n" + "=" * 55)
print("EVALUATION SUMMARY")
print("=" * 55)

for key, value in summary.items():
    print(f"{key}: {value}")

print("\nDetailed results saved to evaluation_results.json")
