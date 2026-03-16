import json, uuid
from app.llm.factory import get_llm_provider
from app.llm.task_routing import TaskType, get_model_for_task
from app.llm.prompt_registry import get_prompt
from app.schemas.performance_blueprint import PerformanceBlueprint
from app.config import settings

class BlueprintAgent:
    def __init__(self):
        self.llm = get_llm_provider()
        self.prompt = get_prompt("blueprint")
        self.task_type = TaskType.blueprint

    def _model(self):
        return get_model_for_task(settings.LLM_PRIMARY_PROVIDER, self.task_type, settings.OPENAI_DEFAULT_MODEL)

    async def run(self, context: dict) -> PerformanceBlueprint:
        schema = PerformanceBlueprint.model_json_schema()
        messages = [
            {"role": "system", "content": self.prompt.system_prompt},
            {"role": "user", "content": f"Create the Performance Blueprint for:\n{json.dumps(context, indent=2)}"}
        ]
        data = await self.llm.generate_structured(messages, schema=schema, model=self._model())
        data["blueprint_id"] = f"bp_{str(uuid.uuid4())[:8]}"
        data["initiative_id"] = context.get("initiative_id", "")
        return PerformanceBlueprint(**data)
