"""Compare a query result from Postgres with the expected answer from the YAML.

The agent is graded on RESULTS, not on the SQL text: many different queries
can return the same correct answer.
"""

import math
from datetime import datetime, timedelta
from decimal import Decimal
from datetime import timedelta

def duration_to_seconds(text):
    """Convert a Postgres duration ("8 days 31:55:37.66581") to seconds."""
    parts = text.split(" days ")  # ["8", "31:55:37.66581"]
    clock = parts[1].split(":")  # ["31", "55", "37.66581"]

    days = int(parts[0])
    hours = int(clock[0])
    minutes = int(clock[1])
    seconds = float(clock[2])

    return days * 86400 + hours * 3600 + minutes * 60 + seconds


def normalize(value):
    """Convert a value from Postgres to a form we can compare."""
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, timedelta):
        return value.total_seconds()
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d")
    if isinstance(value, str) and " days " in value:
        return duration_to_seconds(value)
    return value


def cells_equal(actual, expected):
    """Check if one cell from Postgres equals one cell from the YAML."""
    actual = normalize(actual)
    expected = normalize(expected)
    # Text (dates, categories) must match exactly.
    if isinstance(actual, str) or isinstance(expected, str):
        return actual == expected
    # Numbers: Postgres returns more decimals than the YAML, so allow a small difference.
    return math.isclose(actual, expected, abs_tol=0.001)


def compare_results(actual_rows, expected):
    """Check if the rows from Postgres match the expected value from the YAML."""
    # A single value in the YAML (96478) becomes one row with one cell: [[96478]].
    if not isinstance(expected, list):
        expected = [[expected]]
    if len(actual_rows) != len(expected):
        return False
    for i in range(len(actual_rows)):
        actual_row = actual_rows[i]
        expected_row = expected[i]
        if len(actual_row) != len(expected_row):
            return False
        for j in range(len(actual_row)):
            if not cells_equal(actual_row[j], expected_row[j]):
                return False
    return True

def test_duration_matches():
    assert compare_results([(timedelta(days=9, seconds=28537.66581),)], [["8 days 31:55:37.66581"]])