from app.core.config import settings


class LLM:
    def __init__(self):
        self.enabled = bool(settings.openai_api_key)
        self.client = None
        if self.enabled:
            from openai import OpenAI
            self.client = OpenAI(api_key=settings.openai_api_key, timeout=20.0, max_retries=1)

    def generate(self, system: str, user: str):
        if not self.enabled:
            return None
        response = self.client.chat.completions.create(
            model=settings.openai_model,
            temperature=0.0,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        )
        return (response.choices[0].message.content or '').strip() or None
