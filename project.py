
import json
import os
import re
from urllib.parse import quote, urlparse

import requests
from bs4 import BeautifulSoup
from ddgs import DDGS


# ==========================================
# CYBERSAFE CONFIGURATION
# ==========================================

APP_NAME = "CYBERSAFE"
VERSION = "2.2"

KNOWLEDGE_FILE = "knowledge_base.json"
PROGRESS_FILE = "progress.json"

REQUEST_TIMEOUT = 12

TRUSTED_SOURCES = {
    "OWASP": "owasp.org",
    "CISA": "cisa.gov",
    "NIST": "nist.gov",
    "Cisco": "cisco.com"
}

HEADERS = {
    "User-Agent": "CyberSafeEducationalProject/2.2"
}

STOP_WORDS = {
    "about", "above", "after", "again", "against",
    "being", "between", "could", "their", "there",
    "these", "those", "which", "while", "where",
    "when", "what", "with", "from", "have", "this",
    "that", "them", "they", "your", "would", "should",
    "explain", "describe", "following", "concept",
    "information", "important", "because", "using",
    "used", "into", "also", "such", "than", "then",
    "very", "some", "more", "most", "each", "other"
}

SYNONYMS = {
    "malware": {
        "malicious software", "harmful software", "computer virus"
    },
    "phishing": {
        "fraudulent message", "fake email", "social engineering"
    },
    "firewall": {
        "traffic filter", "network security filter"
    },
    "encryption": {
        "encrypted", "converting data into ciphertext"
    },
    "authentication": {
        "identity verification", "verifying identity", "login verification"
    },
    "confidentiality": {
        "privacy", "keeping information secret", "private information"
    },
    "integrity": {
        "accuracy", "data consistency"
    },
    "availability": {
        "accessible", "keeping services available"
    },
    "backup": {
        "copy of data", "recovery copy"
    },
    "patch": {
        "software update", "security update", "fix"
    },
    "vulnerability": {
        "security weakness", "flaw", "weakness"
    },
    "multi-factor": {
        "two-factor", "2fa", "multiple verification steps"
    }
}


# ==========================================
# GENERAL FUNCTIONS
# ==========================================

def print_header(title):
    print("\n" + "=" * 60)
    print(title.center(60))
    print("=" * 60)


def normalize_topic(topic):
    if not isinstance(topic, str):
        return ""

    return re.sub(r"\s+", " ", topic.strip()).lower()


def load_json(filename, default):
    """Load JSON safely and return a copy of the default if necessary."""

    fallback = default.copy() if isinstance(default, (dict, list)) else default

    if not os.path.exists(filename):
        return fallback

    try:
        with open(filename, "r", encoding="utf-8") as file:
            data = json.load(file)

        if isinstance(data, type(default)):
            return data

        print(f"Warning: Invalid data format in {filename}.")
        return fallback

    except (OSError, json.JSONDecodeError) as error:
        print(f"Could not read {filename}: {error}")
        return fallback


def save_json(filename, data):
    """Save JSON safely using a temporary file."""

    temporary = filename + ".tmp"

    try:
        with open(temporary, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)

        os.replace(temporary, filename)
        return True

    except (OSError, TypeError, ValueError) as error:
        print(f"Could not save {filename}: {error}")

        if os.path.exists(temporary):
            try:
                os.remove(temporary)
            except OSError:
                pass

        return False


# ==========================================
# KNOWLEDGE BASE
# ==========================================

def load_knowledge():
    return load_json(KNOWLEDGE_FILE, {})


def save_knowledge(data):
    return save_json(KNOWLEDGE_FILE, data)


# ==========================================
# PROGRESS SYSTEM
# ==========================================

def load_progress():
    progress = load_json(
        PROGRESS_FILE,
        {
            "completed_lessons": [],
            "quiz_scores": []
        }
    )

    if not isinstance(progress, dict):
        progress = {}

    if not isinstance(progress.get("completed_lessons"), list):
        progress["completed_lessons"] = []

    if not isinstance(progress.get("quiz_scores"), list):
        progress["quiz_scores"] = []

    return progress


def save_progress(progress):
    return save_json(PROGRESS_FILE, progress)


def record_lesson(topic):
    progress = load_progress()

    if topic not in progress["completed_lessons"]:
        progress["completed_lessons"].append(topic)

    save_progress(progress)


def record_quiz_score(topic, score, total):
    progress = load_progress()

    progress["quiz_scores"].append({
        "topic": topic,
        "score": score,
        "total": total
    })

    save_progress(progress)


