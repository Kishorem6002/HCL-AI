from typing import Type, TypeVar
import json

from ollama import Client
from pydantic import BaseModel

from llm.config import LLMConfig


T = TypeVar("T", bound=BaseModel)


class LLMClient:
    """
    Central local LLM client.

    All agents communicate with the LLM through this class.
    Agents should never directly create an Ollama client.
    """

    def __init__(self):
        self.client = Client(
            host="http://localhost:11434"
        )

        self.model = "qwen2.5:3b"

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.2,
    ) -> str:
        """
        Generate a normal text response.
        """

        response = self.client.chat(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                },
            ],
            options={
                "temperature": temperature,
            },
        )

        content = response["message"]["content"]

        if not content:
            raise ValueError(
                "LLM returned an empty response."
            )

        return content

    def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        response_schema: Type[T],
        temperature: float = 0.1,
    ) -> T:
        """
        Generate structured output using the local LLM
        and validate it with Pydantic.
        """

        response = self.client.chat(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                },
            ],
            format="json",
            options={
                "temperature": temperature,
            },
        )

        content = response["message"]["content"]

        if not content:
            raise ValueError(
                "LLM returned an empty response."
            )

        try:
            payload = json.loads(content)
        except json.JSONDecodeError as e:
            raise ValueError(
                f"LLM returned invalid JSON:\n{content}"
            ) from e

        return response_schema.model_validate(payload)