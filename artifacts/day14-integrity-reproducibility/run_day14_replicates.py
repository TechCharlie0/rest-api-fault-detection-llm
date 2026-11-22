import json
import os
import time
from dataclasses import replace
from pathlib import Path

from agenticapi.config import Settings
from agenticapi.evaluation.runner import load_experiment_config, run_experiment

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "artifacts/day14-integrity-reproducibility"
os.environ.update(
    {
        "AGENTICAPI_LLM_PROVIDER": "ollama",
        "AGENTICAPI_LLM_BASE_URL": "http://127.0.0.1:11434",
        "AGENTICAPI_LLM_MODEL": "qwen2.5:1.5b",
        "AGENTICAPI_LLM_API_KEY": "",
        "AGENTICAPI_LLM_TEMPERATURE": "0",
        "AGENTICAPI_LLM_TIMEOUT_SECONDS": "60",
        "AGENTICAPI_LLM_NUM_PREDICT": "256",
        "AGENTICAPI_LLM_NUM_CTX": "2048",
    }
)

CONFIGS = [
    (
        "artifacts/day12-corrected-evaluation-design/day12_corrected_deterministic_shop_v2.json",
        "day14-replicate-shop-v2",
    ),
    (
        "artifacts/day13-corrected-execution/day13_deterministic_deskops.json",
        "day14-replicate-deskops",
    ),
]

base_settings = Settings.from_env()
results = []
for config_rel, label in CONFIGS:
    config = load_experiment_config(ROOT / config_rel)
    settings = replace(base_settings, artifacts_dir=OUT / "runs" / label)
    started = time.monotonic()
    entry = {
        "config": config_rel,
        "label": label,
        "output_root": str(settings.artifacts_dir),
        "status": "running",
        "run_dir": "",
        "error": "",
        "duration_seconds": 0.0,
    }
    try:
        summary = run_experiment(settings, config, label=label)
        entry["run_dir"] = summary["run_dir"]
        entry["status"] = "completed"
    except Exception as exc:
        entry["status"] = "failed"
        entry["error"] = repr(exc)
    entry["duration_seconds"] = round(time.monotonic() - started, 3)
    results.append(entry)
    (OUT / "day14_replication_log.json").write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
print(json.dumps({"runs": len(results), "statuses": [item["status"] for item in results]}, sort_keys=True))
