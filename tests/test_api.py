import pytest
from fastapi.testclient import TestClient

from sql_data_agent.api import app
from test_golden_sql import database_is_up

client = TestClient(app)


@pytest.mark.skipif(not database_is_up(), reason="Postgres is not running. Start it with: docker compose start")
def test_query_returns_order_count():
    response = client.post("/query", json={"question": "How many orders are there?"})
    assert response.status_code == 200
    body = response.json()
    assert body["sql"] == "SELECT count(*) FROM orders"
    assert body["rows"] == [[99441]]


def test_empty_question_returns_422():
    response = client.post("/query", json={"question": ""})
    assert response.status_code == 422