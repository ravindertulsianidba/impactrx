import json
from anthropic import AsyncAnthropic
from tenacity import retry, stop_after_attempt, wait_exponential
from app.llm.base import BaseLLMProvider, LLMResponse
from app.config import settings

class AnthropicProvider(BaseLLMProvider):
    def __init__(self):
        self.client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
    async def generate(self, messages, model=None, temperature=0.2):
        model = model or settings.ANTHROPIC_DEFAULT_MODEL
        system = next((m["content"] for m in messages if m["role"] == "system"), "")
        user_msgs = [m for m in messages if m["role"] != "system"]
        resp = await self.client.messages.create(model=model, max_tokens=4096,
            system=system, messages=user_msgs, temperature=temperature)
        return LLMResponse(content=resp.content[0].text, model=model)

    async def generate_structured(self, messages, schema, model=None, temperature=0.1):
        model = model or settings.ANTHROPIC_DEFAULT_MODEL
        msgs = list(messages)
        msgs[0] = {**msgs[0], "content": msgs[0]["content"] + f"\n\nReturn only valid JSON matching: {json.dumps(schema)}"}
        for attempt in range(3):
            resp = await self.generate(msgs, model=model, temperature=temperature)
            try:
                raw = resp.content.strip().lstrip("```json").rstrip("```").strip()
                return json.loads(raw)
            except json.JSONDecodeError as e:
                if attempt == 2: raise ValueError(f"Structured output failed: {e}")
                msgs.append({"role": "assistant", "content": resp.content})
                msgs.append({"role": "user", "content": f"Fix JSON error: {e}. Return only JSON."})
