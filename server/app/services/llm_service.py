import httpx
from openai import OpenAI
from app.config import settings
from app.utils.prompts import build_prompt

def generate_answer(question, context, history):
    prompt = build_prompt(question, context, history)
    provider = settings.llm_provider.lower().strip()

    if provider == "openai":
        if not settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY is not configured. Add it to server/.env or use LLM_PROVIDER=ollama.")
        client = OpenAI(api_key=settings.openai_api_key)
        result = client.chat.completions.create(
            model=settings.openai_model,
            temperature=0,
            messages=[
                {"role": "system", "content": "Follow the document-grounding rules exactly."},
                {"role": "user", "content": prompt}
            ]
        )
        return result.choices[0].message.content.strip()

    if provider == "ollama":
        url = settings.ollama_base_url.rstrip("/") + "/api/chat"
        result = httpx.post(url, json={
            "model": settings.ollama_model,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "options": {"temperature": 0}
        }, timeout=120)
        result.raise_for_status()
        return result.json()["message"]["content"].strip()

    raise RuntimeError("LLM_PROVIDER must be openai or ollama.")
