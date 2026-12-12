# Fictional pilot world for the MRFPS examples site. Every name, place, number and document here is invented.
import json
W = []


def n(label, id, rels=(), **f):
    rr = []
    for r in rels:
        d = {"type": r[0], "to": r[1]}
        if len(r) > 2:
            d["props"] = r[2]
        rr.append(d)
    W.append({"label": label, "id": id, "fields": f, "rels": rr})


n("OrganizationalPurpose", "PUR-001", [("IS_REALIZED_BY", m) for m in ["MIS-EVAC-NAT-01", "MIS-EVAC-REG-01", "MIS-EVAC-REG-02", "MIS-EVAC-LOC-01"]],
  name_he="הגנה על חיי תושבי אזור הגבול ושמירה על רציפות חייהם",
  statement="להגן על חיי התושבים באזור מאוים ולשמור על רציפות חייהם וקהילתם עד שובם הביתה",
  beneficiary="תושבי יישובי גזרת הגבול הצפונית הבדויה")
n("MissionTemplate", "TPL-MIS-EVAC-001", [], name_he="תבנית משימה: פינוי אוכלוסייה וקליטתה בחירום", domain="EMERGENCY_CIVIL_DEFENSE", scope_level="NATIONAL",
  mandatory_task_codes=[f"TSK-{i:02d}" for i in range(1, 13)], mandatory_phase_codes=["PHS-1", "PHS-2", "PHS-3", "PHS-4", "PHS-5"],
  reference_scenario_codes=["SCR-A", "SCR-B", "SCR-C"], review_cycle_months=24, version="2.0", status="ACTIVE")
INST = ("INSTANTIATED_FROM", "TPL-MIS-EVAC-001", {"version": "2.0"})
n("Mission", "MIS-EVAC-NAT-01", [INST, ("HAS_OBJECTIVE", "OBJ-01"), ("HAS_OBJECTIVE", "OBJ-02"), ("HAS_CRITICAL_TASK", "TSK-05"), ("HAS_CRITICAL_TASK", "TSK-07"),
                                 ("BASED_ON", "LAW-GOV-4100"), ("OPERATES_UNDER", "CON-GEO-BANDS"), ("OPERATES_UNDER", "CON-DURATION-21D")],
  name_he='קליטה וטיפול ארצי באוכלוסייה מפונה ("שער הבית")', normative_source="החלטת ממשלה בדויה 4100 (2011)", mission_type="EVACUATION_AND_RECEPTION",
  scope_level="NATIONAL", evacuation_class="MIXED", owner="ROL-MTA-01", criticality="CRITICAL",
  criticality_rationale="בלי קליטה מסודרת, פינוי של עשרות אלפי תושבים הופך לפיזור לא מנוהל", geographic_scope="כל הגזרות; ללא חיתוך לפי טווח מהגבול",
  planned_population=60000, max_duration_days=21, plan_status="OUTDATED", record_status="HUMAN_REVIEW_REQUIRED", quality_gate_status="NOT_YET_AUTHORIZED",
  budget_source_status="PENDING", last_reviewed_at="2019-03-01T00:00:00Z", last_exercised_at="2025-05-14T00:00:00Z", version="1.3", valid_from="2011-09-01T00:00:00Z")
n("Mission", "MIS-EVAC-REG-01", [INST, ("HAS_CRITICAL_TASK", "TSK-03"), ("HAS_CRITICAL_TASK", "TSK-04"), ("OPERATES_UNDER", "CON-GEO-BANDS")],
  name_he='פינוי מבצעי של יישובי 0–2 ק"מ ("קו ראשון")', normative_source="תוכנית אופרטיבית בדויה של מחוז הצפון (2016)", mission_type="EVACUATION_AND_RECEPTION",
  scope_level="REGIONAL", evacuation_class="ORGANIZED", owner="ROL-MTA-02", criticality="CRITICAL", criticality_rationale="יישובים צמודי גבול חשופים לאש ישירה בלי זמן התרעה",
  geographic_scope='0–2 ק"מ מהגבול: 9 יישובים, בלי העיר נווה צפון', planned_population=8200, max_duration_days=21, plan_status="APPROVED_PARTIAL",
  record_status="APPROVED", quality_gate_status="READY_WITH_WARNINGS", budget_source_status="SECURED", last_reviewed_at="2024-11-20T00:00:00Z",
  last_exercised_at="2025-05-14T00:00:00Z", version="2.1", valid_from="2016-06-01T00:00:00Z")
n("Mission", "MIS-EVAC-REG-02", [INST, ("OPERATES_UNDER", "CON-GEO-BANDS")],
  name_he='ריענון והפוגה ליישובי 2–7 ק"מ', normative_source="אין תוכנית מאושרת; קיימת רק בגזרה הדרומית הבדויה", mission_type="RESPITE", scope_level="REGIONAL",
  evacuation_class="RESPITE", owner="UNASSIGNED", criticality="HIGH", criticality_rationale="תושבי הטווח השני נשארים תחת אש בלי מסלול יציאה או הפוגה",
  geographic_scope='2–7 ק"מ מהגבול, כולל העיר נווה צפון', planned_population=31000, max_duration_days=7, plan_status="NONE", record_status="DRAFT",
  quality_gate_status="FAILED_QUALITY_GATE", budget_source_status="NONE", version="0.1", valid_from="2026-01-01T00:00:00Z")
