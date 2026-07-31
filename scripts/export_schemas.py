"""Export the benchmark's record contracts as JSON Schema.

The pydantic models in the code repository (canyonbench.trace.schemas) are the source
of truth; this writes one JSON Schema per record type into schemas/ so the files here
can be validated without installing the package.

Usage (with canyonbench installed):
    python scripts/export_schemas.py
"""

from __future__ import annotations

import json
from pathlib import Path

from canyonbench.trace.schemas import (
    AuditRecord,
    CameraSpec,
    CaveAblationRecord,
    CaveDecision,
    CaveFrontierPoint,
    CaveThresholds,
    GateResult,
    InterventionRecord,
    PreregistrationConfig,
    PrivateTestEscrowManifest,
    ProjectConfig,
    PublicReleaseManifest,
    QualityCalibration,
    SiteSpec,
    SourceManifest,
    TracePrediction,
    TraceResponse,
    TraceRunConfig,
    ViewManifest,
)
from pydantic import BaseModel

MODELS: dict[str, type[BaseModel]] = {
    "audit-record": AuditRecord,
    "camera": CameraSpec,
    "cave-ablation": CaveAblationRecord,
    "cave-decision": CaveDecision,
    "cave-frontier-point": CaveFrontierPoint,
    "cave-thresholds": CaveThresholds,
    "gate-result": GateResult,
    "intervention": InterventionRecord,
    "preregistration": PreregistrationConfig,
    "private-test-escrow": PrivateTestEscrowManifest,
    "project-config": ProjectConfig,
    "public-release": PublicReleaseManifest,
    "quality-calibration": QualityCalibration,
    "site": SiteSpec,
    "source-manifest": SourceManifest,
    "prediction": TracePrediction,
    "response": TraceResponse,
    "run-config": TraceRunConfig,
    "view": ViewManifest,
}


def main() -> None:
    root = Path(__file__).resolve().parents[1] / "schemas"
    root.mkdir(parents=True, exist_ok=True)
    for name, model in MODELS.items():
        schema = model.model_json_schema()
        (root / f"{name}.schema.json").write_text(
            json.dumps(schema, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )


if __name__ == "__main__":
    main()
