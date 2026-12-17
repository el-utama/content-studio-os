"""Deterministic editorial checks. Human review remains necessary."""
import re


def duplicate_headlines(scenes: list[dict]) -> list[str]:
    seen, duplicates = set(), []
    for scene in scenes:
        normalized = " ".join(re.findall(r"\w+", scene["headline"].casefold()))
        if normalized and normalized in seen:
            duplicates.append(scene["id"])
        seen.add(normalized)
    return duplicates


def compare_scene_ids(versions: dict[str, list[dict]]) -> dict:
    """Check alignment of bilingual versions without judging translation quality."""
    if not versions:
        return {"aligned": True, "mismatched": []}
    first = next(iter(versions.values()))
    expected = [s["id"] for s in first]
    mismatched = [language for language, scenes in versions.items()
                  if [s["id"] for s in scenes] != expected]
    return {"aligned": not mismatched, "mismatched": mismatched}


def compare_claim_support(before: list[dict], after: list[dict]) -> dict:
    """Compare stable claim IDs and evidence links across revisions."""
    def index(claims):
        return {c["id"]: (frozenset(c.get("evidence_ids", [])), c.get("unverified", True))
                for c in claims}
    old, new = index(before), index(after)
    return {"removed": sorted(old.keys() - new.keys()),
            "added": sorted(new.keys() - old.keys()),
            "changed_support": sorted(k for k in old.keys() & new.keys() if old[k] != new[k])}
