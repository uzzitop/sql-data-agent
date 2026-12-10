from pathlib import Path

import yaml


def load_questions():
    path = Path(__file__).parent / "golden" / "questions.yaml"
    with open(path, encoding="utf-8") as f:
        questions = yaml.safe_load(f)
    return questions


def test_yaml_is_list():
    questions = load_questions()
    assert isinstance(questions, list), "The YAML must be a list of questions"


def test_ids_are_unique():
    questions = load_questions()
    seen = set()
    for question in questions:
        assert question["id"] not in seen, f"Id {question['id']} is repeated"
        seen.add(question["id"])


def test_required_fields():
    questions = load_questions()
    fields = ["id", "category", "question", "sql", "expected"]
    for question in questions:
        for field in fields:
            assert field in question, f"Missing {field} in question {question['id']}"


def test_category_is_valid():
    questions = load_questions()
    valid_categories = ["easy", "join", "dates"]
    for question in questions:
        assert question["category"] in valid_categories, (
            f"Category {question['category']} is not valid in question {question['id']}"
        )