n("Mission", "MIS-EVAC-LOC-01", [INST, ("SUB_MISSION_OF", "MIS-EVAC-NAT-01"), ("HAS_CRITICAL_TASK", "TSK-07")],
  name_he="פינוי תושבי מועצה אזורית עמק הדרור ורציפות קהילתית", normative_source="תיק חירום מועצתי בדוי, מהדורה 2023", mission_type="EVACUATION_AND_RECEPTION",
  scope_level="LOCAL", evacuation_class="MIXED", owner="ROL-EHD-01", criticality="CRITICAL", criticality_rationale="המועצה אחראית לרציפות הקהילה גם מחוץ לתחומה",
  geographic_scope="5 יישובי המועצה ומוקדי הקליטה בעיר חוף התכלת", planned_population=4870, max_duration_days=21, plan_status="DRAFT", record_status="AI_ANALYZED",
  quality_gate_status="REQUIRES_CLARIFICATION", budget_source_status="PENDING", last_reviewed_at="2023-09-01T00:00:00Z", version="1.0", valid_from="2023-09-01T00:00:00Z")
n("MissionObjective", "OBJ-01", [], statement="כל תושב שהתבקש להתפנות נמצא במקום קליטה מוגן תוך 24 שעות מהוראת הפינוי",
  success_definition="95% לפחות מהמפונים המאורגנים משובצים בתוך 24 שעות, לפי מרשם המפונים")
n("MissionObjective", "OBJ-02", [], statement="שמירה על רצף חינוך ורווחה במהלך השהייה", success_definition="")
for i, (nm, o, dur) in enumerate([("התרעה והחלטה", "הוראת פינוי חתומה", 0.5), ("יציאה", "יציאת אחרון המפונים המאורגנים", 1), ("קליטה ושיבוץ", "כל המפונים משובצים", 2),
                                   ("שהייה ממושכת", "החלטת חזרה", 21), ("חזרה ושיקום", "חזרת 80% מהתושבים", 30)], 1):
    n("EvacuationPhase", f"PHS-{i}", [], name_he=nm, phase_order=i, entry_condition="סיום השלב הקודם" if i > 1 else "החלטת דרג מוסמך",
      exit_condition=o, typical_duration_days=dur)
T = [("TSK-01", "קבלת החלטת פינוי ופרסומה", "DEFINED_IN_PLANS", 2), ("TSK-02", "הודעה לתושבים בכל הערוצים", "PARTIAL", 3),
     ("TSK-03", "הסעת מפונים ללא רכב", "DEFINED_IN_PLANS", 6), ("TSK-04", "פינוי אוכלוסיות מיוחדות", "PARTIAL", 4), ("TSK-05", "שיבוץ בקליטה", "PARTIAL", 12),
     ("TSK-06", "מענה רפואי ונפשי", "MISSING", 24), ("TSK-07", "מרשם מפונים מאוחד", "MISSING", 12), ("TSK-08", "חינוך למפונים", "PARTIAL", 120),
     ("TSK-09", "רווחה ותמיכה כלכלית", "PARTIAL", 72), ("TSK-10", "אבטחת היישובים המפונים", "DEFINED_IN_PLANS", 6),
     ("TSK-11", "תקשורת שוטפת עם המפונים", "PARTIAL", 24), ("TSK-12", "תכנון חזרה", "MISSING", None)]
for c, s, d, h in T:
    f = dict(statement=s, criticality="CRITICAL" if c in ("TSK-01", "TSK-03", "TSK-05", "TSK-07") else "HIGH", definition_status=d)
    if h:
        f["max_start_hours"] = h
    ph = "PHS-1" if c in ("TSK-01", "TSK-02") else "PHS-2" if c in ("TSK-03", "TSK-04", "TSK-10") else "PHS-5" if c == "TSK-12" else "PHS-3"
    n("CriticalTask", c, [("IN_PHASE", ph)], **f)
n("RequiredOutcome", "OUT-01", [], statement="מפונים מאורגנים משובצים", target_value=95, unit="PERCENT", threshold_status="DECLARED_UNVERIFIED")
n("RequiredOutcome", "OUT-02", [], statement="תלמידים מפונים חוזרים ללימודים", target_value=5, unit="DAYS", threshold_status="THRESHOLD_MISSING")
n("MissionCondition", "CON-GEO-BANDS", [], category="GEOGRAPHIC_RANGE", baseline_value='0–2 ק"מ', stress_value='0–7 ק"מ כולל ערים', baseline_number=2, stress_number=7, unit="KM")
n("MissionCondition", "CON-DURATION-21D", [], category="DURATION", baseline_value="14 יום", stress_value="21 יום ומעלה", baseline_number=14, stress_number=21, unit="DAYS")
n("MissionCondition", "CON-SELF-EVAC", [], category="EXIT_PATTERN", baseline_value="10% מתפנים עצמאית", stress_value="40% מתפנים עצמאית", baseline_number=10, stress_number=40, unit="PERCENT")
n("MissionConstraint", "CTR-AUTHORITY", [], statement="למועצה אין סמכות ותקציב מחוץ לתחום השיפוט שלה", constraint_type="AUTHORITY", mitigation="הסכם רשות קולטת (AGR-403)")
n("MissionConstraint", "CTR-PRIVACY", [], statement="מרשם המפונים מכיל מידע אישי ומחייב בסיס חוקי לשיתוף", constraint_type="PRIVACY", mitigation="הסכם שיתוף מידע והתממה בדוחות")
n("PerformanceCriterion", "PCR-PLACEMENT-24H", [], statement="שיבוץ מפונים מאורגנים תוך 24 שעות", target_value=24, unit="HOURS", comparator="LE",
  threshold_status="DECLARED_UNVERIFIED", threshold_source="SRC-001 סעיף 4.2", is_specific=True, is_measurable=True, is_condition_aware=False, is_time_bounded=True,
  is_verifiable=True, measurement_method="השוואת זמן הוראת הפינוי לזמן השיבוץ במרשם")
