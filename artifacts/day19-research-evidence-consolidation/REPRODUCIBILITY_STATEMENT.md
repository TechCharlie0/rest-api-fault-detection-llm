# Reproducibility Statement — Draft

The repository preserves configs, run manifests, summaries, and verification artifacts for the completed deterministic runs. Day14 confirmed 12/12 semantic reproducibility after excluding artifact directory fields and timing-only fields.

The corrected LLM matrix is not reproducible end-to-end in this environment because local Ollama requests timed out after 180 seconds and the run was aborted. Partial outputs were preserved and must not be treated as a completed matrix.

Day18 changed GT completeness handling after the Day13–Day17 evidence was generated. Historical outputs were deliberately not regenerated; future re-execution under the Day18 code should be labeled as a new run, not as a replacement for historical evidence.

Exact environment details, seeds, and config files are recorded in the Day12 manifest and Day13 run artifacts. No package installation or paid external service was used during corrected execution.
