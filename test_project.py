
import json

import project


def test_normalize_topic():
    assert project.normalize_topic(
        "  Network   Security  "
    ) == "network security"


def test_trusted_domain():
    assert project.trusted_domain("https://owasp.org")
    assert project.trusted_domain("https://www.cisa.gov/example")
    assert not project.trusted_domain("https://example.com")
    assert not project.trusted_domain("http://owasp.org")
    assert not project.trusted_domain("https://fakeowasp.org")


def test_grade_written_answer():
    result = project.grade_written_answer(
        "confidentiality",
        "Confidentiality means keeping information private."
    )

    assert isinstance(result, tuple)
    assert len(result) == 2
    assert isinstance(result[0], bool)
    assert isinstance(result[1], float)
    assert result[0] is True


def test_empty_answer():
    result = project.grade_written_answer(
        "",
        "A firewall filters network traffic."
    )

    assert result[0] is False


def test_json_saving_and_loading(tmp_path):
    filename = str(tmp_path / "test.json")

    data = {
        "topic": "Cybersecurity",
        "answer": "Test information"
    }

    assert project.save_json(filename, data)
    assert project.load_json(filename, {}) == data


def test_knowledge_base_cache(tmp_path, monkeypatch):
    filename = str(tmp_path / "knowledge_base.json")

    monkeypatch.setattr(project, "KNOWLEDGE_FILE", filename)

    saved_data = {
        "topic": "network security",
        "answer": "Previously saved information",
        "sources": []
    }

    with open(filename, "w", encoding="utf-8") as file:
        json.dump({"network security": saved_data}, file)

    def unexpected_search(topic):
        raise AssertionError("Internet search should not happen.")

    monkeypatch.setattr(
        project,
        "search_trusted_sources",
        unexpected_search
    )

    result = project.get_research_information("Network Security")

    assert result == saved_data


def test_new_research_is_saved(tmp_path, monkeypatch):
    filename = str(tmp_path / "knowledge_base.json")

    monkeypatch.setattr(project, "KNOWLEDGE_FILE", filename)

    monkeypatch.setattr(
        project,
        "search_trusted_sources",
        lambda topic: [{
            "name": "CISA",
            "title": "Network Security",
            "url": "https://www.cisa.gov/example",
            "summary": "Network security protects computer systems."
        }]
    )

    monkeypatch.setattr(
        project,
        "extract_webpage_info",
        lambda url: None
    )

    monkeypatch.setattr(
        project,
        "search_wikipedia",
        lambda topic: []
    )

    result = project.get_research_information("Network Security")

    assert result is not None
    assert result["topic"] == "Network Security"

    saved = project.load_knowledge()

    assert "network security" in saved
    assert saved["network security"]["answer"] == result["answer"]


def test_build_quiz_questions():
    information = {
        "sources": [{
            "name": "CISA",
            "content": (
                "A firewall is a security system that "
                "monitors and filters incoming and outgoing "
                "network traffic to protect computer systems."
            )
        }]
    }

    questions = project.build_quiz_questions(information)

    assert len(questions) > 0
    assert "question" in questions[0]
    assert "reference" in questions[0]
    assert "source" in questions[0]


def test_record_lesson(tmp_path, monkeypatch):
    filename = str(tmp_path / "progress.json")

    monkeypatch.setattr(project, "PROGRESS_FILE", filename)

    project.record_lesson("Network Security")

    progress = project.load_progress()

    assert "Network Security" in progress["completed_lessons"]


def test_record_quiz_score(tmp_path, monkeypatch):
    filename = str(tmp_path / "progress.json")

    monkeypatch.setattr(project, "PROGRESS_FILE", filename)

    project.record_quiz_score("Firewalls", 4, 5)

    progress = project.load_progress()

    assert len(progress["quiz_scores"]) == 1
    assert progress["quiz_scores"][0]["topic"] == "Firewalls"
    assert progress["quiz_scores"][0]["score"] == 4
    assert progress["quiz_scores"][0]["total"] == 5


def test_load_missing_json(tmp_path):
    filename = str(tmp_path / "missing.json")

    result = project.load_json(filename, {})

    assert result == {}
