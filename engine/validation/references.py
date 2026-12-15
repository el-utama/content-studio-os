"""Validate cross-artifact references when a full evidence set is supplied."""


def evidence_reference_errors(script: dict, evidence: list[dict]) -> list[str]:
    errors = []
    ids = set()
    for item in evidence:
        if item["project_id"] != script["project_id"]:
            errors.append(f"Evidence {item['id']} belongs to another project")
        if item["id"] in ids:
            errors.append(f"Duplicate evidence ID: {item['id']}")
        ids.add(item["id"])
    for claim in script["claim_evidence_map"]:
        for key in claim["evidence_ids"]:
            if key not in ids:
                errors.append(f"Unknown evidence ID: {key}")
    return errors