n("PerformanceCriterion", "PCR-SERVICES", [], statement="מתן שירותים הולמים למפונים", unit="COUNT", comparator="GE", threshold_status="THRESHOLD_MISSING",
  threshold_source="SRC-001 סעיף 6", is_specific=False, is_measurable=False, is_condition_aware=False, is_time_bounded=False, is_verifiable=False, measurement_method="")
n("EvacuationZone", "ZON-NORTH-0-2", [], name_he='גזרה צפונית 0–2 ק"מ', sector="NORTH", band_min_km=0, band_max_km=2, includes_cities=False, population_estimate=8200, unprotected_share_pct=18)
n("EvacuationZone", "ZON-NORTH-2-5", [], name_he='גזרה צפונית 2–5 ק"מ', sector="NORTH", band_min_km=2, band_max_km=5, includes_cities=True, population_estimate=26400, unprotected_share_pct=31)
n("EvacuationZone", "ZON-NORTH-5-7", [], name_he='גזרה צפונית 5–7 ק"מ', sector="NORTH", band_min_km=5, band_max_km=7, includes_cities=False, population_estimate=4600, unprotected_share_pct=12)
for cid, nm, ct, d, p, u, cet, kt, z in [("COM-9001", "כפר דרור", "KIBBUTZ", 1.2, 780, 90, True, True, "ZON-NORTH-0-2"),
                                         ("COM-9002", "נחל אלה", "MOSHAV", 1.8, 1150, 240, True, True, "ZON-NORTH-0-2"),
                                         ("COM-9003", "רמת ארזים", "COMMUNITY_SETTLEMENT", 3.4, 2300, 410, True, False, "ZON-NORTH-2-5"),
                                         ("COM-9004", "נווה צפון", "CITY", 4.1, 21800, 7300, False, False, "ZON-NORTH-2-5"),
                                         ("COM-9005", "גבעת שקד", "KIBBUTZ", 6.2, 640, 40, True, True, "ZON-NORTH-5-7")]:
    n("Community", cid, [("IN_ZONE", z), ("HOSTED_BY", "ORG-HTK", {"planned_persons": p})], name_he=nm, cbs_code=int(cid[4:]), community_type=ct,
      distance_km=d, population=p, unprotected_population=u, has_emergency_team=cet, keep_together=kt)
for pid, gt, sz, b, pr, tn in [("POP-ELDERLY-01", "ELDERLY", 640, "REGISTRY", 1, "ACCESSIBLE"), ("POP-DISABILITY-01", "DISABILITY", 85, "SURVEY", 1, "ACCESSIBLE"),
                               ("POP-MEDICAL-01", "MEDICAL_DEPENDENT", 23, "REGISTRY", 1, "MEDICAL"), ("POP-CHILDREN-01", "CHILDREN", 1520, "REGISTRY", 2, "STANDARD"),
                               ("POP-SELF-01", "SELF_EVACUEES", 1900, "ESTIMATE", 3, "NONE")]:
    n("PopulationGroup", pid, [], group_type=gt, estimated_size=sz, size_basis=b, evacuation_priority=pr, transport_need=tn, vetting_required=False,
      description="תושבי מועצה אזורית עמק הדרור (בדויה)")
for oid, nm, ot, bp, r in [("ORG-MTA", "מטה החירום האזרחי הארצי (בדוי)", "NATIONAL_AGENCY", True, "ROL-MTA-01"),
                           ("ORG-EHD", "מועצה אזורית עמק הדרור (בדויה)", "LOCAL_AUTHORITY", True, "ROL-EHD-01"),
                           ("ORG-NVZ", "עיריית נווה צפון (בדויה)", "LOCAL_AUTHORITY", True, "ROL-NVZ-01"),
                           ("ORG-HTK", "עיריית חוף התכלת (בדויה)", "LOCAL_AUTHORITY", True, "ROL-HTK-01"),
                           ("ORG-GDR", 'חברת ההסעות "גליל דרך" (בדויה)', "CONTRACTOR", False, "ROL-GDR-01"),
                           ("ORG-MLG", "משרד השלטון המקומי (בדוי)", "MINISTRY", True, "ROL-MLG-01")]:
    n("Organization", oid, [], name_he=nm, org_type=ot, has_binding_powers=bp, emergency_contact_role=r)
for rid, t, da, o, dep in [("ROL-MTA-01", "ראש מטה החירום האזרחי", "מאשר תוכניות ארציות", "ORG-MTA", "ROL-MTA-02"),
                           ("ROL-MTA-02", "ראש ענף תכנון פינוי", "מאשר תוכניות אזוריות", "ORG-MTA", ""),
                           ("ROL-EHD-01", "ראש המועצה", "מוסמך להורות על פינוי יזום בתחום המועצה", "ORG-EHD", "ROL-EHD-02"),
                           ("ROL-EHD-02", "מנהלת מכלול אוכלוסייה", "מנהלת מרשם מפונים ושיבוץ", "ORG-EHD", ""),
                           ("ROL-NVZ-01", "ראש העירייה", "מוסמך בתחום העיר", "ORG-NVZ", ""),
                           ("ROL-HTK-01", "מנהל מכלול קליטה", "מקצה אתרי קליטה בעיר", "ORG-HTK", ""),
                           ("ROL-GDR-01", "מנהל תפעול", "מפעיל צי הסעות", "ORG-GDR", ""),
                           ("ROL-MLG-01", "ממונה חירום במשרד", "מתקצב הפעלה", "ORG-MLG", ""),
                           ("ROL-MRF-01", "בעלת תחום מוכנות (מאשרת אנושית)", "מאשרת דרישות, ממצאים והמלצות במערכת", "ORG-MTA", "")]:
    n("Role", rid, [("HOLDS_ROLE", o)], title=t, decision_authority=da, min_rank="בכיר", deputy_role=dep)
