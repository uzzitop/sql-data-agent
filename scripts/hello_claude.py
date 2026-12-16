import anthropic

client = anthropic.Anthropic()

message = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=1024,
    messages=[{"role": "user", "content": "Explain in one sentence what SQL is."}],
)

for block in message.content:
    if block.type == "text":
        print(block.text)

print(message.usage)