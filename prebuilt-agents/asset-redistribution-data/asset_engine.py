"""Deterministic recommendation engine + data loaders for the asset-management demo.

Pure domain logic. Reads demo data files and the per-user overlay (passed in,
never fetched here) and computes redistribution recommendations. Called by both
the ``/analytics`` endpoint (UI cards) and the agent-grounding path so the agents
reason over the same deterministically-computed recommendations (tool-grounded
RAG). Holds no DB session and no FastAPI wiring.
"""

import csv
import json
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

from asset_models import (
    ActionableRecommendation,
    AnalyticsSummary,
    AssetInstance,
    AssetLocationHistoryRecord,
    AssetType,
    LocationNode,
    LocationParHealth,
    OutboundTransfer,
    PARImpact,
    PARLevelRecord,
    ProcurementOrder,
    RecommendationActionType,
    RejectedAlternative,
)

DATA_DIR = Path(__file__).resolve().parent

TODAY = date.today()

# Anchor date the demo data was designed for. All date-sensitive fields in data
# files are shifted by this offset so the demo narrative stays consistent
# regardless of when it actually runs.
DEMO_ANCHOR_DATE = date(2026, 4, 16)
DATE_OFFSET = (TODAY - DEMO_ANCHOR_DATE).days


def _shift_date(date_str: str) -> str:
    """Shift a data-file date by the offset from DEMO_ANCHOR_DATE to today."""
    if not date_str:
        return date_str
    try:
        return (date.fromisoformat(date_str) + timedelta(days=DATE_OFFSET)).isoformat()
    except (ValueError, TypeError):
        return date_str


def _days_to_expiry(date_str: str) -> int | None:
    """Days from today until ``date_str`` (ISO ``YYYY-MM-DD``), or ``None`` if the
    value is blank/malformed. Imported assets carry raw, unvalidated dates that never
    pass through ``_shift_date``; callers treat ``None`` as "not time-sensitive / not a
    feasible move" rather than letting ``strptime`` raise and 500 the analytics paths."""
    if not date_str:
        return None
    try:
        return (date.fromisoformat(date_str) - TODAY).days
    except (ValueError, TypeError):
        return None


def _load_asset_types() -> list[AssetType]:
    path = DATA_DIR / "asset_types.json"
    if not path.exists():
        return []
    with open(path) as f:
        return [AssetType(**item) for item in json.load(f)]


def _load_assets(overlay: dict, location_id: str | None = None, type_id: str | None = None, status: str | None = None) -> list[AssetInstance]:
    path = DATA_DIR / "assets.csv"
    if not path.exists():
        return []
    asset_updates = {u["asset_id"]: u for u in overlay.get("asset_updates", [])}
    # Assets removed by an approved right-size (shed) — flagged 'removed' so they drop
    # out of on-hand counts and the available pool, and surface in the Removed section.
    shed_ids = {aid for s in overlay.get("shed_units", []) for aid in s.get("asset_ids", [])}

    assets = []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            # Apply overlay mutations before filtering
            if row["asset_id"] in asset_updates:
                update = asset_updates[row["asset_id"]]
                row = {**row, **{k: v for k, v in update.items() if k in row}}
            if row["asset_id"] in shed_ids:
                row = {**row, "status": "removed"}

            if location_id and row["location_id"] != location_id:
                continue
            if type_id and row["type_id"] != type_id:
                continue
            if status and row["status"] != status:
                continue
            assets.append(AssetInstance(
                asset_id=row["asset_id"],
                type_id=row["type_id"],
                type_name=row["type_name"],
                serial_number=row["serial_number"],
                location_id=row["location_id"],
                location_name=row["location_name"],
                status=row["status"],
                usability=row["usability"],
                acquisition_date=row["acquisition_date"],
                expiration_date=_shift_date(row["expiration_date"]),
                last_maintenance=row["last_maintenance"],
                condition_score=float(row["condition_score"]),
            ))

    # Append assets injected by spreadsheet import
    for imp in overlay.get("imported_assets", []):
        # Allow later approve-transfer calls to override imported asset status too
        if imp["asset_id"] in asset_updates:
            imp = {**imp, **{k: v for k, v in asset_updates[imp["asset_id"]].items()}}
        if imp["asset_id"] in shed_ids:
            imp = {**imp, "status": "removed"}
        if location_id and imp.get("location_id") != location_id:
            continue
        if type_id and imp.get("type_id") != type_id:
            continue
        if status and imp.get("status") != status:
            continue
        assets.append(AssetInstance(**imp))

    return assets