n("LegalBasis", "LAW-GOV-4100", [], name_he="החלטת ממשלה בדויה 4100: קליטת אוכלוסייה מפונה", basis_type="GOV_DECISION", reference_number="4100",
  issued_at="2011-09-01T00:00:00Z", last_updated_at="2011-09-01T00:00:00Z", is_binding=True)
n("LegalBasis", "LAW-PROC-17", [], name_he="נוהל בדוי 17: שיבוץ מפונים ברשות קולטת", basis_type="PROCEDURE", reference_number="17",
  issued_at="2018-02-01T00:00:00Z", last_updated_at="2022-06-01T00:00:00Z", is_binding=False)
n("PlanApproval", "APR-NAT01-01", [], approval_status="EXPIRED", approved_at="2011-10-15T00:00:00Z", expires_at="2016-10-15T00:00:00Z", conditions="עדכון כל 5 שנים ותרגיל שנתי",
  description="אישור תוכנית MIS-EVAC-NAT-01 בידי ROL-MTA-01")
n("PlanApproval", "APR-REG01-01", [], approval_status="APPROVED", approved_at="2024-12-01T00:00:00Z", expires_at="2027-12-01T00:00:00Z",
  conditions="בתנאי השלמת הסכם הסעות נגישות", description="אישור תוכנית MIS-EVAC-REG-01")
n("ReferenceScenario", "SCR-A", [], name_he="תרחיש א: סבב קצר", scenario_code="A", threat_type="HOSTILE_ACTION", fronts="צפון", warning_time_class="DAYS",
  includes_cities=False, population_to_evacuate=8200, duration_days=5, self_evacuation_share_pct=10)
n("ReferenceScenario", "SCR-B", [], name_he="תרחיש ב: לחימה ממושכת בגזרה הצפונית", scenario_code="B", threat_type="HOSTILE_ACTION", fronts="צפון",
  warning_time_class="HOURS", includes_cities=True, population_to_evacuate=39200, duration_days=21, self_evacuation_share_pct=40)
for cid, s, a in [("CAP-01", "יכולת להסיע מפונים ללא רכב פרטי", "TRANSPORT"), ("CAP-02", "יכולת לקלוט ולשבץ מפונים", "RECEPTION"),
                  ("CAP-03", "יכולת לנהל מרשם מפונים מאוחד", "REGISTRY"), ("CAP-04", "יכולת לקיים רצף חינוך", "SERVICES")]:
    n("Capability", cid, [], statement=s, capability_area=a)
RR = [("RR-01", 'הסעה נגישה לכל בני 75 ומעלה ולבעלי מוגבלות ביישובי 0–2 ק"מ תוך 6 שעות', "PERFORMANCE", 6, "HOURS", "DECLARED_UNVERIFIED", "CRITICAL",
       "תוצאות תרגיל שטח עם רכבים נגישים בפועל", "APPROVED", "ROL-EHD-02"),
      ("RR-02", "קיבולת קליטה מוגנת ל-39,200 מפונים בתרחיש ב", "STRUCTURAL", 39200, "PERSONS", "DECLARED_UNVERIFIED", "CRITICAL",
       "חוזים בתוקף ואישור מיגון לאתרי הקליטה", "APPROVED", "ROL-HTK-01"),
      ("RR-03", "מרשם מפונים מאוחד שמכסה גם מתפנים עצמאיים", "STRUCTURAL", None, None, "BINARY", "CRITICAL",
       "בדיקת מערכת: שליפת מיקום של 95% מהתושבים", "APPROVED", "ROL-EHD-02"),
      ("RR-04", "שיבוץ מפונים מאורגנים תוך 24 שעות", "PERFORMANCE", 24, "HOURS", "DECLARED_UNVERIFIED", "HIGH", "נתוני זמני שיבוץ מתרגיל או מאירוע", "APPROVED", "ROL-HTK-01"),
      ("RR-05", "חזרת תלמידים ללימודים במקום הקליטה", "SOFT", None, "DAYS", "THRESHOLD_MISSING", "HIGH", "רשימת שיבוץ תלמידים במוסדות קולטים", "PROPOSED_BY_AI", "ROL-HTK-01"),
      ("RR-06", "מוקד מידע דו-כיווני למפונים בעברית ובערבית", "RESILIENCE", None, None, "BINARY", "MEDIUM", "בדיקת זמינות מוקד בתרגיל", "APPROVED", "ROL-EHD-02")]
for rid, s, rt, th, u, ts, cr, ev, ap, own in RR:
    f = dict(statement=s, req_type=rt, threshold_status=ts, criticality=cr, required_evidence=ev, approval_status=ap)
    if th is not None:
        f["acceptance_threshold"] = th
    if u:
        f["unit"] = u
    if ap == "APPROVED":
        f["approved_by"] = "ROL-MRF-01"
    n("ReadinessRequirement", rid, [("ACTIVE_UNDER", "SCR-B"), ("OWNED_BY", own), ("DERIVED_FROM", "SRC-001", {"locator": "סעיף 4"})], **f)
