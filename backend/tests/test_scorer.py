# Put this file in backend/tests/ and run `python -m pytest` from backend/.
from scorer import calculate_score, get_grade


def test_irrelevant_resume_is_capped():
    result = calculate_score(0.10, 1.0, 1.0, 1.0, 0, 10)
    assert result["overall_score"] == 42.0
    assert result["penalty_applied"]


def test_empty_resume_is_not_suitable():
    result = calculate_score(0, 0, 0, 0, 0, 10, is_empty_resume=True)
    assert result["grade"] == "Not Suitable"


def test_grade_boundaries():
    assert get_grade(80) == "Excellent Match"
    assert get_grade(64.9) == "Average Match"
