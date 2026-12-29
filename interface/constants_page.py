
import streamlit as st
from database.database_manager import DatabaseManager

def render_constants():
    db = DatabaseManager()
    st.title("Scientific Constants")
    st.caption("Values follow the CODATA 2022 recommended set published by NIST.")
    query = st.text_input("Search constants", placeholder="Planck, G, Avogadro, electron")
    subject = st.selectbox("Subject", ["All"] + sorted({c["subject"] for c in db.constants}))
    results = db.search_constants(query, None if subject == "All" else subject)
    for constant in results:
        with st.expander(f"{constant['name']} ({constant['symbol']})"):
            st.metric(constant["name"], f"{constant['value']:.10g} {constant['unit']}")
            st.write(constant["description"])
            st.write(f"**Type:** {'Exact (defined)' if constant['exact'] else 'Measured'}")
            if not constant["exact"]:
                st.write(f"**Uncertainty:** {constant['uncertainty']:.3g} {constant['unit']}")
            st.write(f"**Subject:** {constant['subject']}")
            st.caption(f"Source: {constant['source']}")