n("ReadinessComponent", "RCM-01", [], name_he="רכבים נגישים", family="RESOURCES", required_quantity=49, unit="SEATS")
n("ReadinessComponent", "RCM-02", [], name_he="מקומות בקליטה מוגנת", family="RESOURCES", required_quantity=39200, unit="BEDS")
n("DecisionRule", "DR-01", [], rule_type="EVACUATION_TRIGGER", condition_expression='ירי ישיר על יישובי 0–2 ק"מ במשך 2 ימים רצופים לפחות',
  action="המלצה לפינוי יזום של ZON-NORTH-0-2", max_decision_hours=6, dmn_ref="dmn/evac_trigger_v3")
n("DecisionRule", "DR-02", [], rule_type="HOTEL_SWITCH", condition_expression="שהייה במבנה ציבור מעל 72 שעות", action="העברה למלון לפי חוזה רדום",
  max_decision_hours=24, dmn_ref="dmn/hotel_switch_v1")
n("ReceptionSite", "SIT-101", [], name_he='בית ספר "אופק", חוף התכלת', site_type="SCHOOL", capacity_persons=400, protection_compliant=True, accessible=False,
  contract_status="REQUISITION_READY", priority_rank=1)
n("ReceptionSite", "SIT-102", [], name_he='מלון "גלי ים", חוף התכלת', site_type="HOTEL", capacity_persons=650, protection_compliant=True, accessible=True,
  contract_status="DORMANT_CONTRACT", priority_rank=2)
n("ReceptionSite", "SIT-103", [], name_he='מלון "שקד", חוף התכלת', site_type="HOTEL", capacity_persons=380, protection_compliant=False, accessible=True,
  contract_status="NONE", priority_rank=3)
n("TransportResource", "TRN-201", [], name_he="אוטובוסים של גליל דרך", resource_type="BUS", seats=1750, accessible_seats=0, activation_hours=4)
n("TransportResource", "TRN-202", [], name_he="רכבים נגישים של גליל דרך", resource_type="ACCESSIBLE_VEHICLE", seats=48, accessible_seats=24, activation_hours=8)
n("Route", "RTE-301", [], name_he="כביש 899 הבדוי", route_role="PRIMARY", security_status="CONDITIONAL", coordinated_with_military=True, travel_minutes=95)
n("Route", "RTE-302", [], name_he="דרך הנחל (חלופי)", route_role="ALTERNATE", security_status="UNKNOWN", coordinated_with_military=False, travel_minutes=140)
n("Agreement", "AGR-401", [], name_he="הסכם הסעות נגישות עם גליל דרך", agreement_type="TRANSPORT", signed_at="2021-03-01T00:00:00Z", expires_at="2025-03-01T00:00:00Z",
  activation_trigger="הוראת פינוי", quantity=24)
n("Agreement", "AGR-402", [], name_he='חוזה רדום מלון "גלי ים"', agreement_type="HOTEL", signed_at="2023-05-01T00:00:00Z", expires_at="2027-05-01T00:00:00Z",
  activation_trigger='הודעת מטה החירום, 12 שעות מראש', quantity=650)
n("Agreement", "AGR-403", [], name_he="הסכם רשות קולטת: עמק הדרור וחוף התכלת", agreement_type="HOST_AUTHORITY", signed_at="2024-01-10T00:00:00Z",
  expires_at="2026-12-31T00:00:00Z", activation_trigger="הוראת פינוי", quantity=4870)
n("InformationSystem", "SYS-EHD-REG", [], name_he="מרשם התושבים של המועצה", system_type="POPULATION_REGISTRY", identified_records=4520, covers_self_evacuees=False,
  update_latency_hours=48)
n("InformationSystem", "SYS-NAT-EVAC", [], name_he="מערכת המפונים הארצית", system_type="SERVICE_MANAGEMENT", identified_records=0, covers_self_evacuees=True,
  update_latency_hours=6)
n("PopulationSnapshot", "PSN-9002-2026-10-10", [], as_of="2026-10-10T08:00:00Z", evacuated_organized=610, evacuated_self=380, stayed=95, location_unknown=65, returned=0,
  description="תמונת מצב של נחל אלה (COM-9002)")
n("ServiceArrangement", "SRV-EDU-01", [], name_he="חינוך למפונים", service_type="EDUCATION", standard_per_capita="כיתה ל-28 תלמידים", max_start_days=5, staff_required=60, staff_reserve=8)
n("ServiceArrangement", "SRV-WEL-01", [], name_he="רווחה למפונים", service_type="WELFARE", standard_per_capita="עובד סוציאלי ל-150 מפונים", max_start_days=2, staff_required=33,
  staff_reserve=4)
n("WorkforcePool", "WFP-501", [], name_he="עובדי המועצה", pool_type="MUNICIPAL_STAFF", size=120, trained_count=45, vetted_count=120, last_training_at="2024-02-01T00:00:00Z")
n("WorkforcePool", "WFP-502", [], name_he="צוותי חירום יישוביים", pool_type="COMMUNITY_EMERGENCY_TEAM", size=70, trained_count=62, vetted_count=70,
  last_training_at="2025-11-01T00:00:00Z")
