"""Asset Management demo Pydantic models."""

from enum import Enum
from typing import Literal, Optional

from pydantic import BaseModel, Field


class SetupStatus(str, Enum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    READY = "ready"
    ERROR = "error"


class RecommendationActionType(str, Enum):
    redistribute = "redistribute"
    procure = "procure"
    flag_refresh = "flag_refresh"
    reduce_excess = "reduce_excess"


class AssetManagementAgentIds(BaseModel):
    orchestrator_id: str = ""
    inventory_agent_id: str = ""
    demand_agent_id: str = ""
    logistics_agent_id: str = ""
    analytics_agent_id: str = ""


class AssetManagementSetupState(BaseModel):
    status: SetupStatus = SetupStatus.NOT_STARTED
    message: str = ""
    agents: AssetManagementAgentIds = AssetManagementAgentIds()
    model_id: str = ""
    cached_response: str = ""


class AssetType(BaseModel):
    type_id: str
    name: str
    category: str
    manufacturer: str
    model: str
    lifecycle_years: int
    unit_cost: float
    maintenance_interval_days: int
    criticality: str
    asset_class: str = "device"


class AssetInstance(BaseModel):
    asset_id: str
    type_id: str
    type_name: str
    serial_number: str
    location_id: str
    location_name: str
    status: str
    usability: str
    acquisition_date: str
    expiration_date: str
    last_maintenance: str
    condition_score: float


class OutboundTransfer(BaseModel):
    transfer_id: str = ""
    type_id: str
    type_name: str
    quantity: int
    destination_id: str
    destination_name: str
    expected_arrival: str
    status: str


class ProcurementOrder(BaseModel):
    """An approved procurement (new purchase or capital refresh) inbound to a
    location — the procurement-side analogue of an OutboundTransfer's inbound leg.
    Counts toward closing a PAR gap the same way a pending transfer does."""
    record_id: str = ""
    type_id: str
    type_name: str
    action_type: str = "procure"  # procure | flag_refresh
    status: str = "on_order"
    unit_cost: float = 0.0
    flagged_at: str = ""


class LocationParHealth(BaseModel):
    type_id: str
    type_name: str
    on_hand: int
    min_par: int
    max_par: int
    effective_min_par: int
    gap: int
    turn_rate: float
    par_status: str  # critical | understocked | in_range | overstocked
    event_floor: int = 0
    event_case_id: str = ""
    event_date: str = ""
    # Inbound coverage for the raw gap: pending transfers + approved procurements.
    # gap stays the raw (effective_min - on_hand); the UI reads these to show
    # "Fully Covered" when inbound_units + procured_units >= gap.
    inbound_units: int = 0
    procured_units: int = 0


class LocationNode(BaseModel):
    location_id: str
    name: str
    type: str
    city: str
    state: str
    lat: float
    lon: float
    inventory_summary: dict[str, int] = {}
    par_health: list[LocationParHealth] = []
    outbound_transfers: list[OutboundTransfer] = []
    procurements: list[ProcurementOrder] = []


class PARImpact(BaseModel):
    location_id: str
    location_name: str
    on_hand_before: int
    on_hand_after: int
    min_par: int
    max_par: int
    par_status_before: str
    par_status_after: str


class RejectedAlternative(BaseModel):
    """A candidate the deterministic engine considered but did not act on, with
    the reason. Powers grounded "why X over Y" explanations (tool-grounded RAG)
    without the agent having to re-derive (and risk hallucinating) the logic."""
    candidate: str          # source location (for a chosen redistribution) or destination (why-not)
    reason: str             # short reason code/phrase, e.g. "covered by pending transfer"
    detail: str = ""        # optional specifics with numbers cited


class ActionableRecommendation(BaseModel):
    recommendation_id: str = ""
    action_type: RecommendationActionType = RecommendationActionType.redistribute
    asset_id: str = ""
    type_id: str
    type_name: str
    from_location_id: str = ""
    from_location: str = ""
    to_location_id: str
    to_location: str
    priority: str
    transit_days_ground: int = 0
    transit_days_air: int = 0
    ground_cost_usd: float = 0.0
    air_cost_usd: float = 0.0
    expiration_date: str = ""
    days_to_expiry: int = 0
    unit_cost: float
    reason: str
    rationale: str = ""
    source_par: Optional[PARImpact] = None
    dest_par: Optional[PARImpact] = None
    cases_covered: list[str] = []
    at_risk_case_count: int = 0
    procurement_note: str = ""
    estimated_lead_time_days: int = 0
    rejected_alternatives: list[RejectedAlternative] = []
    # reduce_excess (right-size) fields: units to shed back to max PAR, the specific
    # asset(s) the engine selected to remove (worst shelf-life / condition first), and
    # the capital + annual carrying cost that shedding frees.
    excess_units: int = 0
    shed_asset_ids: list[str] = []
    excess_value_usd: float = 0.0
    carrying_freed_usd: float = 0.0


class AnalyticsSummary(BaseModel):
    total_assets: int
    available_count: int
    expiring_soon_count: int
    critical_needs_count: int
    high_needs_count: int
    estimated_cost_avoidance: float
    recommendations: list[ActionableRecommendation]
    uncovered_reasons: list[RejectedAlternative] = []


class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1)
    scenario: str | None = None


class QueryResponse(BaseModel):
    query: str
    response: str
    thread_id: str
    run_id: str


class DemoQuery(BaseModel):
    label: str
    query: str
    description: str


# ── Inventory Health KPI models ──────────────────────────────────────────────

