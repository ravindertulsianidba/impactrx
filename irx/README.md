# ImpactRx Platform

**AI-Orchestrated Capability Diagnosis and Solution Design Platform**

ImpactRx enforces a principled 12-step workflow that prevents the reflexive "build a course" response to every performance problem. Every initiative must pass a diagnosis, produce a performance blueprint, and satisfy quality assurance before any asset reaches a learner.

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     Frontend (Next.js 14)                │
│  Login → Dashboard → Initiative Hub → Blueprint →       │
│  Capability System → Scenarios → Assets →               │
│  Measurement → Governance → Review → Traceability       │
└────────────────────┬────────────────────────────────────┘
                     │ REST API (JWT Bearer)
┌────────────────────▼────────────────────────────────────┐
│                FastAPI Backend                           │
│                                                         │
│  Orchestration Engine                                   │
│   └─ 12-step workflow with mandatory stop conditions    │
│                                                         │
│  14 AI Agents (OpenAI gpt-4o / Anthropic Claude)       │
│   IntakeAgent → DiagnosisAgent → AudienceContextAgent  │
│   CapabilityMappingAgent → BlueprintAgent →             │
│   CapabilitySystemDesignerAgent →                       │
│   ScenarioGenerationAgent + PracticeLoopAgent →         │
│   AssetGenerationAgent → DesignIntelligenceAgent →      │
│   ImpactMeasurementAgent → GovernanceRiskAgent →        │
│   QualityAssuranceAgent                                 │
│                                                         │
│  5 Services: Workflow, Audit, Decision, Review,         │
│              Blueprint                                  │
│                                                         │
│  14 REST Routers with JWT RBAC                          │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│  PostgreSQL 16 (20 tables)  ·  Redis 7                  │
└─────────────────────────────────────────────────────────┘
```

---

## Quick Start

### Prerequisites
- Docker & Docker Compose
- OpenAI API key

### 1. Configure environment

```bash
cp .env.example .env
# Edit .env and set your OPENAI_API_KEY
```

### 2. Start all services

```bash
docker-compose up -d
```

### 3. Run database migrations

```bash
docker-compose exec backend alembic upgrade head
```

### 4. Access the platform

- **Frontend:** http://localhost:3000
- **API docs:** http://localhost:8000/docs
- **Health check:** http://localhost:8000/health

---

## The 12-Step Workflow

| Step | Name | Agent | Checkpoint |
|------|------|-------|------------|
| 1 | Problem Intake | IntakeAgent | — |
| 2 | Performance Diagnosis | DiagnosisAgent | ● Human review |
| 3 | Capability Mapping | CapabilityMappingAgent + AudienceContextAgent | — |
| 4 | Performance Blueprint | BlueprintAgent | ● Human review |
| 5 | Capability System Design | CapabilitySystemDesignerAgent | ● Human review |
| 6 | Scenario & Practice Design | ScenarioGenerationAgent + PracticeLoopAgent | — |
| 7 | Asset Generation | AssetGenerationAgent | — |
| 8 | Visual Design Orchestration | DesignIntelligenceAgent | ● Human review |
| 9 | Measurement Design | ImpactMeasurementAgent | — |
| 10 | Governance Validation | GovernanceRiskAgent | ● Human review |
| 11 | Quality Assurance | QualityAssuranceAgent | — |
| 12 | Final Human Review | — | ● Human review |

### Mandatory Stop Conditions

The workflow will halt (cannot be bypassed) if:

1. **Diagnosis Stop** — DiagnosisAgent determines this is not a learning or capability problem
2. **Blueprint Stop** — BlueprintAgent rejects the intervention (vague capabilities, unjustified intervention type)
3. **QA Stop** — QualityAssuranceAgent fails any of the five quality dimensions

---

## User Roles

| Role | Capabilities |
|------|-------------|
| `platform_admin` | Full access to all orgs |
| `org_admin` | Full org access + user management |
| `ld_lead` | Run workflows, review checkpoints |
| `practitioner` | Run workflows |
| `reviewer` | Approve/reject checkpoints only |
| `stakeholder` | Read-only access |

---

## Development Setup

### Backend only

```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp ../.env .env
alembic upgrade head
uvicorn app.main:app --reload
```

### Frontend only

```bash
cd frontend
npm install
npm run dev
```

---

## Switching LLM Provider

In `.env`:

```bash
# Use OpenAI (default)
LLM_PRIMARY_PROVIDER=openai
OPENAI_API_KEY=sk-proj-...

# Use Anthropic
LLM_PRIMARY_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-...
```

The factory pattern in `backend/app/llm/factory.py` handles provider selection automatically. Task routing in `backend/app/llm/task_routing.py` assigns appropriate models per task type.

---

## Performance Blueprint

The Performance Blueprint is the governance record for every initiative. It contains:

- Business problem & performance gap
- Root cause analysis
- Capability requirements with behaviours
- Non-learning factors (factors outside L&D scope)
- Intervention strategy with rationale
- Three-level measurement signals
- Governance flags

**No assets can be generated without an approved Performance Blueprint.**

---

## Project Structure

```
impactrx/
├── backend/
│   ├── alembic/           # Database migrations
│   ├── app/
│   │   ├── agents/        # 14 AI agents
│   │   ├── api/v1/        # 14 REST routers
│   │   ├── core/          # Security, permissions, exceptions
│   │   ├── llm/           # LLM providers, prompt registry, task routing
│   │   ├── models/        # 20 SQLAlchemy models
│   │   ├── orchestration/ # Workflow engine, stop conditions, orchestrator
│   │   ├── schemas/       # Pydantic schemas
│   │   └── services/      # Business logic services
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── app/           # Next.js app router pages
│       ├── components/    # Reusable UI components
│       ├── lib/           # API client, types
│       └── store/         # Zustand state
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## API Reference

Full interactive docs available at http://localhost:8000/docs (Swagger UI).

Key endpoints:
- `POST /api/v1/auth/register` — Register org + admin user
- `POST /api/v1/auth/login` — Get tokens
- `POST /api/v1/auth/refresh` — Silent token refresh
- `POST /api/v1/initiatives/` — Create initiative
- `POST /api/v1/workflow/advance` — Advance one step
- `GET /api/v1/blueprints/{id}/current` — Get current blueprint
- `GET /api/v1/assets/{id}` — List assets
- `POST /api/v1/reviews/submit` — Submit checkpoint review
- `GET /api/v1/audit/{id}` — Full audit trail
- `GET /api/v1/decisions/{id}` — Decision chain

---

*ImpactRx enforces the principle that learning interventions must be justified, designed with precision, and measured against business outcomes — not just deployed at scale.*
