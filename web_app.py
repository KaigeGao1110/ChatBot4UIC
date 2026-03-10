import streamlit as st

from chatbot import (
    retrieve_with_dense_and_bm25,
    generate_answer_with_history,
    has_grade_info_smart,
    handle_gpa_query_with_gemini,
    index_file,
    metadata_file,
)


st.set_page_config(page_title="UIC RAG ChatBot & GPA Assistant", layout="wide")


if "history" not in st.session_state:
    st.session_state.history = []


st.title("UIC Admissions RAG ChatBot & GPA Assistant")
st.markdown(
    "Ask questions about **UIC admissions, programs, deadlines, tuition** or paste your **grades and credit hours** to calculate GPA."
)

col_main, col_side = st.columns([3, 2])

with col_side:
    st.subheader("Mode")
    mode = st.radio(
        "How should the assistant interpret your input?",
        ["Auto (detect GPA)", "Force RAG", "Force GPA"],
        index=0,
    )

    st.markdown("### Retrieved context (last answer)")
    last_context = st.session_state.get("last_context", [])
    if last_context:
        for i, chunk in enumerate(last_context, start=1):
            with st.expander(f"Context #{i}", expanded=False):
                st.write(chunk)
    else:
        st.caption("No context yet. Ask a question first.")

with col_main:
    st.subheader("Chat")

    for role, content in st.session_state.history:
        if role == "User":
            st.markdown(f"**You:** {content}")
        else:
            st.markdown(f"**Assistant:** {content}")

    user_input = st.text_input("Type your question here and press Enter", "")

    if user_input:
        st.session_state.history.append(("User", user_input))

        # Decide whether this is a GPA-style query
        is_gpa = False
        if mode == "Force GPA":
            is_gpa = True
        elif mode == "Auto (detect GPA)":
            is_gpa = has_grade_info_smart(user_input)

        if is_gpa:
            answer = handle_gpa_query_with_gemini(user_input)
            st.session_state.last_context = []
        else:
            retrieved_chunks = retrieve_with_dense_and_bm25(
                user_input, index_file, metadata_file
            )
            answer = generate_answer_with_history(
                user_input, retrieved_chunks, st.session_state.history
            )
            st.session_state.last_context = retrieved_chunks

        st.session_state.history.append(("Bot", answer))
        st.experimental_rerun()

