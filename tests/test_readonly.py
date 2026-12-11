import psycopg
import pytest

from sql_data_agent.config import connection_info
from test_golden_sql import database_is_up


@pytest.mark.skipif(not database_is_up(), reason="Postgres is not running. Start it with: docker compose start")
def test_reader_can_select():
    with psycopg.connect(connection_info(reader=True)) as conn:
        rows = conn.execute("SELECT count(*) FROM orders").fetchall()
    assert rows[0][0] > 0


@pytest.mark.skipif(not database_is_up(), reason="Postgres is not running. Start it with: docker compose start")
def test_reader_cannot_delete():
    with psycopg.connect(connection_info(reader=True)) as conn:
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            conn.execute("DELETE FROM orders WHERE false")