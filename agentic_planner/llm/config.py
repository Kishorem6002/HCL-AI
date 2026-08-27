import os
from dotenv import load_dotenv

# Load variables from .env
load_dotenv()


class LLMConfig:
    """Configuration for the LLM provider."""

    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    GROQ_MODEL = os.getenv(
        "GROQ_MODEL",
        "llama-3.3-70b-versatile"
    )

    @classmethod
    def validate(cls):
        """Validate required configuration."""

        if not cls.GROQ_API_KEY:
            raise ValueError(
                "GROQ_API_KEY is missing. "
                "Add it to the .env file."
            )

        return True