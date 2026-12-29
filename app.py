
"""Intelligent Scientific Formula Solver and Learning System.

Run with:  streamlit run app.py
"""
import streamlit as st

from interface.dashboard import render_dashboard
from interface.calculator_page import render_calculator
from interface.formula_library import render_library
from interface.constants_page import render_constants
from interface.converter_page import render_converter

st.set_page_config(page_title="Scientific Formula Solver", page_icon="⚛️", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 2rem; max-width: 1180px;}
.metric-card {border: 1px solid #d9dee8; border-radius: 12px; padding: 1rem; background: #fafbfd;}
.small-note {color: #596579; font-size: 0.9rem;}
</style>
""", unsafe_allow_html=True)

st.sidebar.title("Scientific Solver")
page = st.sidebar.radio("Navigate", [
    "Dashboard", "Intelligent Calculator", "Formula Library",
    "Scientific Constants", "Unit Converter", "Help & About"
])
if page == "Dashboard":
    render_dashboard()
elif page == "Intelligent Calculator":
    render_calculator()
elif page == "Formula Library":
    render_library()
elif page == "Scientific Constants":
    render_constants()
elif page == "Unit Converter":
    render_converter()
else:
    st.title("Help & About")
    st.markdown("""
### What this application does
It selects a scientifically appropriate equation from a verified formula library, checks whether the
available information is sufficient, converts units, retrieves constants, solves symbolically, and explains
the result.

### How to use the calculator
1. Choose a subject and the quantity you want to calculate.
2. Select the quantities you already know.
3. Enter each value and its unit.
4. Press **Calculate** and read the selection reasoning, steps, assumptions, and alternatives.

### Scientific policy
The application never invents missing values. If information is insufficient it says which quantities are
missing. Physical conditions and limitations are shown for every selected formula. The library is deliberately
curated rather than claiming to contain every scientific formula.

### Data sources
Constants follow the CODATA 2022 recommended values published by NIST. Formula relationships follow standard
SI textbook definitions, with OpenStax College Physics used as a curriculum reference.
""")
    st.info("This is an educational aid. Verify important results against your course textbook or instructor.")
    st.divider()
    st.subheader("Contact")
    st.write("**Md Rifat**")
    st.write("For help, questions, or feedback, please contact:")
    st.markdown("[mdrefat57.2009@gmail.com](mailto:mdrefat57.2009@gmail.com)")

import streamlit as st
st.caption("Formula Engine v1.0.0 | © 2026 Md Refat. All rights reserved.")
