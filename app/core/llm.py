from functools import lru_cache
from langchain_google_genai import ChatGoogleGenerativeAI
from app.core.config import get_settings


@lru_cache(maxsize=1)
def get_llm():
    settings = get_settings()

    return ChatGoogleGenerativeAI(
        model=settings.chat_model,
        google_api_key=settings.google_api_key.get_secret_value(),
        temperature=0,
        max_retries=2
    )


if __name__ == "__main__":
    response = get_llm().invoke(
        "What is database connection pool exhaustion? Explain briefly."
    )
    print(response.content)