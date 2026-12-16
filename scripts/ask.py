import sys

import psycopg

from sql_data_agent.config import connection_info
from sql_data_agent.llm import write_sql

question = sys.argv[1]
answer = write_sql(question)
print(answer.sql)
print(answer.explanation)

with psycopg.connect(connection_info(reader=True)) as conn:
    rows = conn.execute(answer.sql).fetchall()

for row in rows:
    print(row)