from app.models.user import UserRole

WORKFLOW_ROLES = {UserRole.platform_admin, UserRole.org_admin, UserRole.ld_lead, UserRole.practitioner}
REVIEWER_ROLES = {UserRole.platform_admin, UserRole.org_admin, UserRole.ld_lead, UserRole.reviewer}
ORG_ADMIN_ROLES = {UserRole.platform_admin, UserRole.org_admin}

def can_run_workflow(role: UserRole) -> bool: return role in WORKFLOW_ROLES
def can_approve(role: UserRole) -> bool: return role in REVIEWER_ROLES
def can_admin_org(role: UserRole) -> bool: return role in ORG_ADMIN_ROLES
