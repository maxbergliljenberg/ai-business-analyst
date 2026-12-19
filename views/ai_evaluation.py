
import json
import pandas as pd
import plotly.express as px
import streamlit as st
from pathlib import Path

results_path = (
    Path(__file__).resolve().parents[1]
    / "evaluation" / "evaluation_results_v1.json"
)

results = json.loads(
    results_path.read_text(encoding="utf-8")
)

df = pd.DataFrame(results)

passed = (df["outcome"] == "pass").sum()
errors = (df["outcome"] == "error").sum()

st.title("AI Evaluation")
st.caption("Initial benchmark — Prompt version 1")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Test questions", len(df))
col2.metric("Success rate", f"{passed / len(df):.1%}")
col3.metric("Technical errors", int(errors))
col4.metric(
    "Avg. response time",
    f"{df['response_time'].mean():.2f} s"
)

st.subheader("Performance by category")

summary = df.groupby(
    ["category", "outcome"]
).size().reset_index(name="questions")

chart = px.bar(
    summary,
    x="category",
    y="questions",
    color="outcome",
    barmode="stack",
    color_discrete_map={
        "pass": "#26866c",
        "fail": "#d14343",
        "error": "#e6a23c"
    },
    template="plotly_dark"
)

st.plotly_chart(chart, width="stretch")

st.subheader("Test results")

outcome = st.selectbox(
    "Filter outcome",
    ["All", "pass", "fail", "error"]
)

filtered = df if outcome == "All" else df[
    df["outcome"] == outcome
]

st.dataframe(
    filtered[[
        "id", "category", "question", "outcome",
        "response_time", "tokens"
    ]],
    hide_index=True
)

st.subheader("Inspect individual test")

test_id = st.selectbox(
    "Select question",
    filtered["id"].tolist()
)

if test_id:

    test = df[df["id"] == test_id].iloc[0]

    st.write(test["question"])
    st.write(f"Outcome: {test['outcome']}")

    st.write("**Reference SQL**")
    st.code(test["reference_sql"] or "Not applicable",
            language="sql")

    st.write("**Generated SQL**")
    st.code(test["generated_sql"] or "Not available",
            language="sql")

    left, right = st.columns(2)

    with left:

        st.write("**Expected result**")

        expected = test["expected_result"]

        if isinstance(expected, dict):
            st.dataframe(pd.DataFrame(
                expected["data"],
                columns=expected["columns"]
            ), hide_index=True)
        else:
            st.write(test["expected_status"])

    with right:

        st.write("**Actual result**")

        actual = test["actual_result"]

        if isinstance(actual, dict):
            st.dataframe(pd.DataFrame(
                actual["data"],
                columns=actual["columns"]
            ), hide_index=True)
        else:
            st.write(test["actual_status"])

st.subheader("Findings and limitations")

st.markdown("""
- E36 returned the correct numerical answer,
  but failed the strict result-format comparison.
- E40 encountered a technical error. Subsequent
  diagnostics identified an authorization issue,
  which was corrected and regression-tested.
- The original benchmark results remain unchanged.
- Response times exclude the additional AI interpretation.
- Ambiguous and unavailable questions are evaluated
  based on response type, not full response quality.
""")
