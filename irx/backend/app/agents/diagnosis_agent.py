import json
from app.llm.factory import get_llm_provider
from app.llm.task_routing import TaskType, get_model_for_task
from app.llm.prompt_registry import get_prompt
from app.schemas.diagnosis_record import DiagnosisRecord
from app.config import settings

class DiagnosisAgent:
    def __init__(self):
        self.llm = get_llm_provider()
        self.prompt = get_prompt("diagnosis")
        self.task_type = TaskType.diagnosis

    def _model(self):
        return get_model_for_task(settings.LLM_PRIMARY_PROVIDER, self.task_type, settings.OPENAI_DEFAULT_MODEL)

    async def run(self, context: dict) -> DiagnosisRecord:
        schema = DiagnosisRecord.model_json_schema()
        messages = [
            {"role": "system", "content": self.prompt.system_prompt},
            {"role": "user", "content": f"Diagnose this problem:\n{json.dumps(context, indent=2)}"}
        ]
        data = await self.llm.generate_structured(messages, schema=schema, model=self._model())
        data["initiative_id"] = context.get("initiative_id", "")
        return DiagnosisRecord(**data)