n("BudgetSource", "BUD-601", [], name_he="תקציב הפעלה לקליטה", budget_type="ACTIVATION", amount_nis=42000000, per_person_day_nis=330, approval_status="PENDING")
n("CommunicationChannel", "CHN-701", [], name_he="יישומון המועצה", channel_type="APP", two_way=True, languages=["he", "en"], includes_operational_instructions=True)
n("CommunicationChannel", "CHN-702", [], name_he="מוקד 106 המועצתי", channel_type="HOTLINE", two_way=True, languages=["he", "ar", "ru"], includes_operational_instructions=True)
n("CommunicationChannel", "CHN-703", [], name_he="קבוצות ווטסאפ יישוביות", channel_type="MESSAGING_GROUP", two_way=True, languages=["he"], includes_operational_instructions=False)
n("ControlCenter", "HQ-801", [], name_he='חמ"ל אזורי צפון', hq_level="REGIONAL", single_point_of_contact=False, activation_hours=2)
n("ControlCenter", "HQ-802", [], name_he='חמ"ל המועצה', hq_level="LOCAL", single_point_of_contact=True, activation_hours=1)
n("StateRecord", "STR-TRN202-001", [], attribute="accessible_seats_available", value="24", existence="PARTIAL", verification_standing="REPORTED",
  observed_at="2025-02-10T00:00:00Z", ingested_at="2025-02-11T00:00:00Z", description="מצב TRN-202")
n("StateRecord", "STR-SIT102-001", [], attribute="available_rooms", value="210", existence="EXISTS", verification_standing="VERIFIED",
  observed_at="2026-09-01T00:00:00Z", ingested_at="2026-09-01T06:00:00Z", description="מצב SIT-102")
n("Source", "SRC-001", [], name_he='תוכנית "שער הבית", מהדורה 1.3', source_type="PLAN", issuer="ORG-MTA", published_at="2019-03-01T00:00:00Z",
  locator="sharepoint://plans/shaar-habayit-v1.3.pdf", source_rank=1, content_hash="sha256:9f2c…a71e")
n("Source", "SRC-002", [], name_he='דוח תרגיל "אבן דרך 25"', source_type="EXERCISE_REPORT", issuer="ORG-EHD", published_at="2025-06-01T00:00:00Z",
  locator="sharepoint://exercises/even-derech-25.docx", source_rank=2, content_hash="sha256:41bd…0c93")
n("Source", "SRC-003", [], name_he="דוח ביקורת פנימית בדוי על מוכנות הקליטה, 2025", source_type="AUDIT_REPORT", issuer="ORG-MLG", published_at="2025-11-15T00:00:00Z",
  locator="sharepoint://audit/2025-reception.pdf", source_rank=1, content_hash="sha256:c07e…5d22")
n("Source", "SRC-004", [], name_he='חוזה רדום מלון "גלי ים" (מסמך)', source_type="PLAN", issuer="ORG-MTA", published_at="2023-05-01T00:00:00Z",
  locator="sharepoint://contracts/galei-yam-2023.pdf", source_rank=1, content_hash="sha256:77aa…e410")
n("Exercise", "EXR-2025-01", [], name_he='תרגיל "אבן דרך 25"', exercise_type="FIELD", held_at="2025-05-14T00:00:00Z", outside_authority=False,
  decision_makers_participated=False, findings_count=11, follow_up_tracked=False)
n("Evidence", "EV-001", [("SUPPORTS", "CL-001", {"weight": "MEDIUM"}), ("DERIVED_FROM", "SRC-002", {"locator": "עמ' 7"})], evidence_type="EXERCISE_RESULT",
  observed_at="2025-05-14T00:00:00Z", method="ספירת רכבים נגישים שהגיעו בפועל", test_conditions="תרגיל יום, בלי ירי, 3 יישובים", reliability="MEDIUM", freshness="MEDIUM",
  condition_match="LOW", relevance="HIGH", consistency="MEDIUM", independence="LOW", traceability="HIGH", coverage="PARTIAL", overall_confidence="LOW",
  verification_status="UNVERIFIED", content_hash="sha256:41bd…0c93", reverify_by="2026-05-14T00:00:00Z")
n("Evidence", "EV-002", [("SUPPORTS", "CL-002", {"weight": "HIGH"}), ("DERIVED_FROM", "SRC-004", {"locator": "נספח א"})], evidence_type="DOCUMENT",
  observed_at="2023-05-01T00:00:00Z", method="חוזה חתום", test_conditions="", reliability="HIGH", freshness="MEDIUM", condition_match="MEDIUM", relevance="HIGH",
  consistency="HIGH", independence="HIGH", traceability="HIGH", coverage="PARTIAL", overall_confidence="MEDIUM", verification_status="VERIFIED",
  content_hash="sha256:77aa…e410", reverify_by="2027-05-01T00:00:00Z")
n("Evidence", "EV-003", [("CONTRADICTS", "CL-002", {"weight": "MEDIUM"}), ("DERIVED_FROM", "SRC-003", {"locator": "פרק 3.2"})], evidence_type="INSPECTION",
  observed_at="2025-10-02T00:00:00Z", method="ביקורת באתר", test_conditions="", reliability="HIGH", freshness="HIGH", condition_match="HIGH", relevance="HIGH",
  consistency="LOW", independence="HIGH", traceability="HIGH", coverage="PARTIAL", overall_confidence="MEDIUM", verification_status="VERIFIED",
  content_hash="sha256:c07e…5d22", reverify_by="2026-10-02T00:00:00Z")