def view_progress():
    progress = load_progress()

    print_header("MY CYBERSAFE PROGRESS")

    print("\nCOMPLETED LESSONS")

    if progress["completed_lessons"]:
        for number, lesson in enumerate(
            progress["completed_lessons"], start=1
        ):
            print(f"{number}. {lesson}")
    else:
        print("No lessons completed yet.")

    print("\nQUIZ HISTORY")

    quizzes = progress["quiz_scores"]

    if not quizzes:
        print("No quizzes completed yet.")
        return

    total_score = 0
    total_questions = 0

    for number, quiz in enumerate(quizzes, start=1):
        if not isinstance(quiz, dict):
            continue

        topic = quiz.get("topic", "Unknown")
        score = quiz.get("score", 0)
        total = quiz.get("total", 0)

        print(f"{number}. {topic} - {score}/{total}")

        if isinstance(score, (int, float)) and isinstance(total, (int, float)):
            total_score += score
            total_questions += total

    if total_questions > 0:
        accuracy = total_score / total_questions * 100
        print(f"\nOverall accuracy: {accuracy:.1f}%")


# ==========================================
# TRUSTED SOURCE VALIDATION
# ==========================================

def trusted_domain(url):
    try:
        parsed = urlparse(url)

        if parsed.scheme.lower() != "https":
            return False

        if not parsed.hostname:
            return False

        if parsed.username or parsed.password:
            return False

        host = parsed.hostname.lower()

        return any(
            host == domain or host.endswith("." + domain)
            for domain in TRUSTED_SOURCES.values()
        )

    except (ValueError, AttributeError):
        return False


# ==========================================
# INTERNET SEARCH ENGINE
# ==========================================

def search_trusted_sources(topic):
    results = []

    print("\nSearching trusted cybersecurity sources...")

    try:
        with DDGS() as search_engine:

            for name, domain in TRUSTED_SOURCES.items():
                query = f"site:{domain} {topic}"

                try:
                    found = search_engine.text(
                        query,
                        max_results=3
                    )

                    for item in found or []:
                        url = (
                            item.get("href")
                            or item.get("url")
                            or ""
                        )

                        if not trusted_domain(url):
                            continue

                        results.append({
                            "name": name,
                            "title": item.get("title", "Untitled"),
                            "url": url,
                            "summary": (
                                item.get("body")
                                or item.get("snippet")
                                or ""
                            )
                        })

                except Exception as error:
                    print(f"{name} search error: {error}")

    except Exception as error:
        print(f"Search engine error: {error}")

    return results


# ==========================================
# WEBPAGE EXTRACTION
# ==========================================

def extract_webpage_info(url):
    if not trusted_domain(url):
        return None

    try:
        response = requests.get(
            url,
            headers=HEADERS,
            timeout=REQUEST_TIMEOUT,
            allow_redirects=True
        )

        response.raise_for_status()

        if not trusted_domain(response.url):
            return None

        content_type = response.headers.get("Content-Type", "").lower()

        if "text/html" not in content_type:
            return None

        soup = BeautifulSoup(response.text, "html.parser")

        for element in soup([
            "script", "style", "nav", "footer",
            "header", "noscript", "form"
        ]):
            element.decompose()

        paragraphs = []

        for paragraph in soup.find_all(["p", "li"]):
            text = re.sub(
                r"\s+",
                " ",
                paragraph.get_text(" ", strip=True)
            )

            if len(text) >= 45:
                paragraphs.append(text)

        paragraphs = list(dict.fromkeys(paragraphs))

        return "\n\n".join(paragraphs)[:5000] or None

    except requests.RequestException:
        return None

    except Exception:
        return None


# ==========================================
# WIKIPEDIA BACKGROUND SEARCH
# ==========================================