def _load_locations(overlay: dict) -> list[LocationNode]:
    path = DATA_DIR / "locations.json"
    if not path.exists():
        return []
    with open(path) as f:
        locations = [LocationNode(**item) for item in json.load(f)]

    # Shift expected_arrival dates on base outbound transfers from JSON
    for loc in locations:
        for tx in loc.outbound_transfers:
            tx.expected_arrival = _shift_date(tx.expected_arrival)

    new_transfers = overlay.get("new_transfers", [])
    covered_events = set(overlay.get("covered_events", []))

    # PAR records indexed by (location_id, type_id)
    par_index: dict[tuple[str, str], dict] = {}
    for r in _load_par_levels(overlay):
        par_index[(r["location_id"], r["type_id"])] = r

    # Live on-hand counts per (location_id, type_id) — exclude in_transfer, expired, and
    # removed (shed by an approved right-size). On-hand drops as excess is removed, so the
    # heatmap greens and the financial KPIs fall.
    live_counts: dict[tuple[str, str], int] = defaultdict(int)
    for a in _load_assets(overlay):
        if a.status not in ("in_transfer", "expired", "removed"):
            live_counts[(a.location_id, a.type_id)] += 1

    # Event floors per (location_id, type_id): max concurrent cases on any single day
    case_path = DATA_DIR / "case_schedule.json"
    daily: dict[tuple[str, str, str], list[str]] = defaultdict(list)
    if case_path.exists():
        with open(case_path) as f:
            for c in json.load(f).get("records", []):
                if c.get("case_id") in covered_events:
                    continue
                loc_id = c.get("location_id", "")
                day = _shift_date(c.get("case_date", ""))
                for type_id in c.get("device_types_required", []):
                    daily[(loc_id, type_id, day)].append(c["case_id"])

    # (location_id, type_id) → (floor_count, driving_case_id, driving_date)
    event_floors: dict[tuple[str, str], tuple[int, str, str]] = {}
    for (loc_id, type_id, day), case_ids in daily.items():
        count = len(case_ids)
        existing = event_floors.get((loc_id, type_id))
        if existing is None or count > existing[0]:
            event_floors[(loc_id, type_id)] = (count, case_ids[0], day)

    # Inbound coverage per (location_id, type_id): pending transfers (base JSON +
    # overlay) and approved procurements both count toward closing a PAR gap. Built
    # before par_health so each gap can carry its coverage counts.
    procurement_flags = overlay.get("procurement_flags", [])
    inbound_units: dict[tuple[str, str], int] = defaultdict(int)
    for loc in locations:
        for tx in loc.outbound_transfers:  # base JSON transfers
            inbound_units[(tx.destination_id, tx.type_id)] += tx.quantity
    for tr in new_transfers:
        inbound_units[(tr.get("to_location_id", ""), tr.get("type_id", ""))] += 1
    procured_units: dict[tuple[str, str], int] = defaultdict(int)
    for p in procurement_flags:
        procured_units[(p.get("location_id", ""), p.get("type_id", ""))] += 1

    # Build par_health for each location; inject overlay outbound transfers and
    # surface inbound procurements.
    status_order = {"critical": 0, "understocked": 1, "in_range": 2, "overstocked": 3}
    for loc in locations:
        health: list[LocationParHealth] = []
        for (ploc, type_id), par in par_index.items():
            if ploc != loc.location_id:
                continue
            on_hand = live_counts.get((loc.location_id, type_id), 0)
            min_par = par.get("min_par", 0)
            max_par = par.get("max_par", 0)
            ef = event_floors.get((loc.location_id, type_id))
            event_floor = ef[0] if ef else 0
            event_case_id = ef[1] if ef else ""
            event_date = ef[2] if ef else ""
            effective_min = max(min_par, event_floor)
            gap = max(0, effective_min - on_hand)
            if on_hand == 0 and effective_min > 0:
                par_status = "critical"
            elif gap > 0:
                par_status = "understocked"
            elif on_hand > max_par and max_par > 0:
                par_status = "overstocked"
            else:
                par_status = "in_range"
            # Live per-position turn = annual consumption / current inventory value
            # (on_hand x unit_cost). Matches the static file figure at baseline but moves
            # as transfers, procurements, imports, and sheds change on_hand. 0 on_hand has
            # no inventory to turn, so turn is 0 (the UI renders it as n/a).
            live_value = on_hand * par.get("unit_cost", 0)
            live_turn = round(par.get("annual_consumption_value_usd", 0.0) / live_value, 2) if live_value > 0 else 0.0
            health.append(LocationParHealth(
                type_id=type_id,
                type_name=par.get("type_name", ""),
                on_hand=on_hand,
                min_par=min_par,
                max_par=max_par,
                effective_min_par=effective_min,
                gap=gap,
                turn_rate=live_turn,
                par_status=par_status,
                event_floor=event_floor,
                event_case_id=event_case_id,
                event_date=event_date,
                inbound_units=inbound_units.get((loc.location_id, type_id), 0),
                procured_units=procured_units.get((loc.location_id, type_id), 0),
            ))
        loc.par_health = sorted(health, key=lambda h: (status_order.get(h.par_status, 4), h.type_id))

        for tr in new_transfers:
            if tr.get("from_location_id") == loc.location_id:
                loc.outbound_transfers.append(OutboundTransfer(
                    transfer_id=tr.get("transfer_id", ""),
                    type_id=tr.get("type_id", ""),
                    type_name=tr.get("type_name", ""),
                    quantity=1,
                    destination_id=tr.get("to_location_id", ""),
                    destination_name=tr.get("to_location_name", ""),
                    expected_arrival=tr.get("expected_arrival", ""),
                    status=tr.get("status", "approved"),
                ))

        for p in procurement_flags:
            if p.get("location_id") == loc.location_id:
                loc.procurements.append(ProcurementOrder(
                    record_id=p.get("record_id", ""),
                    type_id=p.get("type_id", ""),
                    type_name=p.get("type_name", ""),
                    action_type=str(p.get("action_type", "procure")),
                    status=p.get("status", "on_order"),
                    unit_cost=p.get("unit_cost", 0.0) or 0.0,
                    flagged_at=p.get("flagged_at", ""),
                ))
    return locations


