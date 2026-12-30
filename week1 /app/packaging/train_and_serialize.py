"""
Simulate the notebook → serialized artifact step.

Treat this as the cleaned-up end of a training notebook.
Output is a versioned intent classifier (traditional ML thread) plus metadata
that the FastAPI service loads.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ARTIFACT_DIR = Path(__file__).resolve().parents[2] / "artifacts"
MODEL_VERSION = "model_v1"


# Tiny keyword model — stands in for a joblib/sklearn checkpoint in 30 minutes
TRAINING_RULES = {
    "hr": ["pto", "leave", "parental", "benefits", "payroll"],
    "engineering": ["gpu", "cooling", "rack", "latency", "inference", "docker"],
    "security": ["access", "token", "rbac", "injection", "audit", "confidential"],
}


def serialize() -> Path:
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "model_version": MODEL_VERSION,
        "model_type": "keyword_intent_classifier",
        "framework": "json-artifact",  # classroom stand-in for joblib/torch checkpoint
        "created_at": datetime.now(timezone.utc).isoformat(),
        "classes": sorted(TRAINING_RULES.keys()),
        "rules": TRAINING_RULES,
    }
    model_path = ARTIFACT_DIR / f"{MODEL_VERSION}.json"
    raw = json.dumps(payload, indent=2, sort_keys=True)
    model_path.write_text(raw, encoding="utf-8")
    digest = hashlib.sha256(raw.encode()).hexdigest()

    meta = {
        "model_version": MODEL_VERSION,
        "artifact_path": str(model_path.name),
        "sha256": digest,
        "packaging_path": [
            "1. train/export in notebook-style script",
            "2. write versioned serialized artifact + sha256",
            "3. API loads artifact by version (not ad-hoc weights in route code)",
            "4. container image copies artifacts/ for deploy",
        ],
    }
    meta_path = ARTIFACT_DIR / f"{MODEL_VERSION}.meta.json"
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"wrote {model_path}")
    print(f"wrote {meta_path}")
    print(f"sha256={digest[:16]}...")
    return model_path


if __name__ == "__main__":
    serialize()
