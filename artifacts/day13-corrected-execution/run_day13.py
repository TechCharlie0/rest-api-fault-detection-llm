import json
import os
import time
from dataclasses import replace
from pathlib import Path

from agenticapi.config import Settings
from agenticapi.evaluation.runner import load_experiment_config, run_experiment

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "artifacts/day13-corrected-execution"
os.environ.update(
    {
        "AGENTICAPI_LLM_PROVIDER": "ollama",
        "AGENTICAPI_LLM_BASE_URL": "http://127.0.0.1:11434",
        "AGENTICAPI_LLM_MODEL": "qwen2.5:1.5b",
        "AGENTICAPI_LLM_API_KEY": "",
        "AGENTICAPI_LLM_TEMPERATURE": "0",
        "AGENTICAPI_LLM_TIMEOUT_SECONDS": "180",
        "AGENTICAPI_LLM_NUM_PREDICT": "512",
        "AGENTICAPI_LLM_NUM_CTX": "4096",
    }
)

CONFIGS = [
    "artifacts/day12-corrected-evaluation-design/day12_corrected_deterministic_shop_v2.json",
    "artifacts/day12-corrected-evaluation-design/day12_corrected_shop_v2.json",
    "artifacts/day12-corrected-evaluation-design/day12_corrected_deskops.json",
]

base_settings = Settings.from_env()
log_path = OUT / "day13_runner_log.json"
log = []

for rel in CONFIGS:
    config = load_experiment_config(ROOT / rel)
    label = Path(rel).stem
    settings = replace(base_settings, artifacts_dir=OUT / "runs" / label)
    started = time.monotonic()
    entry = {
        "config": rel,
        "label": label,
        "provider": "ollama",
        "model": "qwen2.5:1.5b",
        "base_url": "http://127.0.0.1:11434",
        "paid_api": False,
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
    log.append(entry)
    log_path.write_text(json.dumps(log, indent=2, sort_keys=True) + "\n")

print(json.dumps({"runs": len(log), "statuses": [item["status"] for item in log]}, sort_keys=True))