def _load_asset_location_history(asset_id: str | None = None) -> list[AssetLocationHistoryRecord]:
    path = DATA_DIR / "asset_location_history.json"
    if not path.exists():
        return []
    with open(path) as f:
        records = json.load(f).get("records", [])
    if asset_id:
        records = [r for r in records if r.get("asset_id") == asset_id]
    return [AssetLocationHistoryRecord(**r) for r in records]


def _load_case_schedule(overlay: dict, location_id: str | None = None) -> list[dict]:
    path = DATA_DIR / "case_schedule.json"
    if not path.exists():
        return []
    with open(path) as f:
        records = json.load(f).get("records", [])

    covered_events = set(overlay.get("covered_events", []))

    # Shift case dates relative to DEMO_ANCHOR_DATE, and mark covered events.
    # Note: rebuild list so mutations actually take effect (no in-loop rebind bug).
    records = [
        {
            **r,
            "case_date": _shift_date(r.get("case_date", "")),
            **({"case_status": "covered"} if r.get("case_id") in covered_events else {}),
        }
        for r in records
    ]

    if location_id:
        records = [r for r in records if r.get("location_id") == location_id]
    return records


def _load_logistics() -> dict[tuple[str, str], dict]:
    path = DATA_DIR / "logistics_matrix.csv"
    if not path.exists():
        return {}
    matrix = {}
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            key = (row["from_city"].lower(), row["to_city"].lower())
            matrix[key] = {
                "transit_days_ground": int(row["transit_days_ground"]),
                "transit_days_air": int(row["transit_days_air"]),
                "ground_cost_usd": float(row["ground_cost_usd"]),
                "air_cost_usd": float(row["air_cost_usd"]),
            }
    return matrix


def _compute_par_status(on_hand: int, min_par: int, max_par: int) -> str:
    if on_hand == 0 and min_par > 0:
        return "critical"
    if on_hand < min_par:
        return "understocked"
    if max_par > 0 and on_hand > max_par:
        return "overstocked"
    return "in_range"


# Capital assets expiring within this many days should not be redistributed
_CAPITAL_REFRESH_THRESHOLD_DAYS = 180


def _load_par_levels(overlay: dict) -> list[dict]:
    path = DATA_DIR / "par_levels.json"
    if not path.exists():
        return []
    with open(path) as f:
        data = json.load(f)
    records = data.get("records", [])

    overrides = {(o["location_id"], o["type_id"]): o for o in overlay.get("par_overrides", [])}
    if overrides:
        for r in records:
            key = (r["location_id"], r["type_id"])
            if key in overrides:
                r["min_par"] = overrides[key]["min_par"]
                r["max_par"] = overrides[key]["max_par"]

    return records


def live_inventory_values(par_raw: list[dict], overlay: dict) -> dict[tuple[str, str], float]:
    """Per (location, type) inventory VALUE adjusted for overlay actions, computed as a
    delta off the audited ``avg_inventory_value_usd`` baseline so that with no overlay it
    reproduces the static figure exactly (zero anchor drift on the turn-rate KPIs).

    Capital impact of each approved action, valued at unit_cost:
      • transfer  — moves value source → destination (network net-zero; source turns up,
                    destination turns down)
      • procurement — adds committed capital at the destination the moment it is approved
                    (on-order counts immediately, per the demo's decision-cost framing)
      • import    — adds newly tracked stock at its location

    Turn rate's numerator (annual consumption / demand) is unaffected — relocating or
    buying stock does not change how much flows through — so only this denominator moves.
    Values are floored at 0 and applied only to existing PAR positions.
    """
    value = {(r["location_id"], r["type_id"]): float(r["avg_inventory_value_usd"]) for r in par_raw}
    unit_cost = {(r["location_id"], r["type_id"]): r["unit_cost"] for r in par_raw}
    type_cost = {r["type_id"]: r["unit_cost"] for r in par_raw}

    def _bump(loc_id: str, type_id: str, units: int) -> None:
        key = (loc_id, type_id)
        if key not in value:
            return
        cost = unit_cost.get(key) or type_cost.get(type_id, 0)
        value[key] = max(0.0, value[key] + units * cost)

    for tr in overlay.get("new_transfers", []):
        _bump(tr.get("from_location_id", ""), tr.get("type_id", ""), -1)
        _bump(tr.get("to_location_id", ""), tr.get("type_id", ""), +1)
    for p in overlay.get("procurement_flags", []):
        _bump(p.get("location_id", ""), p.get("type_id", ""), +1)
    for a in overlay.get("imported_assets", []):
        _bump(a.get("location_id", ""), a.get("type_id", ""), +1)
    for s in overlay.get("shed_units", []):
        _bump(s.get("location_id", ""), s.get("type_id", ""), -s.get("units", 0))
    return value


def excess_inventory_value(par_raw: list[dict], inv_values: dict[tuple[str, str], float]) -> float:
    """Above-ceiling overstock: inventory value held beyond a position's max PAR, summed
    network-wide. Equals the blue (overstocked) cells on the PAR heatmap by construction.
    Drives the Excess Field Inventory KPI and falls as the user sheds or redistributes-out."""
    total = 0.0
    for r in par_raw:
        live = inv_values.get((r["location_id"], r["type_id"]), r["avg_inventory_value_usd"])
        ceiling = r["max_par"] * r["unit_cost"]
        total += max(0.0, live - ceiling)
    return total