def search_wikipedia(topic):
    """Find relevant Wikipedia background articles."""

    if not isinstance(topic, str) or not topic.strip():
        return []

    url = "https://en.wikipedia.org/w/api.php"

    parameters = {
        "action": "query",
        "format": "json",
        "list": "search",
        "srsearch": topic,
        "srlimit": 8
    }

    try:
        response = requests.get(
            url,
            params=parameters,
            headers=HEADERS,
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()

        search_results = response.json().get(
            "query", {}
        ).get("search", [])

        topic_words = set(tokenize(topic))

        relevant_titles = []

        for result in search_results:
            title = result.get("title", "")
            title_words = set(tokenize(title))

            if not title_words or not topic_words:
                continue

            overlap = len(topic_words.intersection(title_words))
            relevance = overlap / len(topic_words)

            # Reject articles with weak title relevance.
            if relevance >= 0.5:
                relevant_titles.append(title)

        if not relevant_titles:
            return []

        page_parameters = {
            "action": "query",
            "format": "json",
            "prop": "extracts",
            "exintro": True,
            "explaintext": True,
            "exchars": 1200,
            "titles": "|".join(relevant_titles[:2])
        }

        page_response = requests.get(
            url,
            params=page_parameters,
            headers=HEADERS,
            timeout=REQUEST_TIMEOUT
        )

        page_response.raise_for_status()

        pages = page_response.json().get(
            "query", {}
        ).get("pages", {})

        results = []

        for page in pages.values():
            title = page.get("title", "Wikipedia article")
            extract = page.get("extract", "").strip()

            if not extract:
                continue

            results.append({
                "name": "Wikipedia (background reference)",
                "title": title,
                "url": (
                    "https://en.wikipedia.org/wiki/"
                    + quote(title.replace(" ", "_"))
                ),
                "content": extract
            })

        return results

    except Exception as error:
        print(f"Wikipedia search error: {error}")
        return []


# ==========================================
# MAIN RESEARCH FUNCTION
# ==========================================

def get_research_information(topic, use_cache=True):
    if not isinstance(topic, str) or not topic.strip():
        return None

    knowledge = load_knowledge()
    key = normalize_topic(topic)

    if use_cache and key in knowledge:
        cached = knowledge[key]

        if (
            isinstance(cached, dict)
            and isinstance(cached.get("sources"), list)
            and isinstance(cached.get("answer"), str)
        ):
            print("\nUsing saved research.")
            return cached

    print("\nResearching a new topic online...")

    results = search_trusted_sources(topic)

    sources = []
    information_parts = []

    for result in results:
        print(f"\nReading {result['name']}...")

        webpage = extract_webpage_info(result["url"])
        content = webpage or result.get("summary", "")

        if not content:
            continue

        source = {
            "name": result["name"],
            "title": result["title"],
            "url": result["url"],
            "content": content
        }

        sources.append(source)

        information_parts.append(
            f"SOURCE: {source['name']}\n"
            f"TITLE: {source['title']}\n\n"
            f"{content}"
        )

    wikipedia_results = search_wikipedia(topic)

    for result in wikipedia_results:
        sources.append(result)

        information_parts.append(
            f"SOURCE: {result['name']}\n"
            f"TITLE: {result['title']}\n\n"
            f"{result['content']}"
        )

    if not information_parts:
        return None

    information = {
        "topic": topic,
        "answer": "\n\n".join(information_parts),
        "sources": sources
    }

    knowledge[key] = information

    if save_knowledge(knowledge):
        print("\nResearch successfully saved to knowledge_base.json.")

    return information


# ==========================================
# DISPLAY SOURCES
# ==========================================


def display_sources(sources):
    print("\n--- SOURCES ---")

    if not isinstance(sources, list) or not sources:
        print("No sources available.")
        return

    for number, source in enumerate(sources, start=1):

        # Handle sources saved as plain text
        if isinstance(source, str):
            print(f"\n{number}. Source")
            print(source)
            continue

        # Skip invalid source formats
        if not isinstance(source, dict):
            continue

        print(f"\n{number}. {source.get('name', 'Source')}")

        title = source.get("title", "")
        if title:
            print(f"Title: {title}")

        url = source.get("url", "")
        if url:
            print(f"URL: {url}")

        summary = source.get("summary", "")
        if summary:
            print(f"Summary: {summary}")

        content = source.get("content", "")
        if content:
            print(f"Content: {content}")


def research_topic():
    print_header("CYBERSAFE RESEARCH")

    topic = input("\nEnter a cybersecurity topic: ").strip()

    if not topic:
        print("Please enter a topic.")
        return

    information = get_research_information(topic)

    if information is None:
        print("\nNo research results found.")
        print("Check your internet connection.")
        return

    print_header("RESEARCH RESULTS")
    print(information["answer"])
    display_sources(information["sources"])


# ==========================================
# LEARNING SYSTEM
# ==========================================

def learn_cybersecurity():
    print_header("CYBERSAFE LEARNING")

    topic = input("\nWhat would you like to learn about? ").strip()

    if not topic:
        print("Please enter a topic.")
        return

    information = get_research_information(topic)

    if information is None:
        print("\nCould not retrieve learning material.")
        return

    print_header("YOUR LESSON")
    print(information["answer"])

    display_sources(information["sources"])

    record_lesson(topic)

    print("\nLesson saved to your progress!")


# ==========================================
# QUIZ QUESTION GENERATION
# ==========================================

def tokenize(text):
    words = re.findall(
        r"[a-z0-9+#-]+",
        text.lower()
    )

    return [
        word for word in words
        if len(word) > 2 and word not in STOP_WORDS
    ]


def split_sentences(text):
    cleaned = re.sub(r"\s+", " ", text)

    sentences = re.split(
        r"(?<=[.!?])\s+",
        cleaned
    )

    return [
        sentence.strip()
        for sentence in sentences
        if len(sentence.split()) >= 9
        and len(sentence) <= 420
    ]



def build_quiz_questions(information, limit=5):
    questions = []
    seen = set()

    if not isinstance(information, dict):
        return questions

    sources = information.get("sources", [])

    if not isinstance(sources, list):
        sources = []

    # Read information from every available source format.
    for source in sources:
        if isinstance(source, dict):
            content = source.get("content", "")
            summary = source.get("summary", "")
            source_name = source.get("name", "Research source")

            text_to_read = f"{content} {summary}"

        elif isinstance(source, str):
            text_to_read = source
            source_name = "Research source"

        else:
            continue

        for sentence in split_sentences(text_to_read):
            words = tokenize(sentence)

            if len(words) < 7:
                continue

            key = normalize_topic(sentence)

            if key in seen:
                continue

            seen.add(key)
            lower = sentence.lower()

            if any(term in lower for term in (
                " is ", " are ", " refers to ", " means "
            )):
                question = (
                    "Explain the key term or idea "
                    "described in this statement."
                )

            elif any(term in lower for term in (
                "protect", "prevent", "reduce", "secure"
            )):
                question = (
                    "What security purpose or benefit "
                    "does this statement describe?"
                )

            elif any(term in lower for term in (
                "for example", "such as", "including"
            )):
                question = (
                    "Describe the examples mentioned "
                    "and what they illustrate."
                )

            else:
                question = (
                    "Summarize the main cybersecurity "
                    "idea in this statement."
                )

            questions.append({
                "question": question,
                "reference": sentence,
                "source": source_name
            })

            if len(questions) >= limit:
                return questions

    # If the sources did not provide enough sentences,
    # use the saved research answer as a fallback.
    answer = information.get("answer", "")

    if isinstance(answer, str):
        for sentence in split_sentences(answer):
            words = tokenize(sentence)

            if len(words) < 7:
                continue

            key = normalize_topic(sentence)

            if key in seen:
                continue

            seen.add(key)

            questions.append({
                "question": (
                    "Summarize the main cybersecurity "
                    "idea in this statement."
                ),
                "reference": sentence,
                "source": "Saved research"
            })

            if len(questions) >= limit:
                break

    return questions



# Compatibility alias for older test versions.
def generate_quiz_questions(information):
    return build_quiz_questions({
        "sources": [{
            "content": information,
            "name": "Research source"
        }]
    })


# ==========================================
# WRITTEN ANSWER CHECKER
# ==========================================

def important_concepts(text):
    if not isinstance(text, str):
        return set()

    words = set(tokenize(text))
    concepts = set(words)
    normalized = text.lower()

    for term, alternatives in SYNONYMS.items():
        if (
            term in normalized
            or any(alias in normalized for alias in alternatives)
        ):
            concepts.add(term)

    return concepts


def grade_written_answer(user_answer, reference):
    if not isinstance(user_answer, str) or not isinstance(reference, str):
        return False, 0.0

    user_concepts = important_concepts(user_answer)
    reference_concepts = important_concepts(reference)

    if not user_concepts or not reference_concepts:
        return False, 0.0

    expected_words = set(tokenize(reference))
    user_words = set(tokenize(user_answer))

    if not expected_words:
        return False, 0.0

    overlap = (
        len(expected_words.intersection(user_words))
        / len(expected_words)
    )

    synonym_hits = 0

    lower_user = user_answer.lower()
    lower_reference = reference.lower()

    for term, alternatives in SYNONYMS.items():
        if term in lower_reference:
            if (
                term in lower_user
                or any(alias in lower_user for alias in alternatives)
            ):
                synonym_hits += 1

    score = min(1.0, overlap + 0.20 * synonym_hits)

    return score >= 0.30, score


def check_written_answer(user_answer, expected_answer):
    return grade_written_answer(
        user_answer,
        expected_answer
    )[0]


# ==========================================
# QUIZ SYSTEM
# ==========================================

def run_quiz(topic, questions):
    if not questions:
        print("\nNot enough information to create a quiz.")
        return

    score = 0

    print_header(f"CYBERSAFE QUIZ: {topic}")

    print(f"\nYou have {len(questions)} questions.")
    print("Answer in your own words.")
    print("Automatic grading is approximate.")

    for number, item in enumerate(questions, start=1):
        print(f"\nQUESTION {number}/{len(questions)}")
        print(item["question"])

        answer = input("\nYour answer: ").strip()

        if not answer:
            print("No answer entered.")
            print("Reference:", item["reference"])
            continue

        correct, coverage = grade_written_answer(
            answer,
            item["reference"]
        )

        if correct:
            score += 1
            print(
                f"\nGood work! Key ideas detected "
                f"({coverage * 100:.0f}% approximate match)."
            )
        else:
            print(
                f"\nSome important ideas may be missing "
                f"({coverage * 100:.0f}% approximate match)."
            )
            print("\nReference answer:")
            print(item["reference"])

        print("Source:", item["source"])

    total = len(questions)
    percentage = score / total * 100

    print_header("QUIZ RESULTS")

    print(f"Score: {score}/{total}")
    print(f"Result: {percentage:.1f}%")

    if percentage >= 80:
        print("Excellent work!")
    elif percentage >= 60:
        print("Good effort. Keep learning!")
    else:
        print("Review the lesson and try again.")

    record_quiz_score(topic, score, total)

    print("\nYour result has been saved!")


def start_quiz():
    print_header("CYBERSAFE QUIZ")

    topic = input("\nEnter a cybersecurity topic: ").strip()

    if not topic:
        print("Please enter a topic.")
        return

    information = get_research_information(topic)

    if information is None:
        print("\nCould not retrieve quiz material.")
        return

    questions = build_quiz_questions(information)

    run_quiz(topic, questions)


# ==========================================
# SELF TESTS
# ==========================================

def run_self_tests():
    checks = [
        (
            "Trusted domain accepted",
            trusted_domain("https://www.cisa.gov/example")
        ),
        (
            "Untrusted domain rejected",
            not trusted_domain("https://example.com")
        ),
        (
            "HTTP connection rejected",
            not trusted_domain("http://www.cisa.gov")
        ),
        (
            "Topic normalization works",
            normalize_topic("  Network   Security ")
            == "network security"
        ),
        (
            "Empty answer rejected",
            not grade_written_answer(
                "",
                "A firewall filters network traffic."
            )[0]
        )
    ]

    test_file = "cybersafe_test.json"

    try:
        test_data = {"test": "CyberSafe"}
        saved = save_json(test_file, test_data)
        loaded = load_json(test_file, {})

        checks.append((
            "JSON saving and loading works",
            saved and loaded == test_data
        ))

    finally:
        if os.path.exists(test_file):
            os.remove(test_file)

    print_header("CYBERSAFE SELF-TESTS")

    passed = 0

    for description, result in checks:
        if result:
            print(f"[PASS] {description}")
            passed += 1
        else:
            print(f"[FAIL] {description}")

    print(f"\n{passed}/{len(checks)} tests passed.")

    return passed == len(checks)


# ==========================================
# ABOUT
# ==========================================

def show_about():
    print_header("ABOUT CYBERSAFE")

    print(f"Version: {VERSION}")

    print(
        "\nCyberSafe is a cybersecurity learning "
        "and research application."
    )

    print("\nFeatures:")
    print("- Trusted cybersecurity research")
    print("- Internet-based learning")
    print("- Topic-based quizzes")
    print("- Written answer checking")
    print("- Progress tracking")
    print("- Saved research")
    print("- Quiz history")

    print(
        "\nAnswer checking is approximate, not "
        "a human or AI assessment."
    )

    print(
        "\nAlways verify important security advice "
        "using the original sources."
    )


# ==========================================
# MAIN MENU
# ==========================================

def main():
    while True:
        print_header(
            "CYBERSAFE - CYBERSECURITY LEARNING TOOL"
        )

        print("1. Learn Cybersecurity")
        print("2. Take a Cybersecurity Quiz")
        print("3. Research a Cybersecurity Topic")
        print("4. View My Progress")
        print("5. Run Self-Tests")
        print("6. About CyberSafe")
        print("0. Exit")

        choice = input("\nChoose an option: ").strip()

        if choice == "1":
            learn_cybersecurity()
        elif choice == "2":
            start_quiz()
        elif choice == "3":
            research_topic()
        elif choice == "4":
            view_progress()
        elif choice == "5":
            run_self_tests()
        elif choice == "6":
            show_about()
        elif choice == "0":
            print("\nThank you for using CyberSafe!")
            print("Keep learning and stay safe online.")
            break
        else:
            print("\nInvalid choice. Enter a number from 0 to 6.")

        input("\nPress Enter to return to the main menu...")


if __name__ == "__main__":
 main()
