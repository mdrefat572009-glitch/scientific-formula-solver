
import streamlit as st
from database.database_manager import DatabaseManager

def render_dashboard():
    db = DatabaseManager()
    st.title("Intelligent Scientific Formula Solver")
    st.caption("Choose the right equation, understand why it works, and calculate with confidence.")
    c1, c2, c3 = st.columns(3)
    c1.metric("Curated formulas", len(db.formulas))
    c2.metric("Scientific constants", len(db.constants))
    c3.metric("Subjects", len(db.subjects()))

    st.markdown("## Start here")
    a, b, c = st.columns(3)
    with a:
        st.markdown("### Intelligent Calculator")
        st.write("Enter known quantities and a target. The engine finds and explains a valid equation.")
    with b:
        st.markdown("### Formula Library")
        st.write("Browse formulas by subject, chapter, topic, variable, or keyword.")
    with c:
        st.markdown("### Constants & Units")
        st.write("Look up CODATA constants or convert values with dimension checking.")

    st.markdown("## Example")
    st.code("Initial velocity u = 5 m/s\nFinal velocity v = 25 m/s\nTime t = 4 s\nCalculate: acceleration", language="text")
    st.success("The engine selects a = (v − u)/t and reports 5 m/s², while explaining that acceleration is assumed constant.")

    st.markdown("## Design principles")
    st.markdown("""
- **Transparent:** every selection includes a reason and rejected alternatives are explained.
- **Scientifically responsible:** missing data is reported, never fabricated.
- **Auditable:** formula records carry variables, units, dimensions, assumptions, and sources.
- **Expandable:** add a JSON record to extend the library without changing engine code.
""")
