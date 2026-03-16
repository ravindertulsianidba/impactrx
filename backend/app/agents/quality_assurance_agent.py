import json
from app.llm.factory import get_llm_provider
from app.llm.task_routing import TaskType, get_model_for_task
from app.llm.prompt_registry import get_prompt
from app.schemas.qa_review import QAReview
from app.config import settings

class QualityAssuranceAgent:
    def __init__(self):
        self.llm = get_llm_provider()
        self.prompt = get_prompt("quality_assurance")
        self.task_type = TaskType.quality_assurance

    def _model(self):
        return get_model_for_task(settings.LLM_PRIMARY_PROVIDER, self.task_type, settings.OPENAI_DEFAULT_MODEL)

    async def run(self, context: dict) -> QAReview:
        schema = QAReview.model_json_schema()
        messages = [
            {"role": "system", "content": self.prompt.system_prompt},
            {"role": "user", "content": f"Review all outputs for this initiative:\n{json.dumps(context, indent=2)}"}
        ]
        data = await self.llm.generate_structured(messages, schema=schema, model=self._model())
        data["initiative_id"] = context.get("initiative_id", "")
        return QAReview(**data)
