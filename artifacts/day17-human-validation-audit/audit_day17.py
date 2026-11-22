import csv
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DAY9 = ROOT / "artifacts/day9-human-validation"
OUT = ROOT / "artifacts/day17-human-validation-audit"
PACKAGE = OUT / "human_validation_package"
REVIEW = DAY9 / "blinded_review_package"
R1 = REVIEW / "reviewer1_template.csv"
R2 = REVIEW / "reviewer2_workspace/reviewer2_template.csv"
ADJ = REVIEW / "adjudication_template.csv"
SAMPLE = REVIEW / "blinded_sample.csv"

PACKAGE.mkdir(parents=True, exist_ok=True)
for rel in [
    "annotation_guidelines.md",
    "reviewer_instructions.md",
    "blinded_sample.csv",
    "api_a_openapi.json",
    "api_b_openapi.json",
]:
    shutil.copy2(REVIEW / rel, PACKAGE / rel)

with SAMPLE.open(newline="") as handle:
    sample_rows = list(csv.DictReader(handle))
with R1.open(newline="") as handle:
    r1_rows = list(csv.DictReader(handle))
with R2.open(newline="") as handle:
    r2_rows = list(csv.DictReader(handle))
with ADJ.open(newline="") as handle:
    adj_rows = list(csv.DictReader(handle))
with R1.open(newline="") as handle:
    reviewer_header = next(csv.reader(handle))
with ADJ.open(newline="") as handle:
    adjudication_header = next(csv.reader(handle))

judgment_fields = [
    "case_validity",
    "operation_input_validity",
    "assertion_correctness",
    "expected_result_correctness",
    "run_b_failure_genuine",
    "false_positive_classification",
    "overall_quality",
    "confidence",
]
r1_by_id = {row["sample_id"]: row for row in r1_rows}
r2_by_id = {row["sample_id"]: row for row in r2_rows}
identical_fields = {}
for field in judgment_fields:
    identical_fields[field] = all(r1_by_id[key][field] == r2_by_id[key][field] for key in sorted(set(r1_by_id) & set(r2_by_id)))

for reviewer_id, name in [("R1", "reviewer1_blank.csv"), ("R2", "reviewer2_blank.csv")]:
    with (PACKAGE / name).open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=reviewer_header)
        writer.writeheader()
        for row in sample_rows:
            entry = {field: "" for field in reviewer_header}
            entry["sample_id"] = row["sample_id"]
            entry["reviewer_id"] = reviewer_id
            writer.writerow(entry)
with (PACKAGE / "adjudication_blank.csv").open("w", newline="") as handle:
    writer = csv.writer(handle)
    writer.writerow(adjudication_header)

ai_count = sum(
    1
    for line in (DAY9 / "AI_PRELIMINARY_REVIEW.md").read_text().splitlines()
    if "AI_PRELIMINARY_NOT_HUMAN_VALIDATION" in line
)
inventory = [
    ("reviewer1_template.csv", "UNVERIFIED_FILLED_ANNOTATIONS", False, "R1 provenance unverified by Day9 audit"),
    ("reviewer2_workspace/reviewer2_template.csv", "ASSISTED_FILLED_ANNOTATIONS", False, "R2 classified as assisted, not independent human review"),
    ("adjudication_template.csv", "EMPTY_TEMPLATE", False, "no adjudication rows"),
    ("reviewer1_template_before_human_review.csv", "AI_PRELIMINARY_SNAPSHOT", False, "AI preliminary recommendations, not human labels"),
    ("AI_PRELIMINARY_REVIEW.md", "AI_PRELIMINARY_REVIEW", False, f"{ai_count} rows flagged AI_PRELIMINARY_NOT_HUMAN_VALIDATION"),
    ("reviewer-analysis/agreement_summary.csv", "COMPUTED_FROM_NONINDEPENDENT_FILES", False, "kappa/raw agreement between unverified and assisted annotations"),
]
with (OUT / "day17_human_validation_inventory.csv").open("w", newline="") as handle:
    writer = csv.writer(handle)
    writer.writerow(["relative_path", "classification", "genuine_human_data", "note"])
    for rel, classification, genuine, note in inventory:
        writer.writerow([rel, classification, genuine, note])

audit = {
    "status": "PASS_WITH_LIMITATIONS",
    "genuine_independent_human_labels_present": False,
    "adjudicated_labels_present": len(adj_rows) > 0,
    "reviewer_count_planned": 2,
    "adjudicator_count_planned_optional": 1,
    "sample_size": len(sample_rows),
    "r1_rows": len(r1_rows),
    "r2_rows": len(r2_rows),
    "ai_preliminary_flagged_rows": ai_count,
    "r1_r2_identical_fields": identical_fields,
    "all_judgment_fields_identical": all(identical_fields.values()),
    "reviewer_completion_dates_found": False,
    "classification": "EXPLORATORY_ASSISTED_COMPARISON_ONLY",
    "conclusion": "No independent human validation, no verified reviewer labels, and no adjudicated consensus are available. Kappa values computed from R1 and assisted R2 must not be reported as inter-rater agreement.",
}
(OUT / "day17_annotation_integrity_audit.json").write_text(json.dumps(audit, indent=2, sort_keys=True) + "\n")

checklist = """# Day17 Human Validation Readiness Checklist

- No genuine independent human labels are present in this repository.
- Do not report R1/R2 kappa as inter-rater agreement.
- Do not treat AI preliminary recommendations as reviewer labels.
- Do not mark human validation as complete until two independent reviewers submit completed sheets.
- Use `human_validation_package/reviewer1_blank.csv` and `reviewer2_blank.csv` for new collection.
- Keep reviewer identities coded and store provenance separately.
- Adjudicate disagreements with a third reviewer only after two independent sheets exist.
- Preserve all historical Day9 files unchanged.
"""
(PACKAGE / "README.md").write_text(checklist)
rules = """# Annotation Integrity Rules

1. Reviewers must be independent and must not use AI-preliminary recommendations.
2. Each reviewer receives the same blinded sample and separate coded reviewer ID.
3. Agreement may be computed only after two independent reviewer sheets are complete.
4. Missing, blank, or assisted fields must remain unresolved, not coerced to a label.
5. Adjudication requires documented reviewer IDs, field-level decisions, and consensus status.
"""
(PACKAGE / "integrity_rules.md").write_text(rules)

manifest = []
for path in sorted(PACKAGE.rglob("*")):
    if path.is_file():
        manifest.append(
            {
                "path": str(path.relative_to(ROOT)),
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            }
        )
(PACKAGE / "MANIFEST.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
print(json.dumps({"sample_size": len(sample_rows), "ai_rows": ai_count, "all_fields_identical": all(identical_fields.values()), "adjudication_rows": len(adj_rows), "package_files": len(manifest)}, sort_keys=True))
