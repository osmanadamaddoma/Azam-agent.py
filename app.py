import streamlit as st
from agent import solve

st.title("Course Exam Agent")
question = st.text_area("Question")
choices = st.text_area("Choices", "A) \nB) \nC) \nD) ")

if st.button("Solve"):
    result = solve(question, choices)
    st.success(f"Answer: {result['answer']}")
    st.write(result["explanation"])
    st.write(f"Confidence: {result['confidence']}%")
    for s in result["sources"]:
        st.caption(f"{s['source']} - page {s['page']}")