class PARLevelRecord(BaseModel):
    location_id: str
    location_name: str
    location_type: str
    type_id: str
    type_name: str
    unit_cost: float
    min_par: int
    max_par: int
    current_on_hand: int
    annual_consumption_value_usd: float
    turn_rate: float
    days_of_supply: float
    avg_inventory_value_usd: float
    par_status: str
    utilization_status: str
    annual_carrying_cost_usd: float
    optimization_note: str = ""


class TurnRateByLocation(BaseModel):
    location_id: str
    location_name: str
    location_type: str
    turn_rate: float
    doh_days: float
    total_inventory_value_usd: float
    annual_consumption_value_usd: float
    par_positions: int
    utilization_status: str


class DOHTrendPoint(BaseModel):
    year_month: str
    network_doh_days: float
    capital_doh_days: float


class ExpiryRiskItem(BaseModel):
    asset_id: str
    type_id: str
    type_name: str
    location_id: str
    location_name: str
    expiration_date: str
    days_to_expiry: int
    unit_cost: float
    value_at_risk_usd: float


class StockoutItem(BaseModel):
    location_id: str
    location_name: str
    type_id: str
    type_name: str
    min_par: int
    optimization_note: str = ""


class InventoryHealthSummary(BaseModel):
    network_turn_rate: float
    network_doh_days: float
    capital_turn_rate: float
    capital_doh_days: float
    fill_rate_pct: float
    active_stockouts: int
    expiry_rate_pct: float
    annual_carrying_cost_usd: float
    # Live, overlay-adjusted financials. Total = network inventory value; excess =
    # inventory held above max PAR (above-ceiling overstock — the blue heatmap cells).
    total_field_inventory_usd: float = 0.0
    excess_field_inventory_usd: float = 0.0
    turn_rate_by_location: list[TurnRateByLocation]
    doh_trend: list[DOHTrendPoint]
    par_records: list[PARLevelRecord]
    expiry_risk_items: list[ExpiryRiskItem]
    stockout_items: list[StockoutItem]


# ── Asset location history ───────────────────────────────────────────────────

class AssetLocationHistoryRecord(BaseModel):
    history_id: str
    asset_id: str
    location_id: str
    location_name: str
    arrived_date: str
    departed_date: Optional[str] = None
    transfer_reason: str
    condition_score_at_arrival: float


# ── Dynamic state / approve-transfer ────────────────────────────────────────

class ApproveTransferRequest(BaseModel):
    asset_id: str
    from_location_id: str
    to_location_id: str
    to_location_name: str
    transit_days: int


class ApproveTransferResponse(BaseModel):
    transfer_id: str
    asset_id: str
    message: str
    new_asset_status: str


class ApproveRecommendationRequest(BaseModel):
    recommendation_id: str
    action_type: RecommendationActionType
    # redistribute fields
    asset_id: str = ""
    from_location_id: str = ""
    to_location_id: str = ""
    to_location_name: str = ""
    transit_days: int = 0
    # procure / flag_refresh / reduce_excess fields
    type_id: str = ""
    type_name: str = ""
    location_id: str = ""
    location_name: str = ""
    cases_covered: list[str] = []
    unit_cost: float = 0.0
    # reduce_excess: number of units to shed back to max PAR + the specific assets to remove
    units: int = 0
    shed_asset_ids: list[str] = []


class ApproveRecommendationResponse(BaseModel):
    recommendation_id: str
    action_type: str
    record_id: str
    message: str


# ── SSE stream event models ──────────────────────────────────────────────────

class ProgressEvent(BaseModel):
    type: Literal["progress"] = "progress"
    step: str
    elapsed_s: int | None = None


class AgentResultEvent(BaseModel):
    type: Literal["agent_result"] = "agent_result"
    step: str
    agent: str
    summary: str
    elapsed_s: int | None = None


class CompleteEvent(BaseModel):
    type: Literal["complete"] = "complete"
    response: str
    thread_id: str
    run_id: str
    elapsed_s: int


class ErrorEvent(BaseModel):
    type: Literal["error"] = "error"
    message: str


# ── Spreadsheet import ───────────────────────────────────────────────────────

class ImportDeltaSummary(BaseModel):
    status_changes: int = 0
    condition_updates: int = 0
    expiry_corrections: int = 0
    new_assets: int = 0
    retirements: int = 0
    par_adjustments: int = 0


class ImportAdjustmentRow(BaseModel):
    row_type: str
    asset_id: str = ""
    type_id: str = ""
    location_id: str = ""
    location_name: str = ""
    field_changed: str = ""
    new_value: str = ""
    notes: str = ""


class ImportAdjustmentResult(BaseModel):
    filename: str
    imported_at: str
    row_count: int
    applied_count: int
    errors: list[str]
    delta_summary: ImportDeltaSummary
    applied_rows: list[ImportAdjustmentRow]


class OverlayChangeRow(BaseModel):
    category: str        # transfer | procurement | status | condition | expiry | new_asset | par | shed | covered_case
    label: str           # "AST-014 · Defibrillator" (asset/type · location)
    detail: str          # "Dallas → Atlanta (ETA 2026-06-22)"
    record_id: str = ""  # transfer_id / PROC record_id where relevant


class OverlayStateSummary(BaseModel):
    total_changes: int
    transfers: int
    procurement_flags: int
    asset_updates: int
    imported_assets: int
    par_overrides: int
    covered_events: int
    sheds: int = 0
    import_metadata: dict | None = None
    changes: list[OverlayChangeRow]
