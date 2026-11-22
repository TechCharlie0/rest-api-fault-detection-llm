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
        "AGENTICAPI_LLM_TIMEOUT_SECONDS": "60",
        "AGENTICAPI_LLM_NUM_PREDICT": "256",
        "AGENTICAPI_LLM_NUM_CTX": "2048",
    }
)

config_path = OUT / "day13_deterministic_deskops.json"
config = load_experiment_config(config_path)
base_settings = Settings.from_env()
settings = replace(base_settings, artifacts_dir=OUT / "runs" / config.name)
started = time.monotonic()
entry = {
    "config": str(config_path.relative_to(ROOT)),
    "label": config.name,
    "provider": "ollama",
    "model": "qwen2.5:1.5b",
    "paid_api": False,
    "output_root": str(settings.artifacts_dir),
    "status": "running",
    "run_dir": "",
    "error": "",
    "duration_seconds": 0.0,
}
try:
    summary = run_experiment(settings, config, label=config.name)
    entry["run_dir"] = summary["run_dir"]
    entry["status"] = "completed"
except Exception as exc:
    entry["status"] = "failed"
    entry["error"] = repr(exc)
entry["duration_seconds"] = round(time.monotonic() - started, 3)
(OUT / "day13_deterministic_deskops_run.json").write_text(json.dumps(entry, indent=2, sort_keys=True) + "\n")
print(json.dumps(entry, sort_keys=True))
