import anthropic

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