
import streamlit as st

st.set_page_config(
    page_title="AI Business Analyst",
    layout="wide"
)

navigation = st.navigation([
    st.Page(
        "views/ai_analysis.py",
        title="AI Analysis",
        icon=":material/chat:",
        default=True
    ),
    st.Page(
        "views/ai_evaluation.py",
        title="AI Evaluation",
        icon=":material/analytics:"
    )
])

navigation.run()
