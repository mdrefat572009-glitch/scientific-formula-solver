
import streamlit as st
from engine.unit_converter import UNITS, convert, compatible_units, conversion_steps

def render_converter():
    st.title("Unit Converter")
    st.write("Conversions are dimension-checked, so incompatible units are rejected rather than silently converted.")
    from_unit = st.selectbox("From unit", sorted(UNITS.keys()), index=sorted(UNITS.keys()).index("m"))
    to_options = compatible_units(from_unit)
    to_unit = st.selectbox("To unit", to_options)
    value = st.number_input("Value", value=1.0, format="%.10g")
    try:
        result = convert(value, from_unit, to_unit)
        st.metric("Result", f"{result:.10g} {to_unit}")
        st.code(conversion_steps(value, from_unit, to_unit), language="text")
    except ValueError as exc:
        st.error(str(exc))
