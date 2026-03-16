from fastapi import APIRouter
from app.api.v1 import (auth, organisations, workspaces, initiatives, workflow,
    blueprints, assets, reviews, audit, capability_systems, scenarios,
    governance, measurement, decisions)

api_router = APIRouter()
api_router.include_router(auth.router,               prefix="/auth",               tags=["Auth"])
api_router.include_router(organisations.router,      prefix="/organisations",      tags=["Organisations"])
api_router.include_router(workspaces.router,         prefix="/workspaces",         tags=["Workspaces"])
api_router.include_router(initiatives.router,        prefix="/initiatives",        tags=["Initiatives"])
api_router.include_router(workflow.router,           prefix="/workflow",           tags=["Workflow"])
api_router.include_router(blueprints.router,         prefix="/blueprints",         tags=["Blueprints"])
api_router.include_router(assets.router,             prefix="/assets",             tags=["Assets"])
api_router.include_router(reviews.router,            prefix="/reviews",            tags=["Reviews"])
api_router.include_router(audit.router,              prefix="/audit",              tags=["Audit"])
api_router.include_router(capability_systems.router, prefix="/capability-systems", tags=["Capability Systems"])
api_router.include_router(scenarios.router,          prefix="/scenarios",          tags=["Scenarios"])
api_router.include_router(governance.router,         prefix="/governance",         tags=["Governance"])
api_router.include_router(measurement.router,        prefix="/measurement",        tags=["Measurement"])
api_router.include_router(decisions.router,          prefix="/decisions",          tags=["Decisions"])
