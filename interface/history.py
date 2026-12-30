from datetime import datetime

import streamlit as st

MAX_HISTORY = 10


def init_history():
    if "calc_history" not in st.session_state:
        st.session_state.calc_history = []


def add_history(expression: str, result: str):
    init_history()
    st.session_state.calc_history.insert(
        0,
        {
            "time": datetime.now().strftime("%d %b, %H:%M"),
            "expression": expression,
            "result": result,
        },
    )
    del st.session_state.calc_history[MAX_HISTORY:]


def clear_history():
    st.session_state.calc_history = []


def render_history():
    st.subheader("Calculation History")
    init_history()

    if not st.session_state.calc_history:
        st.info(
            "No calculations yet. Run a calculation in Formula Calculator "
            "and it will appear here."
        )
        return

    for item in st.session_state.calc_history:
        with st.container(border=True):
            st.caption(item["time"])
            st.markdown(f"**{item['expression']}**")
            st.code(item["result"], language=None)

    st.divider()

    if st.button("Clear history", use_container_width=True):
        clear_history()
        st.rerun()
from interface.history import render_history
page = st.sidebar.radio("Navigate", [
    "Dashboard", "Intelligent Calculator", "Formula Library",
    "Scientific Constants", "Unit Converter", "Help & About"
])
def render_intelligent_calculator():
    if "calc_mode" not in st.session_state:
        st.session_state.calc_mode = None

    if st.session_state.calc_mode is None:
        st.title("Intelligent Calculator")
        st.write("Choose what you want to do:")

        col1, col2 = st.columns(2)

        with col1:
            if st.button("Formula Calculator", use_container_width=True):
                st.session_state.calc_mode = "calculator"
                st.rerun()

        with col2:
            if st.button("Calculation History", use_container_width=True):
                st.session_state.calc_mode = "history"
                st.rerun()

        return

    if st.button("Back to choices"):
        st.session_state.calc_mode = None
        st.rerun()

    if st.session_state.calc_mode == "calculator":
        render_calculator()
    else:
        render_history()
elif page == "Intelligent Calculator":
    render_intelligent_calculator()
from interface.history import add_history
add_history(
    f"{quantity_name} using {formula_name}",
    f"{result} {result_unit}",
)
add_history(
    "Force using F = ma (10 kg, 2 m/s²)",
    "20 N",
)

