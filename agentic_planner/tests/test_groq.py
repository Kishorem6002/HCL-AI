from llm.client import LLMClient


def main():

    llm = LLMClient()

    response = llm.generate(
        system_prompt="You are a helpful assistant.",
        user_prompt="Reply with exactly: GROQ CONNECTION SUCCESS",
    )

    print("\nLLM RESPONSE:")
    print(response)


if __name__ == "__main__":
    main()