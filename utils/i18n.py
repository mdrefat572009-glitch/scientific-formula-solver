import streamlit as st

LANGUAGES = {
    "English": "en",
    "বাংলা": "bn",
}

TEXTS = {
    "en": {
        "language": "Language",
        "app_title": "Formula Engine",
        "dashboard": "Dashboard",
        "intelligent_calculator": "Intelligent Calculator",
        "formula_calculator": "Formula Calculator",
        "calculation_history": "Calculation History",
        "formula_library": "Formula Library",
        "constants": "Constants",
        "settings": "Settings",
        "calculate": "Calculate",
        "clear": "Clear",
        "final_answer": "Final answer",
        "assumptions": "Assumptions",
        "conditions": "Conditions",
        "limitations": "Limitations",
        "alternative_methods": "Alternative valid methods",
        "no_history": "No calculations saved yet.",
    },
    "bn": {
        "language": "ভাষা",
        "app_title": "ফর্মুলা ইঞ্জিন",
        "dashboard": "ড্যাশবোর্ড",
        "intelligent_calculator": "বুদ্ধিমান ক্যালকুলেটর",
        "formula_calculator": "ফর্মুলা ক্যালকুলেটর",
        "calculation_history": "ক্যালকুলেশন হিস্টোরি",
        "formula_library": "ফর্মুলা লাইব্রেরি",
        "constants": "ধ্রুবক",
        "settings": "সেটিংস",
        "calculate": "গণনা করুন",
        "clear": "মুছে ফেলুন",
        "final_answer": "চূড়ান্ত উত্তর",
        "assumptions": "অনুমান",
        "conditions": "শর্তাবলী",
        "limitations": "সীমাবদ্ধতা",
        "alternative_methods": "বিকল্প বৈধ পদ্ধতি",
        "no_history": "এখনও কোনো গণনা সংরক্ষিত হয়নি।",
    },
}


def current_lang():
    return st.session_state.get("lang", "en")


def t(key, **kwargs):
    lang = current_lang()
    text = TEXTS.get(lang, {}).get(key)
    if text is None:
        text = TEXTS["en"].get(key, key)
    return text.format(**kwargs) if kwargs else text


def localized(item, field, default=""):
    lang = current_lang()
    if lang == "bn":
        bn_value = item.get(f"{field}_bn")
        if bn_value:
            return bn_value
    return item.get(field, default)


def render_language_selector():
    st.markdown("<div style='height: 2rem;'></div>", unsafe_allow_html=True)


    current = current_lang()
    current_name = "বাংলা" if current == "bn" else "English"
    names = list(LANGUAGES.keys())

    left, right = st.columns([1, 9])

    with left:
        with st.popover("⚙️", help=t("language")):
            st.markdown(f"**{t('language')}**")

            selected = st.radio(
                t("language"),
                options=names,
                index=names.index(current_name),
                label_visibility="collapsed",
                key="language_choice",
            )

    st.session_state.lang = LANGUAGES[selected]
