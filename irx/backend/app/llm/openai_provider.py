import json
from openai import AsyncOpenAI
from tenacity import retry, stop_after_attempt, wait_exponential
from app.llm.base import BaseLLMProvider, LLMResponse
from app.config import settings

class OpenAIProvider(BaseLLMProvider):
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
    async def generate(self, messages, model=None, temperature=0.2):
        model = model or settings.OPENAI_DEFAULT_MODEL
        resp = await self.client.chat.completions.create(model=model, messages=messages, temperature=temperature)
        return LLMResponse(content=resp.choices[0].message.content, model=model,
                           usage={"prompt": resp.usage.prompt_tokens, "completion": resp.usage.completion_tokens})

    async def generate_structured(self, messages, schema, model=None, temperature=0.1):
        model = model or settings.OPENAI_DEFAULT_MODEL
        system_addition = f"\n\nYou MUST return valid JSON matching exactly this schema:\n{json.dumps(schema, indent=2)}\n\nReturn ONLY the JSON object, no markdown, no explanation."
        msgs = list(messages)
        msgs[0] = {**msgs[0], "content": msgs[0]["content"] + system_addition}
        for attempt in range(3):
            resp = await self.generate(msgs, model=model, temperature=temperature)
            try:
                raw = resp.content.strip()
                if raw.startswith("```"): raw = raw.split("```")[1].lstrip("json").strip()
                return json.loads(raw)
            except json.JSONDecodeError as e:
                if attempt == 2: raise ValueError(f"Structured output failed after 3 attempts: {e}")
                msgs.append({"role": "assistant", "content": resp.content})
                msgs.append({"role": "user", "content": f"Invalid JSON: {e}. Return only the corrected JSON object."})
