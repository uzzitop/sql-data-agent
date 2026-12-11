import os

import psycopg
import pytest
from dotenv import load_dotenv

from sql_data_agent.compare import compare_results
# Reuses the loader you already wrote (same as importing compare_results).
from test_golden_questions import load_questions

load_dotenv()


# Same connection text as ver_tipos.py, inside a function (like load_olist.py).
def connection_info():
    return (
        f"host=127.0.0.1 port=5432 connect_timeout=5 "
        f"dbname={os.environ['POSTGRES_DB']} "
        f"user={os.environ['POSTGRES_USER']} "
        f"password={os.environ['POSTGRES_PASSWORD']}"
    )


def database_is_up():
    try:
        with psycopg.connect(connection_info()):
            return True
    except psycopg.OperationalError:
        return False


# Runs test_golden_sql once per question
@pytest.mark.skipif(not database_is_up(), reason="Postgres is not running. Start it with: docker compose start")
@pytest.mark.parametrize("question", load_questions())
def test_golden_sql(question):
    with psycopg.connect(connection_info()) as conn:
        actual_rows = conn.execute(question["sql"]).fetchall()
    assert compare_results(actual_rows, question["expected"]), f"Question {question['id']} returned {actual_rows}"