def live_carrying_cost(par_raw: list[dict], inv_values: dict[tuple[str, str], float]) -> float:
    """Annual carrying cost scaled to the live position: carrying and inventory value both
    move linearly with units held, so each position's carrying cost scales by
    live_value / baseline_value. Falls when shedding, rises when procuring — the recurring
    cost side of the turn-rate story. With no overlay this reproduces the static sum."""
    total = 0.0
    for r in par_raw:
        baseline = r["avg_inventory_value_usd"]
        if baseline <= 0:
            continue
        live = inv_values.get((r["location_id"], r["type_id"]), baseline)
        total += r["annual_carrying_cost_usd"] * (live / baseline)
    return total


def live_par_records(
    par_raw: list[dict],
    locations: list[LocationNode],
    inv_values: dict[tuple[str, str], float] | None = None,
) -> list[PARLevelRecord]:
    """Build heatmap-ready PAR records whose per-cell on_hand/par_status reflect the
    LIVE overlay-adjusted position. Static identity fields (unit_cost, consumption) stay
    from the annualized par_raw figures; when ``inv_values`` is supplied (see
    :func:`live_inventory_values`), per-cell inventory value, turn rate, and days-of-
    supply also go live so the heatmap tooltip agrees with the dynamic turn-rate KPIs.

    on_hand comes from the live position (net of outbound transfers and imports), and a
    critical/understocked gap fully met by inbound transfers or approved procurements
    reads ``in_range`` — the same coverage rule the active_stockouts/fill_rate KPIs use.
    Over-PAR sources that transferred stock out fall back into range automatically via
    the lower live on_hand. This is why the PAR Status Heatmap moves as the user
    approves transfers and procurements instead of showing static file data.
    """
    records = [PARLevelRecord(**{k: v for k, v in r.items() if k in PARLevelRecord.model_fields}) for r in par_raw]
    health_map = {(loc.location_id, h.type_id): h for loc in locations for h in loc.par_health}
    for rec in records:
        h = health_map.get((rec.location_id, rec.type_id))
        if h is not None:
            rec.current_on_hand = h.on_hand
            covered = h.par_status in ("critical", "understocked") and (h.gap - h.inbound_units - h.procured_units) <= 0
            rec.par_status = "in_range" if covered else h.par_status
        if inv_values is not None:
            v = inv_values.get((rec.location_id, rec.type_id))
            if v is not None:
                rec.avg_inventory_value_usd = round(v, 2)
                rec.turn_rate = round(rec.annual_consumption_value_usd / v, 2) if v > 0 else 0.0
                rec.days_of_supply = round(365.0 / rec.turn_rate, 0) if rec.turn_rate > 0 else 0.0
    return records


def _load_consumption_history() -> list[dict]:
    path = DATA_DIR / "consumption_history.json"
    if not path.exists():
        return []
    with open(path) as f:
        data = json.load(f)
    return data.get("records", [])


CAPITAL_EQUIPMENT_TYPES = {f"AT-{i:03d}" for i in range(11, 21)}


