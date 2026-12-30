
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI


BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


class LLMManager:

    def __init__(self):

        self.provider = os.getenv(
            "LLM_PROVIDER", "groq"
        ).lower()

        self.llm = self._initialize_llm()

    def _initialize_llm(self):

        if self.provider == "groq":

            api_key = os.getenv("GROQ_API_KEY")

            if not api_key:
                raise ValueError("GROQ_API_KEY is missing in .env")

            return ChatGroq(
                groq_api_key=api_key,
                model_name="qwen/qwen3.8-27b",
                temperature=0.1,
                max_tokens=800
            )

        elif self.provider == "openai":

            api_key = os.getenv("OPENAI_API_KEY")

            if not api_key:
                raise ValueError("OPENAI_API_KEY is missing in .env")

            return ChatOpenAI(
                api_key=api_key,
                model="gpt-4o-mini",
                temperature=0.1,
                max_tokens=800
            )

        else:
            raise ValueError(
                f"Unsupported LLM provider: {self.provider}"
            )

    def get_llm(self):
        return self.llm

