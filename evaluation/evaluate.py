
import json
import math
import time
import sys
import pandas as pd
from numbers import Real
from pathlib import Path
from src.analyst import analyse_question

evaluation_dir = Path(__file__).resolve().parent

filename = (
    sys.argv[1] if len(sys.argv) > 1
    else "development_references.json"
)

references = json.loads(
    (evaluation_dir / filename).read_text(encoding="utf-8")
)


def equal_value(a, b):

    if pd.isna(a) or pd.isna(b):
        return bool(pd.isna(a) and pd.isna(b))

    if isinstance(a, Real) and isinstance(b, Real):
        return math.isclose(
            float(a), float(b),
            rel_tol=0,
            abs_tol=0.01
        )

    if isinstance(a, str) and isinstance(b, str):
        return a.strip().casefold() == b.strip().casefold()

    return a == b


def equal_row(a, b):

    return len(a) == len(b) and all(
        equal_value(x, y)
        for x, y in zip(a, b)
    )


def compare_results(df, expected, comparison):

    expected_rows = expected["data"]

    actual_rows = list(
        df.itertuples(index=False, name=None)
    )

    if df.shape != (
        len(expected_rows),
        len(expected["columns"])
    ):
        return False

    if comparison in ("scalar", "ordered"):

        return all(
            equal_row(a, b)
            for a, b in zip(actual_rows, expected_rows)
        )

    if comparison == "unordered":

        remaining = actual_rows.copy()

        for expected_row in expected_rows:

            match = next(
                (
                    i for i, row in enumerate(remaining)
                    if equal_row(row, expected_row)
                ),
                None
            )

            if match is None:
                return False

            remaining.pop(match)

        return True

    return False


results = []

output_file = evaluation_dir / (
    sys.argv[2] if len(sys.argv) > 2
    else filename.replace(
        "_references.json", "_results.json"
    )
)

if output_file.exists():
    raise FileExistsError(
        f"Result file already exists: {output_file.name}"
    )

for index, case in enumerate(references):

    print(f"Testing {case['id']}...", flush=True)

    start = time.perf_counter()
    result = analyse_question(case["question"])
    elapsed = time.perf_counter() - start

    actual_status = result["status"]
    actual_data = None

    if actual_status == "error":

        outcome = "error"

    elif actual_status != case["expected_status"]:

        outcome = "fail"

    elif actual_status == "query":

        correct = compare_results(
            result["data"],
            case["expected_result"],
            case["comparison"]
        )

        outcome = (
            "pass"
            if correct and not result["truncated"]
            else "fail"
        )

    else:

        outcome = "pass"

    if actual_status == "query":

        actual_data = json.loads(
            result["data"].to_json(
                orient="split", index=False
            )
        )

    results.append({
        "id": case["id"],
        "category": case["category"],
        "question": case["question"],
        "expected_status": case["expected_status"],
        "actual_status": actual_status,
        "outcome": outcome,
        "response_time": round(elapsed, 2),
        "tokens": result.get("tokens"),
        "generated_sql": result.get("sql"),
        "reference_sql": case["reference_sql"],
        "expected_result": case["expected_result"],
        "actual_result": actual_data,
        "message": result.get("message"),
        "model": result.get("model"),
        "prompt_version": result.get("prompt_version")
    })

    output_file.write_text(
        json.dumps(
            results, indent=4, ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print(f"{case['id']}: {outcome.upper()}")

    if index < len(references) - 1:
        time.sleep(15)

passed = sum(r["outcome"] == "pass" for r in results)
failed = sum(r["outcome"] == "fail" for r in results)
errors = sum(r["outcome"] == "error" for r in results)

print("\nEvaluation summary")
print(f"Passed: {passed}")
print(f"Failed: {failed}")
print(f"Errors: {errors}")
print(f"Overall success rate: {passed / len(results):.2%}")
