export interface User {
  id: string; email: string; full_name: string; role: string; organisation_id: string
}
export interface Initiative {
  id: string; title: string; status: string; current_step: string
  current_step_number: number; is_stopped: boolean; stop_reason?: string
  current_step_label?: string; created_at: string
}
export interface PerformanceBlueprint {
  blueprint_id: string; initiative_id: string
  business_problem: string; performance_gap: string; business_metric: string
  target_outcome: string; audience_summary: string; root_cause_analysis: string
  capability_requirements: CapabilityRequirement[]
  non_learning_factors: string[]
  intervention_strategy: { primary_type: string; rationale: string; alternatives_considered: string[]; constraints: string[] }
  measurement_signals: { activity_indicators: string[]; capability_indicators: string[]; performance_indicators: string[] }
  governance: { risk_level: string; human_oversight_required: boolean; escalation_conditions: string[] }
  decision_status: string; version: number; version_label: string
}
export interface CapabilityRequirement {
  capability: string; behaviours: string[]; role_groups: string[]; priority: string
}
export interface ReviewCheckpoint {
  id: string; checkpoint_type: string; action: string
  review_notes?: string; reviewed_at?: string; created_at: string
}
export interface AuditEvent {
  id: string; event_type: string; agent_name?: string
  step?: string; user_id?: string; event_data: object; created_at: string
}
export const STEP_LABELS: Record<string, string> = {
  step_01_intake:"Problem Intake", step_02_diagnosis:"Performance Diagnosis",
  step_03_capability_mapping:"Capability Mapping", step_04_blueprint:"Performance Blueprint",
  step_05_system_design:"Capability System Design", step_06_scenario_design:"Scenario & Practice Design",
  step_07_asset_generation:"Asset Generation", step_08_visual_design:"Visual Design Orchestration",
  step_09_measurement:"Measurement Design", step_10_governance:"Governance Validation",
  step_11_quality_assurance:"Quality Assurance", step_12_human_review:"Final Human Review",
}
export const CHECKPOINT_STEPS = new Set([
  "step_02_diagnosis","step_04_blueprint","step_05_system_design",
  "step_11_quality_assurance","step_12_human_review"
])
