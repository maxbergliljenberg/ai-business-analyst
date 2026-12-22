import time
import streamlit as st

from src.analyst import analyse_question
from src.insights import generate_insight
from src.visualizations import create_chart
from src.demo_limits import reserve_question


st.sidebar.title("AI Business Analyst")
st.sidebar.caption("Max Berg Liljenberg")

st.sidebar.divider()
st.sidebar.write("**Database:** AdventureWorks")
st.sidebar.write("**Model:** GPT-OSS 120B")
st.sidebar.write("**Access:** Read-only")


if "messages" not in st.session_state:
    st.session_state.messages = []

MAX_QUESTIONS_PER_SESSION = 10

if "question_count" not in st.session_state:
    st.session_state.question_count = 0


st.sidebar.caption(
    f"Demo limit: {MAX_QUESTIONS_PER_SESSION} questions per session."
)

if st.sidebar.button("New chat"):
    st.session_state.messages = []
    st.rerun()


st.title("AI Business Analyst")
st.caption("Explore business data using natural language.")

example_question = None


if not st.session_state.messages:

    st.markdown("""
    ### AI-driven företagsekonomisk analys

    AI Business Analyst är en applikation för
    företagsekonomisk analys och beslutsstöd.

    Syftet med projektet är att undersöka hur
    generativ AI kan göra företagsdata tillgänglig
    utan krav på SQL-kunskaper.

    #### Så fungerar det

    1. Ställ en fråga på svenska eller engelska.
    2. AI:n genererar och validerar en SQL-fråga.
    3. Resultatet presenteras genom analys,
       tabeller och diagram.
    """)

    col_a, col_b, col_c = st.columns(3)

    col_a.metric("Orderrader", "60 398")
    col_b.metric("Testfrågor", "50")
    col_c.metric("Dataperiod", "2010–2014")

    st.caption(
        "Datakälla: Microsoft AdventureWorks – "
        "historisk exempeldata."
    )

    st.divider()

    st.subheader("Testa en exempelfråga")

    col1, col2 = st.columns(2)

    with col1:

        if st.button("Omsättning per år", width="stretch"):
            example_question = "Visa omsättningen per år."

        if st.button("Mest lönsamma produkter", width="stretch"):
            example_question = (
                "Vilka fem produkter genererar högst bruttovinst?"
            )

    with col2:

        if st.button("Marknadsjämförelse", width="stretch"):
            example_question = (
                "Jämför omsättning och bruttovinst per land."
            )

        if st.button("Bruttomarginal", width="stretch"):
            example_question = "Vad är den totala bruttomarginalen?"


def build_history(messages):

    history = []

    for message in messages[-4:]:

        if message["role"] == "user":

            history.append({
                "role": "user",
                "content": message["content"]
            })

        else:

            result = message["result"]

            if result["status"] != "error":

                content = result.get("message") or ""

                if result.get("sql"):
                    content += (
                        "\nPrevious SQL: "
                        + result["sql"][:1500]
                    )

                history.append({
                    "role": "assistant",
                    "content": content
                })

    return history


def display_result(result, index):

    if result["status"] == "query":

        if result.get("insight"):
            st.markdown(result["insight"])

        st.dataframe(
            result["data"],
            hide_index=True
        )

        chart = create_chart(result["data"])

        if chart is not None:

            st.plotly_chart(
                chart,
                width="stretch",
                key=f"chart_{index}"
            )

        if result.get("truncated"):
            st.warning("Result limited to 500 rows.")

        with st.expander("View generated SQL"):
            st.code(result["sql"], language="sql")

        st.caption(
            f"Response time: "
            f"{result['end_to_end_time']:.2f} seconds"
        )

    elif result["status"] == "error":

        st.error(result["message"])

    else:

        st.write(result["message"])


for index, message in enumerate(st.session_state.messages):

    with st.chat_message(message["role"]):

        if message["role"] == "user":

            st.write(message["content"])

        else:

            display_result(message["result"], index)


question = st.chat_input(
    "Ställ en företagsekonomisk fråga...",
    max_chars=1000
)

question = question or example_question


if question:

    if st.session_state.question_count >= MAX_QUESTIONS_PER_SESSION:

        st.warning("You have reached the demo session limit.")
        st.stop()

    limit_message = reserve_question()

    if limit_message:

        st.warning(limit_message)
        st.stop()

    st.session_state.question_count += 1

    history = build_history(st.session_state.messages)

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):

        st.write(question)

    with st.chat_message("assistant"):

        with st.spinner("Analyserar företagsdata..."):

            start = time.perf_counter()

            try:

                result = analyse_question(question, history)

                if result["status"] == "query":

                    try:

                        result["insight"] = generate_insight(
                            question, result
                        )

                    except Exception:

                        result["insight"] = (
                            "AI-tolkningen är för närvarande "
                            "inte tillgänglig. Se resultatet nedan."
                        )

            except Exception:

                result = {
                    "status": "error",
                    "message": (
                        "Frågan kunde inte behandlas. "
                        "Försök igen senare."
                    )
                }

            result["end_to_end_time"] = (
                time.perf_counter() - start
            )

        st.session_state.messages.append({
            "role": "assistant",
            "result": result
        })

        display_result(
            result,
            len(st.session_state.messages) - 1
        )