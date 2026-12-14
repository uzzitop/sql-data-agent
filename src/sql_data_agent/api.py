from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI()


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
    return QueryResponse(answer="Fixed answer for now", sql="SELECT 1", rows=[[1]])