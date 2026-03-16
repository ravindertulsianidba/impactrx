from fastapi import HTTPException, status

class ImpactRxException(HTTPException): pass

class NotFound(ImpactRxException):
    def __init__(self, resource: str):
        super().__init__(status_code=404, detail=f"{resource} not found.")

class Forbidden(ImpactRxException):
    def __init__(self, msg: str = "Permission denied."):
        super().__init__(status_code=403, detail=msg)

class Unauthorized(ImpactRxException):
    def __init__(self):
        super().__init__(status_code=401, detail="Not authenticated.", headers={"WWW-Authenticate": "Bearer"})

class WorkflowViolation(ImpactRxException):
    def __init__(self, msg: str):
        super().__init__(status_code=422, detail=msg)

class StopConditionTriggered(ImpactRxException):
    def __init__(self, reason: str, recommended_action: str):
        super().__init__(status_code=422, detail={"reason": reason, "recommended_action": recommended_action, "stop_condition": True})

class QualityAssuranceFailed(ImpactRxException):
    def __init__(self, issues: list):
        super().__init__(status_code=422, detail={"issues": issues, "qa_failed": True})

class BlueprintRequired(ImpactRxException):
    def __init__(self):
        super().__init__(status_code=422, detail="No approved Performance Blueprint. Assets cannot be generated without one.")
