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
