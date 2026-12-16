import anthropic
from pathlib import Path
from pydantic import BaseModel
from sql_data_agent.config import Settings

MODEL = "claude-opus-5-5"


def ask_claude(question):
    settings = Settings()
    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
    message = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        messages=[{"role": "user", "content": question}],
    )
    for block in message.content:
        if block.type == "text":
            return block.text
    return ""

class SqlAnswer(BaseModel):
    sql: str
    explanation: str


def write_sql(question):
    settings = Settings()
    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
    dictionary = Path("context/olist.md").read_text(encoding="utf-8")
    system = (
        "You write one PostgreSQL SELECT query that answers the user's question. "
        "Use only the tables and columns described below.\n\n" + dictionary
    )
    response = client.messages.parse(
        model=MODEL,
        max_tokens=4096,
        system=system,
        messages=[{"role": "user", "content": question}],
        output_format=SqlAnswer,
    )
    return response.parsed_output