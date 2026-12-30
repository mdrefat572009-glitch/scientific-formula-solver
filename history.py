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
