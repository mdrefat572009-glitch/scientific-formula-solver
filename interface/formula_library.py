
import streamlit as st
from database.database_manager import DatabaseManager
from engine.dimensional_analysis import check_formula

def render_library():
    db = DatabaseManager()
    st.title("Formula Library")
    query = st.text_input("Search by name, equation, quantity, or keyword", placeholder="e.g. acceleration, Newton, energy")
    c1, c2, c3 = st.columns(3)
    subject = c1.selectbox("Subject", ["All"] + db.subjects())
    subject_filter = None if subject == "All" else subject
    chapters = db.chapters(subject_filter)
    chapter = c2.selectbox("Chapter", ["All"] + chapters)
    chapter_filter = None if chapter == "All" else chapter
    topics = db.topics(subject_filter, chapter_filter)
    topic = c3.selectbox("Topic", ["All"] + topics)
    topic_filter = None if topic == "All" else topic

    results = db.search_formulas(query, subject_filter, chapter_filter, topic_filter)
    st.caption(f"{len(results)} formula(s) found")
    for formula in results:
        with st.expander(f"{formula['name']}  |  {formula['equation']}"):
            st.markdown(f"**{formula['subject']} → {formula['chapter']} → {formula['topic']}**")
            st.write(formula["description"])
            st.latex(formula["equation"].replace("*", r" \cdot "))
            st.markdown("#### Variables")
            for symbol, info in formula["variables"].items():
                st.write(f"- **{symbol}** — {info['quantity']} ({info['unit']}), dimension `{info['dimension']}`")
            st.markdown("#### Conditions and assumptions")
            for item in formula.get("conditions", []): st.write(f"- {item}")
            for item in formula.get("assumptions", []): st.write(f"- {item}")
            st.markdown(f"**Limitations:** {formula.get('limitations', 'None recorded.')}")
            if formula.get("constants"):
                st.markdown("**Constants used:** " + ", ".join(formula["constants"].values()))
            st.markdown(f"**Example:** {formula.get('example', '—')}")
            st.markdown(f"**Common mistake:** {formula.get('common_mistakes', '—')}")
            related = [db.get_formula(fid) for fid in formula.get("related", [])]
            related = [r for r in related if r]
            if related:
                st.markdown("**Related formulas:** " + ", ".join(f"{r['name']} (`{r['equation']}`)" for r in related))
            check = check_formula(formula)
            (st.success if check["consistent"] else st.warning)(check["message"])
