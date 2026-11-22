# Reviewer Instructions

You will receive `blinded_sample.csv`, `api_a_openapi.json`, `api_b_openapi.json`,
`reviewer1_template.csv` (or `reviewer2_template.csv`), and `annotation_guidelines.md` in the
blinded review package.

1. Read `annotation_guidelines.md` before annotating.
2. For each row, find the `api_fixture` value. If it is `API-A`, consult `api_a_openapi.json`;
   if it is `API-B`, consult `api_b_openapi.json`. Use the matching contract for operation/input
   validity, assertion correctness, expected-result correctness and the observed run comparison.
3. Open your assigned template and enter your reviewer identifier in `reviewer_id`.
   Do not use a real name if your study protocol uses coded reviewer IDs.
4. Keep every `sample_id` exactly as provided. Do not add, remove or reorder rows.
5. Complete every judgment column using only the permitted values from the guide.
   Leave a cell blank only if you could not inspect the row at all.
6. Use `comments_evidence` for the concrete status code, assertion, request field or contract
   excerpt supporting your judgment.
7. Set `confidence` to `HIGH`, `MEDIUM` or `LOW`.
8. Use only files in the package. Do not consult external files, mappings, logs, metrics or
   reports while annotating.
9. Return only your completed template. Do not edit `blinded_sample.csv`.

Missing rows or unknown label values will be reported as missing/invalid by the analysis script
and excluded from agreement denominators rather than silently treated as agreement.
