"""001 initial schema — all 20 tables

Revision ID: 001
Revises:
Create Date: 2026-03-15
"""
from alembic import op
import sqlalchemy as sa

revision = "001"
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table("organisations",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("slug", sa.String(100), nullable=False, unique=True),
        sa.Column("is_active", sa.Boolean(), server_default="true"),
        sa.Column("settings", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_table("users",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column("full_name", sa.String(255), nullable=False),
        sa.Column("role", sa.String(50), nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default="true"),
        sa.Column("organisation_id", sa.String(), sa.ForeignKey("organisations.id"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_table("workspaces",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("description", sa.Text()),
        sa.Column("organisation_id", sa.String(), sa.ForeignKey("organisations.id"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_table("initiatives",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("status", sa.String(50), server_default="intake"),
        sa.Column("current_step", sa.String(50), server_default="step_01_intake"),
        sa.Column("current_step_number", sa.Integer(), server_default="1"),
        sa.Column("is_stopped", sa.Boolean(), server_default="false"),
        sa.Column("stop_reason", sa.Text()),
        sa.Column("organisation_id", sa.String(), sa.ForeignKey("organisations.id"), nullable=False),
        sa.Column("workspace_id", sa.String(), sa.ForeignKey("workspaces.id")),
        sa.Column("owner_id", sa.String(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    for tbl in ["performance_blueprints","problem_records","diagnosis_records","audience_contexts",
                "capability_maps","capability_systems","scenarios","practice_loops","assets",
                "governance_plans","impact_plans","decision_records"]:
        extra = []
        if tbl == "performance_blueprints":
            extra = [
                sa.Column("blueprint_id", sa.String(), nullable=False, unique=True),
                sa.Column("version", sa.Integer(), server_default="1"),
                sa.Column("version_label", sa.String(20), server_default="1.0"),
                sa.Column("decision_status", sa.String(50), server_default="draft"),
            ]
        elif tbl == "practice_loops":
            extra = [sa.Column("scenario_id", sa.String())]
        cols = [
            sa.Column("id", sa.String(), primary_key=True),
            sa.Column("initiative_id", sa.String(), sa.ForeignKey("initiatives.id"), nullable=False),
            sa.Column("blueprint_id", sa.String()),
            sa.Column("version", sa.Integer(), server_default="1"),
            sa.Column("data", sa.Text(), nullable=False),
            sa.Column("is_current", sa.Boolean(), server_default="true"),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        ] + extra
        if tbl == "performance_blueprints":
            cols = [c for c in cols if c.name not in ("blueprint_id","version","version_label","decision_status")]
            cols = [
                sa.Column("id", sa.String(), primary_key=True),
                sa.Column("initiative_id", sa.String(), sa.ForeignKey("initiatives.id"), nullable=False),
                sa.Column("blueprint_id", sa.String(), nullable=False, unique=True),
                sa.Column("version", sa.Integer(), server_default="1"),
                sa.Column("version_label", sa.String(20), server_default="1.0"),
                sa.Column("decision_status", sa.String(50), server_default="draft"),
                sa.Column("data", sa.Text(), nullable=False),
                sa.Column("is_current", sa.Boolean(), server_default="true"),
                sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
                sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
            ]
        op.create_table(tbl, *cols)
        op.create_index(f"ix_{tbl}_initiative_id", tbl, ["initiative_id"])
    op.create_table("review_checkpoints",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("initiative_id", sa.String(), sa.ForeignKey("initiatives.id"), nullable=False),
        sa.Column("checkpoint_type", sa.String(60), nullable=False),
        sa.Column("action", sa.String(30), server_default="pending"),
        sa.Column("reviewer_id", sa.String(), sa.ForeignKey("users.id")),
        sa.Column("review_notes", sa.Text()),
        sa.Column("reviewed_at", sa.DateTime(timezone=True)),
        sa.Column("snapshot_data", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_table("audit_events",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("initiative_id", sa.String(), sa.ForeignKey("initiatives.id"), nullable=False),
        sa.Column("user_id", sa.String()),
        sa.Column("event_type", sa.String(100), nullable=False),
        sa.Column("event_data", sa.Text()),
        sa.Column("agent_name", sa.String(100)),
        sa.Column("step", sa.String(100)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_audit_events_initiative_id", "audit_events", ["initiative_id"])
    op.create_index("ix_review_checkpoints_initiative_id", "review_checkpoints", ["initiative_id"])

def downgrade() -> None:
    for tbl in ["audit_events","review_checkpoints","decision_records","impact_plans",
                "governance_plans","assets","practice_loops","scenarios","capability_systems",
                "capability_maps","audience_contexts","diagnosis_records","problem_records",
                "performance_blueprints","initiatives","workspaces","users","organisations"]:
        op.drop_table(tbl)
