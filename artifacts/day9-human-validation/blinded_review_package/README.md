# Blinded Review Package

Files in this directory are safe to give to reviewers:

- `api_a_openapi.json` — blinded OpenAPI contract for rows where `api_fixture` is `API-A`.
- `api_b_openapi.json` — blinded OpenAPI contract for rows where `api_fixture` is `API-B`.
- `blinded_sample.csv` — stable sample IDs and evidence, with hidden provenance, automated predictions and source paths removed.
- `reviewer1_template.csv` — blank annotation sheet for reviewer 1.
- `reviewer2_template.csv` — blank annotation sheet for reviewer 2.
- `adjudication_template.csv` — blank adjudication sheet for the third reviewer, used only after independent annotations are returned.
- `annotation_guidelines.md` — label definitions and decision rules.
- `reviewer_instructions.md` — completion and return procedure.

For each row, consult only the matching contract: `API-A` -> `api_a_openapi.json`,
`API-B` -> `api_b_openapi.json`. Use it to judge operation/input validity, assertion
correctness, expected-result correctness and the observed run comparison.

Use only files in this package. Do not add external reports, mappings, logs or result files.
Reviewers must complete their assigned template independently.