n("Claim", "CL-001", [("ABOUT", "RR-01")], claim_type="READINESS", statement="המועצה מסוגלת להסיע 24 מפונים נגישים בו-זמנית תוך 6 שעות", claim_state="UNCERTAIN", period="2025")
n("Claim", "CL-002", [("ABOUT", "RR-02")], claim_type="READINESS", statement='מלון "גלי ים" זמין ל-650 מפונים תוך 12 שעות', claim_state="CONFLICTING", period="2025–2026")
n("ReadinessAssessment", "RA-001", [], assessed_at="2026-09-15T00:00:00Z", comparison_result="GAP", readiness_level="DECLARED", dimensions="קיבולת, זמן, תנאי לחימה",
  readiness_margin=-0.5, requirement_version="1.0", description="הערכת RR-01")
n("Gap", "GAP-001", [], gap_kind="READINESS", gap_type="CAPACITY_SHORTFALL", magnitude="24 מקומות נגישים מול 49 נדרשים", severity="CRITICAL", gap_status="IDENTIFIED",
  description="פער בהסעה נגישה (RR-01, TSK-04)")
n("Gap", "GAP-002", [], gap_kind="READINESS", gap_type="MISSING", magnitude='אין תוכנית ל-31,000 תושבי 2–7 ק"מ', severity="CRITICAL", gap_status="DECIDED",
  description="חלל תכנוני בטווח השני (MIS-EVAC-REG-02)")
n("Gap", "GAP-003", [], gap_kind="EVIDENCE", gap_type="STALE", magnitude="הראיה האחרונה על הסעות נגישות מ-2025, בלי תנאי לחימה", severity="HIGH", gap_status="IDENTIFIED")
n("WeakSignal", "SIG-001", [("OBSERVED_ON", "SIT-102"), ("SIGNALS", "RSK-01")], indicator='שיעור החדרים הפנויים במלון "גלי ים"', baseline="60%", current_value="32%", window_days=30)
n("WeakSignal", "SIG-002", [("OBSERVED_ON", "WFP-501")], indicator="עובדי מועצה שהשלימו הכשרת חירום", baseline="45", current_value="38", window_days=180)
n("EarlyWarning", "EW-01", [], level="WARNING", raised_at="2026-10-01T09:00:00Z", decision_recorded=False, description="התרעה על RSK-01")
n("Risk", "RSK-01", [], statement="חוסר זמינות מלונות ישבש שיבוץ בתוך 24 שעות", mission_exposure="MIS-EVAC-NAT-01 / TSK-05", impact="HIGH", likelihood_basis="HISTORICAL_DATA",
  trend="RISING", risk_status="OPEN")
n("FailureChain", "FC-01", [], links="AGR-401 פג → TRN-202 לא מופעל → TSK-04 נכשל → POP-ELDERLY-01 לא מפונה", breakable_at="חידוש AGR-401 או הסכם חלופי")
n("Assumption", "ASM-01", [], statement="מלונות פנויים יימצאו תוך 24 שעות מהוראת פינוי", basis="תוכנית שער הבית, סעיף 5", assumption_status="OPEN", criticality="CRITICAL")
n("SimulationScenario", "SCN-01", [], delta="40% מתפנים עצמאית, הציר הראשי חסום", parameters="SCR-B; RTE-301=UNSAFE; self=40%", outcome="DEGRADED", result_basis="SIMULATED")
n("BreakingPoint", "BP-01", [], parameter="מפונים ביום הראשון", value=14500, unit="PERSONS", basis="SIMULATED")
n("ChallengeRecord", "CHL-01", [], dissent="ההנחה שהציר החלופי פתוח לא נבדקה מול הצבא", response="", challenge_status="OPEN")
n("Recommendation", "REC-001", [], intervention_type="SUBSTITUTE", recommended_action="חידוש הסכם ההסעות הנגישות והגדלתו ל-50 מקומות", alternatives="הסכם עם ארגון הצלה בדוי; רכבי צבא",
  expected_effect="סגירת GAP-001", urgency="HIGH", feasibility="HIGH", reversibility="HIGH", estimated_cost_nis=380000, residual_risk="זמינות נהגים בזמן לחימה",
  verification_method="תרגיל הפעלה עם 50 מקומות נגישים", recommendation_status="RECOMMENDED")
n("Decision", "DEC-001", [], decision_type="RECOMMENDATION_RESPONSE", decision_option="APPROVE", decided_at="2026-10-05T00:00:00Z", timing="IN_ADVANCE",
  rationale="פער קריטי באוכלוסייה רגישה; התקציב יגיע ממשרד השלטון המקומי", area_and_destination="")
n("Authorization", "AUT-001", [], granted_at="2026-10-06T00:00:00Z", ratification_required=True)
n("CorrectiveAction", "CA-001", [], action="חתימה על הסכם הסעות נגישות חדש (50 מקומות)", due_date="2026-12-31T00:00:00Z", resources="380,000 ₪",
  closure_test="הסכם חתום ותרגיל הפעלה מוצלח", action_status="IN_PROGRESS")
n("EvidenceRequest", "ER-01", [("REQUESTS", "RR-01"), ("ADDRESSED_TO", "ROL-GDR-01")], question="כמה רכבים נגישים יכולים להגיע לנחל אלה תוך 6 שעות בתנאי ירי?",
  due_date="2026-10-20T00:00:00Z", request_status="OPEN", trigger="GAP-003", consequence_if_unanswered="אי אפשר לאשר את TSK-04 בתרחיש ב", decisive_test="הפעלת פתע של 10 רכבים",
  origin="C11")
