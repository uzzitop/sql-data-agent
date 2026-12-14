import psycopg
from fastapi import FastAPI
from pydantic import BaseModel, Field

from sql_data_agent.config import connection_info


app = FastAPI()
FIXED_SQL = "SELECT count(*) FROM orders"

class QueryRequest(BaseModel):
    question: str = Field(min_length=1)


class QueryResponse(BaseModel):
    answer: str
    sql: str
    rows: list[list]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/query")
def query(request: QueryRequest) -> QueryResponse:
    with psycopg.connect(connection_info(reader=True)) as conn:
        rows = conn.execute(FIXED_SQL).fetchall()
    return QueryResponse(answer=f"There are {rows[0][0]} orders", sql=FIXED_SQL, rows=rows)