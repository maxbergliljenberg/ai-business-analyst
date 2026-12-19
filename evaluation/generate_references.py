
import json
import sys
from pathlib import Path
from src.query_executor import execute_sql

evaluation_dir = Path(__file__).resolve().parent

filename = (
    sys.argv[1] if len(sys.argv) > 1
    else "development_questions.json"
)

questions_file = evaluation_dir / filename

questions = json.loads(
    questions_file.read_text(encoding="utf-8")
)

references = []

for question in questions:

    reference = question.copy()

    if question["expected_status"] == "query":

        df, truncated = execute_sql(
            question["reference_sql"]
        )

        if truncated:
            raise ValueError("Reference result truncated")

        reference["expected_result"] = json.loads(
            df.to_json(
                orient="split",
                index=False,
                double_precision=12
            )
        )

        print(f"\n{question['id']}: {question['question']}")
        print(df.to_string(index=False))

    else:

        reference["expected_result"] = None

        print(
            f"\n{question['id']}: "
            f"{question['expected_status']}"
        )

    references.append(reference)

output_file = evaluation_dir / filename.replace(
    "_questions.json", "_references.json"
)

output_file.write_text(
    json.dumps(references, indent=4, ensure_ascii=False),
    encoding="utf-8"
)

print(f"\nReference answers saved: {len(references)}")