n("Verification", "VER-001", [], verification_type="PERFORMANCE", outcome="PARTIALLY_EFFECTIVE", verified_at="2025-06-01T00:00:00Z")
n("AfterActionReview", "AAR-01", [], review_type="INTERNAL_DEBRIEF", published_at="2025-06-01T00:00:00Z", repeat_findings_count=4, description='תחקיר תרגיל "אבן דרך 25"')
n("Lesson", "LSN-001", [], statement="הסכם הסעות נגישות שאינו מתורגל אינו ראיה למוכנות", learning_level=2, approved_by="ROL-MRF-01")
n("Procedure", "PRC-001", [], name_he="נוהל שיבוץ מפונים ברשות קולטת", procedure_type="SOP", issued_at="2018-02-01T00:00:00Z", review_due="2023-02-01T00:00:00Z", version="2.0")
n("Finding", "FND-NAT01-01", [], finding_type="NOT_EXECUTABLE_PAPER_PLAN", severity="CRITICAL", gate_rule="R7_AUTHORIZATION_STATUS", layer=1, detected_by="C1",
  finding_standing="CONFIRMED", detected_at="2026-09-10T00:00:00Z", description="אישור התוכנית הארצית פג ב-2016")

EXTRA = {
    "COM-9002": [("HAS_GROUP", g) for g in ["POP-ELDERLY-01", "POP-DISABILITY-01", "POP-MEDICAL-01", "POP-CHILDREN-01", "POP-SELF-01"]],
    "SIT-101": [("LOCATED_IN", "ORG-HTK"), ("ASSIGNED_TO", "COM-9002", {"capacity_reserved": 400})],
    "SIT-102": [("LOCATED_IN", "ORG-HTK"), ("UNDER_AGREEMENT", "AGR-402"), ("ASSIGNED_TO", "COM-9001", {"capacity_reserved": 650})],
    "SIT-103": [("LOCATED_IN", "ORG-HTK")],
    "TRN-201": [("OPERATED_BY", "ORG-GDR")],
    "TRN-202": [("OPERATED_BY", "ORG-GDR"), ("UNDER_AGREEMENT", "AGR-401"), ("DEPENDS_ON", "AGR-401", {"dependency_type": "CONTRACTUAL", "activation_condition": "הסכם בתוקף", "time_to_impact_hours": 8, "backup_exists": False})],
    "ORG-GDR": [("PARTY_TO", "AGR-401", {"role_in_agreement": "ספק"})],
    "ORG-EHD": [("PARTY_TO", "AGR-403", {"role_in_agreement": "רשות מפנה"})],
    "ORG-HTK": [("PARTY_TO", "AGR-403", {"role_in_agreement": "רשות קולטת"})],
    "RTE-301": [("FROM", "COM-9002")], "RTE-302": [("FROM", "COM-9002")],
    "SYS-EHD-REG": [("OPERATED_BY", "ORG-EHD")],
    "PSN-9002-2026-10-10": [("OF_COMMUNITY", "COM-9002"), ("FROM_SYSTEM", "SYS-EHD-REG")],
    "SRV-EDU-01": [("SERVES", "POP-CHILDREN-01")], "SRV-WEL-01": [("SERVES", "POP-ELDERLY-01")],
    "CHN-702": [("SERVES", "COM-9002"), ("DEPENDS_ON", "HQ-802", {"dependency_type": "ORGANIZATIONAL", "activation_condition": "חמ\"ל פעיל", "time_to_impact_hours": 1, "backup_exists": False})],
    "CHN-701": [("SERVES", "COM-9002")],
    "STR-TRN202-001": [("DESCRIBES", "TRN-202"), ("ANCHORED_TO", "RR-01")],
    "STR-SIT102-001": [("DESCRIBES", "SIT-102"), ("ANCHORED_TO", "RR-02")],
    "PLAN": [],
    "APR-NAT01-01": [("SIGNED_BY", "ROL-MTA-01")], "APR-REG01-01": [("SIGNED_BY", "ROL-MTA-02")],
    "RA-001": [("ASSESSES", "RR-01"), ("USED_EVIDENCE", "EV-001"), ("REVEALS", "GAP-001")],
    "GAP-001": [("AFFECTS", "TSK-04"), ("PART_OF_CHAIN", "FC-01", {"position": 2})],
    "GAP-002": [("AFFECTS", "MIS-EVAC-REG-02")],
    "RSK-01": [("AFFECTS", "TSK-05")],
    "EW-01": [("ESCALATES_TO", "ROL-HTK-01")],
    "REC-001": [("ADDRESSES", "GAP-001")],
    "DEC-001": [("RESPONDS_WITH", "REC-001"), ("DECIDED_BY", "ROL-EHD-01"), ("AUTHORIZED_BY", "AUT-001"), ("APPLIES_TO", "COM-9002")],
    "CA-001": [("IMPLEMENTS", "DEC-001"), ("ADDRESSES", "GAP-001"), ("OWNED_BY", "ROL-EHD-02")],
    "VER-001": [("VERIFIES", "GAP-001"), ("VERIFIED_BY", "ROL-MRF-01")],
    "FND-NAT01-01": [("INVOLVES", "EV-003", {"role": "CONTEXT"})],
}
for nd in W:
    for r in EXTRA.get(nd["id"], []):
        d = {"type": r[0], "to": r[1]}
        if len(r) > 2:
            d["props"] = r[2]
        nd["rels"].append(d)

json.dump({"note": "עולם בדוי לדוגמאות. כל השמות, המקומות, המספרים והמסמכים מומצאים.", "nodes": W},
          open("world.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(W))
