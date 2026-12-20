from typing import List, Dict
from schemas import FacilityNoteExtraction

# Starter rule thresholds (verify against current WBDG UFC 3-600-01 & NFPA 101 editions)
RULES = {
    "Business": {
        "travel_distance_sprinklered_ft": 300,
        "travel_distance_unsprinklered_ft": 200,
        "dead_end_sprinklered_ft": 50,
        "dead_end_unsprinklered_ft": 20,
        "reference": "UFC 3-600-01 (modifies/references NFPA 101 Business Occupancy)",
    },
    "Storage": {
        "travel_distance_sprinklered_ft": 400,
        "travel_distance_unsprinklered_ft": 200,
        "dead_end_sprinklered_ft": 100,
        "dead_end_unsprinklered_ft": 50,
        "reference": "UFC 3-600-01 / NFPA 101 Storage Occupancy (Ordinary Hazard baseline)",
    },
}

def evaluate_compliance(data: FacilityNoteExtraction) -> List[Dict]:
    findings = []

    occ = data.occupancy_type.value
    if not occ or occ not in RULES:
        return [{
            "check": "Occupancy Classification",
            "status": "REQUIRES_HUMAN_REVIEW",
            "detail": f"Occupancy '{occ}' is missing or not in the active ruleset. Verify manually.",
            "quote": data.occupancy_type.source_quote or "None provided",
            "reference": "UFC 3-600-01 / NFPA 101",
        }]

    if data.sprinklered is None:
        return [{
            "check": "Sprinkler Status",
            "status": "REQUIRES_HUMAN_REVIEW",
            "detail": "Sprinkler protection status was not explicitly stated. Cannot select UFC/NFPA threshold.",
            "quote": data.sprinkler_quote or "None provided",
            "reference": RULES[occ]["reference"],
        }]

    rule = RULES[occ]
    suffix = "sprinklered" if data.sprinklered else "unsprinklered"

    # 1. Travel Distance Check
    limit_td = rule[f"travel_distance_{suffix}_ft"]
    if data.max_travel_distance_ft is None:
        findings.append({
            "check": "Max Egress Travel Distance",
            "status": "REQUIRES_HUMAN_REVIEW",
            "detail": "Travel distance not stated in project note.",
            "quote": "None provided",
            "reference": rule["reference"],
        })
    elif data.max_travel_distance_ft <= limit_td:
        findings.append({
            "check": "Max Egress Travel Distance",
            "status": "PASS (DRAFT)",
            "detail": f"{data.max_travel_distance_ft} ft is within the {limit_td} ft {suffix} limit.",
            "quote": data.travel_distance_quote,
            "reference": rule["reference"],
        })
    else:
        findings.append({
            "check": "Max Egress Travel Distance",
            "status": "FLAG — NON-COMPLIANT",
            "detail": f"{data.max_travel_distance_ft} ft exceeds the {limit_td} ft {suffix} limit.",
            "quote": data.travel_distance_quote,
            "reference": rule["reference"],
        })

    # 2. Dead-End Corridor Check
    limit_de = rule[f"dead_end_{suffix}_ft"]
    if data.dead_end_corridor_ft is None:
        findings.append({
            "check": "Dead-End Corridor Length",
            "status": "REQUIRES_HUMAN_REVIEW",
            "detail": "Dead-end corridor length not stated in project note.",
            "quote": "None provided",
            "reference": rule["reference"],
        })
    elif data.dead_end_corridor_ft <= limit_de:
        findings.append({
            "check": "Dead-End Corridor Length",
            "status": "PASS (DRAFT)",
            "detail": f"{data.dead_end_corridor_ft} ft is within the {limit_de} ft {suffix} limit.",
            "quote": data.corridor_quote,
            "reference": rule["reference"],
        })
    else:
        findings.append({
            "check": "Dead-End Corridor Length",
            "status": "FLAG — NON-COMPLIANT",
            "detail": f"{data.dead_end_corridor_ft} ft exceeds the {limit_de} ft {suffix} limit.",
            "quote": data.corridor_quote,
            "reference": rule["reference"],
        })

    return findings
