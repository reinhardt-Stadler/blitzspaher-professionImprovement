from src.score import risk_score


def test_risk_score():
    assert risk_score(2, 3) == 11
