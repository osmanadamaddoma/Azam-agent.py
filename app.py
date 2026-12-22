import json
import streamlit as st
from agent import solve

st.set_page_config(page_title="Azam Agent", layout="centered")
st.title("وكيل المحاضرات")
st.caption("اسأل سؤال اختيار من متعدد، وحيجاوب من المحاضرات بس")

question = st.text_area("السؤال", height=120)

col1, col2 = st.columns(2)
with col1:
    a = st.text_input("A")
    c = st.text_input("C")
with col2:
    b = st.text_input("B")
    d = st.text_input("D")

if st.button("حل السؤال", type="primary"):
    choices = {"A": a, "B": b, "C": c, "D": d}

    if not question.strip() or not all(choices.values()):
        st.warning("املأ السؤال والاختيارات الأربعة أول")
    else:
        with st.spinner("بيفتش في المحاضرات ويراجع الإجابة..."):
            result = solve(question, choices)

        st.success(f"الإجابة: {result['answer']}")
        st.write(result["explanation"])

        confidence = result["confidence"]
        if confidence >= 80:
            st.info(f"الثقة: {confidence}%")
        elif confidence >= 50:
            st.warning(f"الثقة: {confidence}%، راجع المصادر تحت")
        else:
            st.error(f"الثقة: {confidence}%، المحاضرات ما فيها إجابة واضحة")

        with st.expander("المصادر من المحاضرات"):
            for s in result["sources"]:
                st.markdown(f"**{s['source']}، صفحة/دقيقة {s['page']}**")
                st.write(s["text"])
                st.divider()

st.divider()

if st.button("حل كل أسئلة questions.json"):
    with open("data/questions.json", encoding="utf-8") as f:
        questions = json.load(f)

    if not questions:
        st.warning("ملف questions.json فاضي، ضيف أسئلة أول")
    else:
        results = []
        progress = st.progress(0)

        for i, q in enumerate(questions):
            r = solve(q["question"], q["choices"])
            results.append({
                "question": q["question"],
                "answer": r["answer"],
                "explanation": r["explanation"],
                "confidence": r["confidence"],
            })
            progress.progress((i + 1) / len(questions))

        st.json(results)
        st.download_button(
            "نزّل النتائج",
            json.dumps(results, ensure_ascii=False, indent=2),
            file_name="results.json",
        )
