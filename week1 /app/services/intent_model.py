from __future__ import annotations

import json
from pathlib import Path

from app.config import settings


class IntentModel:
    """Loads a versioned serialized artifact (syllabus packaging path)."""

    def __init__(self, artifacts_dir: Path, model_version: str) -> None:
        self.model_version = model_version
        self.artifact_path = artifacts_dir / f"{model_version}.json"
        self.meta_path = artifacts_dir / f"{model_version}.meta.json"
        if not self.artifact_path.exists():
            raise FileNotFoundError(
                f"Missing {self.artifact_path}. Run: python -m app.packaging.train_and_serialize"
            )
        self.payload = json.loads(self.artifact_path.read_text(encoding="utf-8"))
        self.meta = (
            json.loads(self.meta_path.read_text(encoding="utf-8")) if self.meta_path.exists() else {}
        )
        self.rules: dict[str, list[str]] = self.payload["rules"]

    def predict(self, text: str) -> dict:
        lowered = text.lower()
        scores = {
            label: sum(1 for kw in kws if kw in lowered) for label, kws in self.rules.items()
        }
        best = max(scores, key=scores.get)
        confidence = scores[best] / max(sum(scores.values()), 1)
        return {
            "label": best if scores[best] > 0 else "general",
            "confidence": round(confidence, 3),
            "scores": scores,
            "model_version": self.model_version,
            "artifact_sha256": self.meta.get("sha256", "")[:16],
        }


def load_default_model() -> IntentModel:
    return IntentModel(Path(settings.artifacts_dir), settings.model_version)
