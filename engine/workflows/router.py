"""Plan the smallest suitable workflow. Execution remains with Hermes."""
from dataclasses import dataclass

MODES = ("quick", "radar", "plan", "full", "audit", "remix")


@dataclass(frozen=True)
class RouteRequest:
    mode: str
    research: bool = False
    deliverable: str = "text"
    explicit_canva: bool = False
    intent: str = "hook"


def route(request: RouteRequest) -> dict:
    if request.mode not in MODES:
        raise ValueError(f"Unknown mode: {request.mode}")
    if request.intent not in ("hook", "script", "cta", "edit"):
        raise ValueError("Unknown quick intent")
    if request.deliverable not in ("text", "carousel", "video", "canva"):
        raise ValueError("Unknown deliverable")
    if request.deliverable == "canva" and not request.explicit_canva:
        raise ValueError("Canva requires an explicit user request")

    stages = ["audience-brief"]
    if request.mode == "radar" or request.research:
        stages += ["trend-research", "evidence-review"]
    if request.mode == "radar":
        stages += ["editorial-audit"]
    elif request.mode == "audit":
        stages += ["performance-audit", "editorial-audit"]
    elif request.mode == "plan":
        stages += ["content-strategy", "content-calendar", "editorial-audit"]
    elif request.mode == "quick":
        skill = {"hook": "hook-lab", "script": "script-studio",
                 "cta": "cta-lab", "edit": "script-polisher"}[request.intent]
        stages += [skill, "human-editor", "editorial-audit"]
    elif request.mode == "remix":
        stages += ["platform-adapter", "human-editor", "editorial-audit"]
    else:
        stages += ["content-strategy", "hook-lab", "script-studio",
                   "cta-lab", "platform-adapter", "script-polisher", "editorial-audit"]

    if request.mode in ("full", "remix"):
        if request.deliverable == "video":
            stages += ["visual-director", "motion-designer", "video-backend-router", "hyperframes-production",
                       "render-auditor", "publishing-readiness"]
        elif request.deliverable == "carousel":
            stages += ["visual-director", "carousel-designer", "publishing-readiness"]
        elif request.deliverable == "canva":
            stages += ["visual-director", "canva-production", "publishing-readiness"]
    elif request.deliverable != "text":
        raise ValueError("Asset production requires full or remix mode")

    return {"mode": request.mode, "stages": stages,
            "backend": "hyperframes" if request.deliverable == "video" else
                       "canva" if request.deliverable == "canva" else None,
            "execution": "planned"}