def compute_analytics(overlay: dict) -> AnalyticsSummary:
    assets = _load_assets(overlay)
    locations = _load_locations(overlay)
    types_list = _load_asset_types()
    logistics = _load_logistics()
    type_map = {t.type_id: t for t in types_list}
    loc_map = {loc.location_id: loc for loc in locations}

    available = [a for a in assets if a.status == "available"]
    expiring_soon = [
        a for a in assets
        if (d := _days_to_expiry(a.expiration_date)) is not None and d <= 30
        and a.status in ("available", "expiring", "in_use")
    ]

    # PAR lookup: (location_id, type_id) → LocationParHealth
    loc_par_map: dict[tuple[str, str], LocationParHealth] = {}
    for loc in locations:
        for h in loc.par_health:
            loc_par_map[(loc.location_id, h.type_id)] = h

    # At-risk cases index: (location_id, type_id) → [case_id, ...]
    at_risk_cases: dict[tuple[str, str], list[str]] = defaultdict(list)
    par_notes: dict[tuple[str, str], str] = {}
    for r in _load_par_levels(overlay):
        k = (r["location_id"], r["type_id"])
        if r.get("optimization_note"):
            par_notes[k] = r["optimization_note"]

    case_path = DATA_DIR / "case_schedule.json"
    if case_path.exists():
        with open(case_path) as f:
            for c in json.load(f).get("records", []):
                if c.get("case_status") == "at_risk":
                    for tid in c.get("device_types_required", []):
                        at_risk_cases[(c["location_id"], tid)].append(c["case_id"])

    # Derive needs from PAR health gaps, netting out inbound transfers AND approved
    # procurements (both close the gap — par_health already carries the counts).
    # uncovered_reasons records destinations the engine deliberately did NOT issue a
    # fresh redistribution for, and why — powering grounded "why not <location>?"
    # explanations, and ensuring an actioned need does not reappear on re-run.
    all_needs: list[tuple] = []  # (loc, type_id, type_name, priority, reason)
    uncovered_reasons: list[RejectedAlternative] = []
    for loc in locations:
        for h in loc.par_health:
            if h.gap <= 0:
                continue
            covered = h.inbound_units + h.procured_units
            net_gap = max(0, h.gap - covered)
            if net_gap <= 0:
                # Gap already fully covered by inbound transfers and/or procurement.
                if h.procured_units and not h.inbound_units:
                    reason, detail = "covered by procurement", f"{h.type_name}: gap of {h.gap} met by {h.procured_units} unit(s) on order"
                elif h.procured_units:
                    reason, detail = "covered by transfer + procurement", f"{h.type_name}: gap of {h.gap} met by {h.inbound_units} en route + {h.procured_units} on order"
                else:
                    reason, detail = "covered by pending transfer", f"{h.type_name}: gap of {h.gap} already met by {h.inbound_units} unit(s) en route"
                uncovered_reasons.append(RejectedAlternative(candidate=loc.name, reason=reason, detail=detail))
                continue
            priority = "critical" if h.par_status == "critical" else "high"
            reason = (
                f"Below PAR — {h.on_hand} on hand, {h.effective_min_par} required"
                + (f" (event: {h.event_case_id} on {h.event_date})" if h.event_floor > 0 else "")
                + (f"; {covered} unit(s) inbound, net gap: {net_gap}" if covered > 0 else "")
            )
            all_needs.append((loc, h.type_id, h.type_name, priority, reason))

    critical_needs = [(loc, tid, tn, p, r) for loc, tid, tn, p, r in all_needs if p == "critical"]
    high_needs = [(loc, tid, tn, p, r) for loc, tid, tn, p, r in all_needs if p == "high"]

    # Build actionable recommendations
    recommendations: list[ActionableRecommendation] = []
    satisfied_needs: set[tuple[str, str]] = set()  # (to_location_id, type_id)
    # Assets already committed to a redistribution/refresh — a unit can be moved OR shed,
    # never both, so right-sizing must exclude these (and count them as already disposed).
    claimed_asset_ids: set[str] = set()

    # Track effective on_hand per (location_id, type_id) as we allocate assets so that:
    #   (a) source PAR impact is accurate for each successive allocation, and
    #   (b) we never draw a source down to zero when it has a min PAR requirement.
    effective_on_hand: dict[tuple[str, str], int] = {
        (loc.location_id, h.type_id): h.on_hand
        for loc in locations
        for h in loc.par_health
    }

    for asset in available:
        asset_type = type_map.get(asset.type_id)
        if not asset_type:
            continue
        from_loc = loc_map.get(asset.location_id)
        if not from_loc:
            continue
        days_to_expiry = _days_to_expiry(asset.expiration_date)
        if days_to_expiry is None:
            continue  # no usable shelf-life date — can't validate a transfer against it
        is_capital = asset_type.asset_class == "capital"

        for (to_loc, type_id, type_name, priority, reason) in all_needs:
            if (to_loc.location_id, type_id) in satisfied_needs:
                continue
            if type_id != asset.type_id or to_loc.location_id == asset.location_id:
                continue
            route = logistics.get((from_loc.city.lower(), to_loc.city.lower()))
            if not route or route["transit_days_ground"] >= days_to_expiry:
                continue

            src_h = loc_par_map.get((asset.location_id, type_id))
            effective = effective_on_hand.get((asset.location_id, type_id), 1)

            # Never draw a source below its own floor: a redistribution must move SPARE
            # stock, not create a new shortfall (rob-Peter-to-pay-Paul). A source already
            # at its floor has nothing to give; a DC with min PAR 0 may go to 0 (still in
            # range). Needs no in-range source can cover fall through to procurement.
            if src_h and (effective - 1) < src_h.effective_min_par:
                continue

            dst_h = loc_par_map.get((to_loc.location_id, type_id))
            cases = at_risk_cases.get((to_loc.location_id, type_id), [])

            src_status_before = _compute_par_status(effective, src_h.min_par if src_h else 0, src_h.max_par if src_h else 0)
            src_status_after = _compute_par_status(effective - 1, src_h.min_par if src_h else 0, src_h.max_par if src_h else 0)
            would_understock_source = src_h is not None and 0 < (effective - 1) < src_h.min_par

            source_par = PARImpact(
                location_id=asset.location_id,
                location_name=asset.location_name,
                on_hand_before=effective,
                on_hand_after=effective - 1,
                min_par=src_h.min_par if src_h else 0,
                max_par=src_h.max_par if src_h else 0,
                par_status_before=src_status_before,
                par_status_after=src_status_after,
            ) if src_h else None

            dest_par = PARImpact(
                location_id=to_loc.location_id,
                location_name=to_loc.name,
                on_hand_before=dst_h.on_hand if dst_h else 0,
                on_hand_after=(dst_h.on_hand if dst_h else 0) + 1,
                min_par=dst_h.min_par if dst_h else 1,
                max_par=dst_h.max_par if dst_h else 1,
                par_status_before=dst_h.par_status if dst_h else "critical",
                par_status_after=_compute_par_status(
                    (dst_h.on_hand if dst_h else 0) + 1,
                    dst_h.min_par if dst_h else 1,
                    dst_h.max_par if dst_h else 1,
                ),
            ) if dst_h else None

            if is_capital and days_to_expiry <= _CAPITAL_REFRESH_THRESHOLD_DAYS:
                action_type = RecommendationActionType.flag_refresh
                rationale = (
                    f"- **Source:** {asset.location_name} holds this capital asset expiring in "
                    f"{days_to_expiry} days — within the {_CAPITAL_REFRESH_THRESHOLD_DAYS}-day refresh threshold.\n"
                    f"- **Destination:** {to_loc.name} has a {priority}-priority need "
                    f"({dst_h.on_hand if dst_h else 0} on hand vs. min PAR {dst_h.min_par if dst_h else 1}).\n"
                    f"- Redistribution of an end-of-life capital asset is not recommended — procurement refresh initiated instead."
                )
                procurement_note = par_notes.get((to_loc.location_id, type_id), "")
            else:
                action_type = RecommendationActionType.redistribute
                src_line = (
                    f"- **Source:** {asset.location_name} holds {effective} unit(s)"
                    + (f" — overstocked by {effective - src_h.max_par} above max PAR {src_h.max_par}"
                       if src_h and effective > src_h.max_par else "")
                    + (f" — PAR {src_status_before}" if src_h and effective <= src_h.max_par else "")
                    + (" ⚠ This transfer drops source below min PAR." if would_understock_source else "")
                    + ".\n"
                ) if src_h else ""
                dst_line = (
                    f"- **Destination:** {to_loc.name} has {dst_h.on_hand if dst_h else 0} on hand "
                    f"(min PAR {dst_h.effective_min_par if dst_h else 1}) — {priority} stockout"
                    + (f", blocking {len(cases)} scheduled case(s)" if cases else "")
                    + ".\n"
                )
                impact_line = (
                    f"- **PAR impact:** {asset.location_name} {src_status_before} → {src_status_after}; "
                    f"{to_loc.name} {dst_h.par_status if dst_h else 'critical'} → "
                    f"{_compute_par_status((dst_h.on_hand if dst_h else 0) + 1, dst_h.min_par if dst_h else 1, dst_h.max_par if dst_h else 1)}."
                ) if src_h else ""
                rationale = src_line + dst_line + impact_line
                procurement_note = ""

            # Alternative source locations that could also have served this need
            # (feasible transit within shelf life) but were not selected — captured
            # so "why ship from <chosen> and not <other>?" grounds on real logic.
            alt_sources: list[RejectedAlternative] = []
            seen_alt_locs: set[str] = set()
            for other in available:
                if other.asset_id == asset.asset_id or other.type_id != type_id:
                    continue
                if other.location_id in (asset.location_id, to_loc.location_id):
                    continue
                if other.location_id in seen_alt_locs:
                    continue
                other_from = loc_map.get(other.location_id)
                if not other_from:
                    continue
                other_route = logistics.get((other_from.city.lower(), to_loc.city.lower()))
                other_days = _days_to_expiry(other.expiration_date)
                if other_days is None or not other_route or other_route["transit_days_ground"] >= other_days:
                    continue
                seen_alt_locs.add(other.location_id)
                alt_sources.append(RejectedAlternative(
                    candidate=other.location_name,
                    reason="alternative source not selected",
                    detail=f"also holds {other.type_name} (expires {other.expiration_date}, {other_days}d to expiry); {asset.location_name} selected",
                ))
                if len(alt_sources) >= 3:
                    break

            effective_on_hand[(asset.location_id, type_id)] = effective - 1
            satisfied_needs.add((to_loc.location_id, type_id))
            # Only a redistribute physically relocates the source unit; flag_refresh leaves
            # it in place (procurement happens at the destination). So only redistributed
            # units are off-limits to right-sizing.
            if action_type == RecommendationActionType.redistribute:
                claimed_asset_ids.add(asset.asset_id)
            recommendations.append(ActionableRecommendation(
                action_type=action_type,
                asset_id=asset.asset_id,
                type_id=asset.type_id,
                type_name=asset.type_name,
                from_location_id=asset.location_id,
                from_location=asset.location_name,
                to_location_id=to_loc.location_id,
                to_location=to_loc.name,
                priority=priority,
                transit_days_ground=route["transit_days_ground"],
                transit_days_air=route["transit_days_air"],
                ground_cost_usd=route["ground_cost_usd"],
                air_cost_usd=route["air_cost_usd"],
                expiration_date=asset.expiration_date,
                days_to_expiry=days_to_expiry,
                unit_cost=asset_type.unit_cost,
                reason=reason,
                rationale=rationale,
                source_par=source_par,
                dest_par=dest_par,
                cases_covered=cases,
                at_risk_case_count=len(cases),
                procurement_note=procurement_note,
                rejected_alternatives=alt_sources,
            ))
            break  # one physical asset → one destination; move to the next asset

    # Procure recommendations for critical needs with no redistribution candidate
    procure_flagged: set[tuple[str, str]] = set()
    for (loc, type_id, type_name, priority, reason) in critical_needs:
        need_key = (loc.location_id, type_id)
        if need_key in satisfied_needs or need_key in procure_flagged:
            continue
        procure_flagged.add(need_key)
        asset_type = type_map.get(type_id)
        dst_h = loc_par_map.get((loc.location_id, type_id))
        cases = at_risk_cases.get((loc.location_id, type_id), [])
        note = par_notes.get((loc.location_id, type_id), "")
        rationale = (
            f"- **Destination:** {loc.name} has {dst_h.on_hand if dst_h else 0} on hand "
            f"(min PAR: {dst_h.min_par if dst_h else 1}) — critical stockout.\n"
            f"- **Network search:** No available redistribution candidate found.\n"
            + (f"- {note}\n" if note else "- New procurement required.\n")
            + (f"- {len(cases)} at-risk case(s) pending." if cases else "")
        )
        recommendations.append(ActionableRecommendation(
            action_type=RecommendationActionType.procure,
            type_id=type_id,
            type_name=type_name,
            to_location_id=loc.location_id,
            to_location=loc.name,
            priority="critical",
            unit_cost=asset_type.unit_cost if asset_type else 0.0,
            reason=reason,
            rationale=rationale,
            dest_par=PARImpact(
                location_id=loc.location_id,
                location_name=loc.name,
                on_hand_before=dst_h.on_hand if dst_h else 0,
                on_hand_after=(dst_h.on_hand if dst_h else 0) + 1,
                min_par=dst_h.min_par if dst_h else 1,
                max_par=dst_h.max_par if dst_h else 1,
                par_status_before=dst_h.par_status if dst_h else "critical",
                par_status_after=_compute_par_status(
                    (dst_h.on_hand if dst_h else 0) + 1,
                    dst_h.min_par if dst_h else 1,
                    dst_h.max_par if dst_h else 1,
                ),
            ) if dst_h else None,
            cases_covered=cases,
            at_risk_case_count=len(cases),
            procurement_note=note,
            estimated_lead_time_days=90 if type_map.get(type_id) and type_map[type_id].asset_class == "capital" else 30,
        ))

    # Reduce-excess (right-size) recommendations: positions holding above max PAR. The
    # engine sheds the overage back to the ceiling — freeing working capital and the
    # carrying cost on it, and lifting turns. Deterministic; the agents explain it. Uses
    # the EFFECTIVE on_hand (live, net of units already committed to a redistribution this
    # run) and excludes those claimed assets, so a unit is never both moved and shed.
    par_by_key = {(r["location_id"], r["type_id"]): r for r in _load_par_levels(overlay)}
    for loc in locations:
        for h in loc.par_health:
            pr = par_by_key.get((loc.location_id, h.type_id))
            unit_cost = pr["unit_cost"] if pr else (type_map[h.type_id].unit_cost if h.type_id in type_map else 0.0)
            carry_rate = (pr["annual_carrying_cost_usd"] / pr["avg_inventory_value_usd"]) if pr and pr.get("avg_inventory_value_usd") else 0.0
            # Sheddable stock = held units NOT already claimed by a redistribution this run
            # (can't move AND shed the same unit). Shed worst shelf-life first, then worst
            # condition — retire the stock you'd least want to keep. max_par 0 is valid
            # ("hold none here" — e.g. stranded capital at a DC).
            candidates = sorted(
                (a for a in assets
                 if a.location_id == loc.location_id and a.type_id == h.type_id
                 and a.status not in ("in_transfer", "expired", "removed")
                 and a.asset_id not in claimed_asset_ids),
                key=lambda a: (a.expiration_date or "9999-12-31", a.condition_score),
            )
            excess_units = len(candidates) - h.max_par
            if excess_units <= 0:
                continue
            shed_asset_ids = [a.asset_id for a in candidates[:excess_units]]
            shed_n = len(shed_asset_ids)
            if shed_n == 0:
                continue
            excess_value = shed_n * unit_cost
            carrying_freed = excess_value * carry_rate
            rationale = (
                f"- **Position:** {loc.name} holds {len(candidates)} {h.type_name} against a max PAR of "
                f"{h.max_par} — {excess_units} unit(s) above ceiling.\n"
                f"- **Right-size:** shed {shed_n} unit(s) back to max PAR ({', '.join(shed_asset_ids)}) — frees "
                f"${excess_value:,.0f} of working capital and ~${carrying_freed:,.0f}/yr in carrying cost.\n"
                f"- **PAR impact:** {h.par_status} → in_range; network turns improve as held inventory falls."
            )
            recommendations.append(ActionableRecommendation(
                action_type=RecommendationActionType.reduce_excess,
                type_id=h.type_id,
                type_name=h.type_name,
                to_location_id=loc.location_id,
                to_location=loc.name,
                priority="medium",
                unit_cost=unit_cost,
                reason=f"Overstocked — {len(candidates)} on hand vs max PAR {h.max_par}; {excess_units} unit(s) excess",
                rationale=rationale,
                excess_units=shed_n,
                shed_asset_ids=shed_asset_ids,
                excess_value_usd=excess_value,
                carrying_freed_usd=carrying_freed,
                dest_par=PARImpact(
                    location_id=loc.location_id,
                    location_name=loc.name,
                    on_hand_before=len(candidates),
                    on_hand_after=h.max_par,
                    min_par=h.min_par,
                    max_par=h.max_par,
                    par_status_before=h.par_status,
                    par_status_after="in_range",
                ),
            ))

    # Needs that received neither a redistribution nor a procurement — no feasible
    # source within shelf life and not flagged for critical procurement.
    for (loc, type_id, type_name, priority, reason) in all_needs:
        key = (loc.location_id, type_id)
        if key in satisfied_needs or key in procure_flagged:
            continue
        uncovered_reasons.append(RejectedAlternative(
            candidate=loc.name,
            reason="no feasible redistribution source",
            detail=f"{type_name}: no available unit with a transit window inside its shelf life, or all sources protected by min PAR",
        ))

    # Sort and assign ARM-XXX IDs. Stockouts (critical/high) lead; within the medium
    # right-size tier, the largest capital freed surfaces first (so the high-value DC
    # excess isn't truncated). The cap is generous enough to keep every right-size action.
    MAX_RECS = 40
    priority_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    recommendations.sort(key=lambda r: (priority_order.get(r.priority, 3), r.days_to_expiry, -r.excess_value_usd, r.to_location_id))
    for idx, rec in enumerate(recommendations[:MAX_RECS], start=1):
        rec.recommendation_id = f"ARM-{idx:03d}"

    # Cost avoidance: unique (to_location, type_id) from critical/high redistribute/procure
    seen: set[tuple[str, str]] = set()
    cost_avoidance = 0.0
    for rec in recommendations:
        if rec.priority in ("critical", "high") and rec.action_type in (
            RecommendationActionType.redistribute, RecommendationActionType.procure
        ):
            key = (rec.to_location_id, rec.type_id)
            if key not in seen:
                seen.add(key)
                t = type_map.get(rec.type_id)
                if t:
                    cost_avoidance += t.unit_cost

    summary = AnalyticsSummary(
        total_assets=len(assets),
        available_count=len(available),
        expiring_soon_count=len(expiring_soon),
        critical_needs_count=len(critical_needs),
        high_needs_count=len(high_needs),
        estimated_cost_avoidance=cost_avoidance,
        recommendations=recommendations[:MAX_RECS],
        uncovered_reasons=uncovered_reasons[:12],
    )
    return summary


