from mem0.llms.deepseek import DeepSeekLLM


if __name__ == "__main__":
    import os

    c = DeepSeekLLM(
        {
            "deepseek_base_url": "http://127.0.0.1:9355/zen/go/v1",
            "model": "deepseek-v4.1-flash",
            "api_key": os.environ["OPENCODE_GO_API_KEY"],
        }
    )

    messages = [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Hello"},
    ]

    print(c.generate_response(messages))
