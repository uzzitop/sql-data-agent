from decimal import Decimal

from sql_data_agent.compare import compare_results


def test_single_value_matches():
    assert compare_results([(96478,)], 96478)

def test_double_value_matches():
    assert compare_results([(Decimal("2016"), Decimal("40470.98"))], [[2016, 40470.98]])

def test_different_value_does_not_match():
    assert not compare_results([(96477,)], 96478)

def test_different_row_count_does_not_match():
     assert not compare_results([(1,),(2,)],[[1]])
    