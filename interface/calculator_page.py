
import streamlit as st
from database.database_manager import DatabaseManager
from engine.formula_selector import select_formulas
from engine.calculator import calculate, format_number
from engine.explanation_engine import explain_selection, explain_result, explain_rejection, alternative_note
from engine.unit_converter import convert, compatible_units
from engine.formula_validator import validate_inputs, check_non_negative_time, check_division_by_zero
from interface.history import add_history

def render_calculator():
    db = DatabaseManager()
    st.title("Intelligent Calculator")
    st.write("Supply what you know. The engine will decide whether a formula can be used.")

    subject = st.selectbox("Subject", db.subjects(), key="calc_subject")
    targets = db.target_quantities(subject)
    target = st.selectbox("Quantity to calculate", targets, key="calc_target")

    known_options = [q for q in db.known_quantities(subject) if q.lower() != target.lower()]
    chosen = st.multiselect("Known quantities", known_options, key="calc_known")

    known = []
    for quantity in chosen:
        canonical = db.quantity_unit(quantity)
        units = compatible_units(canonical)
        default_index = units.index(canonical) if canonical in units else 0
        c1, c2 = st.columns([2, 1])
        with c1:
            raw = st.number_input(f"{quantity}", value=0.0, format="%.10g", key=f"value_{quantity}")
        with c2:
            unit = st.selectbox("Unit", units, index=default_index, key=f"unit_{quantity}")
        try:
            si_value = convert(raw, unit, canonical)
            known.append({"quantity": quantity, "value": si_value, "unit": canonical,
                          "entered_value": raw, "entered_unit": unit})
        except ValueError as exc:
            st.error(f"Unit problem for {quantity}: {exc}")

    if st.button("Calculate", type="primary", use_container_width=True):
        errors = validate_inputs(known) + check_non_negative_time(known) + check_division_by_zero(known)
        if errors:
            for error in errors:
                st.error(error)
            return
        report = select_formulas(subject, target, known, db)
        st.session_state["selection"] = report
        st.session_state["known"] = known
        st.session_state["target"] = target

    report = st.session_state.get("selection")
    if not report:
        return
    known = st.session_state.get("known", [])
    target = st.session_state.get("target", target)

    selected = report["selected"]
    if report["status"] == "no_formula":
        st.warning(report["message"])
        return
    if report["status"] == "insufficient":
        st.warning(report["message"])
        with st.expander("Closest formulas and what is missing"):
            for candidate in report["insufficient"][:6]:
                st.markdown(f"**{candidate['formula']['name']}** — `{candidate['formula']['equation']}`")
                st.write(explain_rejection(candidate))
        return

    formula = selected["formula"]
    st.success(report["message"])
    st.markdown("## Given information")
    for item in known:
        st.write(f"- **{item['quantity']}**: {item['entered_value']:g} {item['entered_unit']} "
                 f"(converted to {item['value']:.10g} {item['unit']})")
    st.markdown(f"## Required quantity\n**{target}**")

    st.markdown("## Selected formula")
    st.latex(formula["equation"].replace("*", r" \cdot "))
    st.info(explain_selection(formula, target, known))

    try:
        result = calculate(formula, known, db)
    except Exception as exc:
        st.error(f"The calculation could not be completed safely: {exc}")
        return

    st.markdown("## Step-by-step calculation")
    for index, step in enumerate(result["steps"], 1):
        st.write(f"{index}. {step}")
    st.latex(result["rearranged"].replace("*", r" \cdot "))
    st.write("Substitution:")
    st.code(result["substituted"], language="text")
    for constant in result["constants_used"]:
        st.caption(f"Constant used: {constant['name']} = {constant['value']:.10g} {constant['unit']} (CODATA 2022 / NIST)")

    st.markdown("## Final answer")
    if result["ambiguous"]:
        st.warning("More than one mathematical solution exists. All real solutions are shown; choose the one that fits the physical situation.")
        for value in result["values"]:
            st.metric(target, f"{format_number(value)} {result['unit']}")
    else:
        st.metric(target, f"{format_number(result['value'])} {result['unit']}")
    st.write(explain_result(formula, result))
        if result["ambiguous"]:
            history_result = ", ".join(
                f"{format_number(value)} {result['unit']}"
                for value in result["values"]
            )
        else:
            history_result = f"{format_number(result['value'])} {result['unit']}"

        add_history(
            f"{target}: {result['substituted']}",
            history_result,
        )
    with st.expander("Assumptions, conditions and limitations"):
        st.markdown("**Conditions**")
        for item in formula.get("conditions", []): st.write(f"- {item}")
        st.markdown("**Assumptions**")
        for item in formula.get("assumptions", []): st.write(f"- {item}")
        st.markdown("**Limitations**")
        st.write(formula.get("limitations", "None recorded."))

    if report["alternatives"]:
        st.markdown("## Alternative valid methods")
        for candidate in report["alternatives"]:
            st.markdown(f"**{candidate['formula']['name']}** — `{candidate['formula']['equation']}`")
            st.write(alternative_note(candidate))

    with st.expander("Formulas considered but rejected"):
        for candidate in report["insufficient"]:
            st.markdown(f"**{candidate['formula']['name']}** — `{candidate['formula']['equation']}`")
            st.write(explain_rejection(candidate))