DEFAULT_OVERLAY: dict = {
    "asset_updates": [],
    "new_transfers": [],
    "covered_events": [],
    "imported_assets": [],
    "par_overrides": [],
    "procurement_flags": [],
    "shed_units": [],
    "import_metadata": None,
}


def format_grounding(summary: AnalyticsSummary) -> str:
    """Render the deterministic recommendations + decision trace as a context block
    the orchestrator reasons over. This is the retrieved "R" in tool-grounded RAG:
    the agents explain THESE, they never recompute, re-rank, or invent them."""
    sheds = [r for r in summary.recommendations if r.action_type.value == "reduce_excess"]
    redistributes = [r for r in summary.recommendations if r.action_type.value == "redistribute"]
    procures = [r for r in summary.recommendations if r.action_type.value in ("procure", "flag_refresh")]
    shed_capital = sum(r.excess_value_usd for r in sheds)
    shed_carrying = sum(r.carrying_freed_usd for r in sheds)
    lines: list[str] = [
        "DETERMINISTIC NETWORK-OPTIMIZATION RECOMMENDATIONS — authoritative output of the",
        "network-optimization engine. These span THREE action types: REDISTRIBUTE (move stock),",
        "PROCURE (buy new), and RIGHT-SIZE / REDUCE-EXCESS (shed overstock to free capital and lift",
        "inventory turns). Explain and reason over ALL of them — present right-size actions too, never",
        "only transfers. Do NOT recompute, re-rank, omit, or alter any IDs, locations, quantities,",
        "dates, or dollar figures.",
        "",
        f"Network snapshot: {summary.total_assets} assets, {summary.available_count} available, "
        f"{summary.expiring_soon_count} expiring within 30 days, {summary.critical_needs_count} critical "
        f"and {summary.high_needs_count} high-priority needs. "
        f"Recommendations: {len(redistributes)} redistribute, {len(procures)} procure/refresh, "
        f"{len(sheds)} right-size (frees ${shed_capital:,.0f} capital and ~${shed_carrying:,.0f}/yr "
        f"carrying cost). Estimated cost avoidance: ${summary.estimated_cost_avoidance:,.0f}.",
        "",
    ]
    if not summary.recommendations:
        lines.append("No actionable redistribution recommendations for the current network state.")
    for r in summary.recommendations:
        lines.append(f"[{r.recommendation_id}] {r.action_type.value.upper()} — {r.type_name} (priority: {r.priority})")
        if r.action_type.value in ("redistribute", "flag_refresh"):
            lines.append(f"  From {r.from_location} → To {r.to_location}")
            lines.append(
                f"  Asset {r.asset_id}, expires {r.expiration_date} ({r.days_to_expiry}d); "
                f"transit {r.transit_days_ground}d ground / {r.transit_days_air}d air; "
                f"cost avoidance ${r.unit_cost:,.0f}"
            )
        elif r.action_type.value == "reduce_excess":
            lines.append(
                f"  At {r.to_location} — right-size: shed {r.excess_units} unit(s) above max PAR; "
                f"frees ${r.excess_value_usd:,.0f} capital and ~${r.carrying_freed_usd:,.0f}/yr carrying cost; "
                f"raises turns (no demand impact)"
            )
        else:
            lines.append(
                f"  To {r.to_location} — procure (lead time {r.estimated_lead_time_days}d, "
                f"unit cost ${r.unit_cost:,.0f})"
            )
        if r.at_risk_case_count:
            lines.append(f"  Covers {r.at_risk_case_count} at-risk case(s): {', '.join(r.cases_covered)}")
        if r.rejected_alternatives:
            alts = "; ".join(f"{a.candidate} ({a.detail})" for a in r.rejected_alternatives)
            lines.append(f"  Alternative sources NOT selected: {alts}")
        lines.append("")
    if summary.uncovered_reasons:
        lines.append("LOCATIONS DELIBERATELY NOT GIVEN A NEW REDISTRIBUTION (use to answer 'why not <location>?'):")
        for u in summary.uncovered_reasons:
            lines.append(f"  - {u.candidate}: {u.reason} — {u.detail}")
        lines.append("")
    return "\n".join(lines)

