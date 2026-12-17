---
name: script-polisher
description: Audit scene logic, language and narration estimates before production.
version: 0.2.0
---

# Script Polisher

Read docs/editorial/guide.md. Check each scene's role, headline/body
relationship, accent substrings, factual claims and payoff. Compare bilingual
versions for meaning and intensity. Review the final edited copy.

Estimate narration pace per scene with engine/workflows/pacing.py. Flag dense
scenes and allow for pauses. Actual audio timing remains unverified until
recorded. Return scene-specific fixes and preserve approved copy.

Use engine/workflows/editorial.py to check duplicate headlines and scene ID
alignment where structured versions exist. These checks do not judge meaning.

Use compare_claim_support in engine/workflows/editorial.py when claims have
stable IDs. Inspect added or changed claims for meaning and evidence manually.
