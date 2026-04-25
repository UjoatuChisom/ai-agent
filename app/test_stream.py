def stream_response():
    text = "Hello from AI agent"

    for char in text:
        yield char


# Test it
for chunk in stream_response():
    print(chunk, end="")