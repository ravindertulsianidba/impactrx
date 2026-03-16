import json, uuid
from app.llm.factory import get_llm_provider
from app.llm.task_routing import TaskType, get_model_for_task
from app.llm.prompt_registry import get_prompt
from app.config import settings

class ScenarioGenerationAgent:
    def __init__(self):
        self.llm = get_llm_provider()
        self.prompt = get_prompt("scenario_generation")
        self.task_type = TaskType.scenario_generation

    def _model(self):
        return get_model_for_task(settings.LLM_PRIMARY_PROVIDER, self.task_type, settings.OPENAI_DEFAULT_MODEL)

    async def run(self, context: dict) -> dict:
        messages = [
            {"role": "system", "content": self.prompt.system_prompt},
            {"role": "user", "content": json.dumps(context)}
        ]
        return await self.llm.generate_structured(messages, schema={}, model=self._model())
