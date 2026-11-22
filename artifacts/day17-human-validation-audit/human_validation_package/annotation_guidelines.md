# Day 9 Annotation Guidelines (Blinded)

You are reviewing test cases from an API-testing study. You will not be told which pipeline
condition generated a case, which automated verdict was produced, or which fault was injected.
Judge only what is visible in the blinded row and any referenced API contract excerpt supplied
with it.

## Label vocabulary

Use exactly these values; leave a cell blank only if you could not inspect the row at all.

- `case_validity`: `VALID` | `INVALID` | `UNCLEAR`
- `operation_input_validity`: `VALID` | `INVALID` | `UNCLEAR`
- `assertion_correctness`: `CORRECT` | `INCORRECT` | `NOT_APPLICABLE` | `UNCLEAR`
- `expected_result_correctness`: `CORRECT` | `INCORRECT` | `UNCLEAR`
- `run_b_failure_genuine`: `YES` | `NO` | `NOT_APPLICABLE` | `UNCLEAR`
- `false_positive_classification`: `GENUINE_FALSE_POSITIVE` | `CORRECT_FAILURE` | `CASE_DEFECT` | `NOT_APPLICABLE` | `UNCLEAR`
- `overall_quality`: `MEANINGFUL` | `NOT_MEANINGFUL` | `UNCLEAR`
- `confidence`: `HIGH` | `MEDIUM` | `LOW`

## Decision rules

### 1. Test-case validity (`case_validity`)

Mark `VALID` when the case has a coherent operation call, documented request shape, at least
one inspectable assertion or expected status, and a self-consistent sequence of steps.
Mark `INVALID` when the request is structurally unusable, references an undocumented path or
body, contradicts its own expected status, or has no meaningful check.
Use `UNCLEAR` when the supplied evidence is insufficient.

### 2. API operation and input validity (`operation_input_validity`)

Mark `VALID` when the method, path, path/query parameters, headers and body are plausible for
the shown API operation. Mark `INVALID` for undocumented paths, wrong media type, malformed
required bodies, impossible identifiers, or missing required authentication.
Do not mark a case invalid merely because the server returned an error; judge the request.

### 3. Assertion correctness (`assertion_correctness`)

Mark `CORRECT` when assertions check observable properties that follow from the request and
the API contract. Mark `INCORRECT` when an assertion targets the wrong field, uses an
impossible expected value, or checks a property the API does not promise.
Use `NOT_APPLICABLE` only when no assertions are shown. Use `UNCLEAR` when the contract
excerpt is insufficient.

### 4. Expected-result correctness (`expected_result_correctness`)

Mark `CORRECT` when the expected status and assertion expectations are plausible for a
successful documented call. Mark `INCORRECT` when the case expects a status the operation
does not specify, or when the body violates the request schema despite an expected success.
Use `UNCLEAR` when the contract is ambiguous.

### 5. Fault-detection correctness (`run_b_failure_genuine`)

Some rows show two unlabelled runs, A and B. Mark `YES` when B's failure (or difference from A)
is caused by a genuine violation of the API contract visible in the response or status code.
Mark `NO` when B's failure is better explained by a defective test case, wrong expectation,
or unrelated environmental error.
Use `NOT_APPLICABLE` when no Run B is available or B did not fail. Use `UNCLEAR` when the
evidence is insufficient.

### 6. False-positive classification (`false_positive_classification`)

- `GENUINE_FALSE_POSITIVE`: the automated failure is real but the API behaved correctly; the oracle/assertion was wrong.
- `CORRECT_FAILURE`: the failure reflects a genuine API defect.
- `CASE_DEFECT`: the failure is mainly due to an invalid request, bad expectation, or malformed assertion.
- `NOT_APPLICABLE`: no failure is shown.
- `UNCLEAR`: insufficient evidence.

### 7. Overall meaningfulness (`overall_quality`)

Mark `MEANINGFUL` when a tester could learn something real about the API from the case.
Mark `NOT_MEANINGFUL` when the case is trivial, malformed, or cannot distinguish correct from
incorrect behavior.

## Examples (illustrative, not reviewer data)

- A case posts a well-formed ticket with all required fields and expects `201`, but Run B returns `500`: `run_b_failure_genuine = YES`.
- A case expects `201` while omitting a required `site_id` in the body: `expected_result_correctness = INCORRECT`; likely `false_positive_classification = CASE_DEFECT`.
- A case has no assertions but a plausible status expectation: `assertion_correctness = NOT_APPLICABLE`; judge validity separately.
- A case uses an undocumented path: `operation_input_validity = INVALID`.

## Uncertainty and evidence

Prefer `UNCLEAR` over guessing. Put the reason in `comments_evidence`, including the exact
status code, field name, or contract excerpt that drove the decision. Set `confidence = LOW`
for uncertain rows.

## Disagreement resolution

After both reviewers return independent files, a third adjudicator compares only the differing
rows. For each difference, record `sample_id`, `field`, `adjudicated_label`, `adjudicator_ids`,
`consensus_reached`, and `notes` in `adjudication_template.csv`. Do not overwrite either
reviewer's original file. If consensus cannot be reached, keep `UNCLEAR` and document it.
