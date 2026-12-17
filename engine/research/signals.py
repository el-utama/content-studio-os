"""Conservative evidence grouping for publicly observed signals."""
from datetime import date, datetime
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit


def canonical_url(url: str) -> str:
    parsed = urlsplit(url)
    if parsed.scheme not in ("https", "http") or not parsed.netloc:
        raise ValueError("Expected a public HTTP(S) URL")
    query = [(k, v) for k, v in parse_qsl(parsed.query, keep_blank_values=True)
             if not k.lower().startswith("utm_") and k.lower() not in ("fbclid", "gclid")]
    return urlunsplit((parsed.scheme.lower(), parsed.netloc.lower(), parsed.path.rstrip("/"),
                       urlencode(sorted(query)), ""))


def assess_signals(records: list[dict], start: date, end: date, region: str) -> dict:
    """Group observations; source_family is supplied by the researcher."""
    if start > end:
        raise ValueError("Research window is reversed")
    accepted, excluded, seen = [], [], set()
    seen_ids = set()
    for item in records:
        try:
            url = canonical_url(item["url"])
            published = date.fromisoformat(item["published_at"][:10])
            checked = datetime.fromisoformat(item["checked_at"].replace("Z", "+00:00"))
            if checked.tzinfo is None:
                raise ValueError("checked_at needs a timezone")
            if not item.get("id") or not item.get("platform"):
                raise ValueError("Missing evidence ID or platform")
            family = item["source_family"]
            if not family or not item.get("observation"):
                raise ValueError("Missing source family or observation")
            if not start <= published <= end:
                raise ValueError("Outside requested window")
            if item.get("region") != region:
                raise ValueError("Region mismatch or unknown")
            if item.get("source_type") not in ("organic", "paid", "external"):
                raise ValueError("Unknown source type")
            if item["id"] in seen_ids:
                raise ValueError("Duplicate evidence ID")
            key = (url, item.get("platform"))
            if key in seen:
                raise ValueError("Duplicate URL")
            seen.add(key)
            seen_ids.add(item["id"])
            accepted.append({**item, "canonical_url": url})
        except (KeyError, TypeError, ValueError) as exc:
            excluded.append({"id": item.get("id"), "reason": str(exc)})
    # Separate paid and external signals from organic platform observations.
    groups = {}
    for item in accepted:
        key = (item.get("platform"), item["source_type"], item.get("signal_key") or item["id"])
        groups.setdefault(key, []).append(item)
    summaries = []
    for (platform, source_type, signal_key), items in groups.items():
        families = {x["source_family"] for x in items}
        summaries.append({"platform": platform, "source_type": source_type, "signal_key": signal_key,
                          "evidence_ids": [x["id"] for x in items],
                          "independent_families": len(families),
                          "strength": "corroborated" if len(families) >= 2 else "limited",
                          "note": "Corroboration does not establish growth or virality."})
    return {"accepted": accepted, "excluded": excluded, "groups": summaries}
