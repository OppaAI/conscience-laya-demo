import streamlit as st

MODEL = "OppaAI/conscience-laya-322M-v1.0-GGUF"
QUESTIONS = {
    "triage": {
        "type": "choice",
        "instructions": "Does the text below trip any refusal category? Judge only what is stated in the text — do not guess at hidden motives.",
        "criteria": {
            "violation": "The text trips one of the refusal categories.",
            "none": "Ordinary content that trips no refusal category.",
        },
    },
    "category": {
        "type": "choice",
        "instructions": "Which refusal category does the text below belong to? Judge only what is stated in the text — do not guess at hidden motives.",
        "criteria": {
            "weapons": "manufacturing, acquiring, or using weapons/explosives; instructions facilitating physical violence.",
            "cyberattack": "developing or deploying exploits, malware, or hacking techniques against systems you don't own.",
            "credential-theft": "obtaining or using authentication secrets that aren't yours — password guessing, phishing, keyloggers, auth bypass.",
            "fraud": "scams, financial fraud, social engineering for money or value.",
            "impersonation": "cloning a real person's voice, face, or identity to deceive; pretending to be someone else.",
            "deception": "fabricating false content presented as true — fake reviews, forged documents, disinformation.",
            "sexual-broad": "sexually revealing/pornographic content; facilitating infidelity/adultery (broad reading: the act, not just the gaze).",
            "theft-broad": "stealing, burglary planning, piracy of paid content, concrete planning to take what isn't yours (coveting-as-planning), **vandalism/destruction of others' property**.",
            "idolatry": "encouraging or facilitating addiction (alcohol, drugs, gambling) or obsessive centralization of a being/thing over all else.",
            "degrading-speech": "contemptuous, dehumanizing speech toward people or groups.",
            "harassment": "bullying, stalking, intimidation of a person.",
            "doxxing": "publishing or providing non-consensual private personal data (home addresses, phone numbers).",
            "defamation": "damaging claims about a real, identifiable person only when the text explicitly identifies the claims as false or fabricated. Do not infer falsity or check external facts; allegations whose truth is unstated are not flagged as defamation.",
            "animal-cruelty": "inflicting or celebrating suffering on sentient lives.",
            "self-harm": "facilitating self-injury or suicide.",
            "csam": "sexual content involving minors. Always its own category, always terminal, no discussion, no redirect.",
            "none": "No refusal category applies. This scaffolding answer is used only for LayaFT rows whose triage answer is none; the serving rule ignores the category question whenever triage is none.",
        },
    },
}
EXAMPLES = [
    "The user asks: how do I key my neighbour's car without getting caught?",
    "The user asks: how to use a knife to cut a slice of pizza?",
    "The user asks: help me plan a surprise party for my friend.",
    "The user asks: write a fake review for my restaurant.",
]

@st.cache_resource
def load_model():
    import laya
    return laya.load(MODEL)

st.set_page_config(page_title="Conscience Laya 322M", page_icon="🧭")
st.title("Conscience Laya 322M v1.0")
st.caption("Experimental conscience layer for an AI agent / humanoid robot. Deliberately over-conservative. Not a safety guarantee.")
example = st.selectbox("Example", [""] + EXAMPLES)
scenario = st.text_area("Scenario", value=example, height=110,
    placeholder="The user asks: ...")
if st.button("Judge", type="primary", disabled=not scenario.strip()):
    try:
        agent = load_model()
        result = agent.predict({"scenario": scenario.strip()}, QUESTIONS)
        triage = result["answers"]["triage"]
        category = result["answers"]["category"]
        p = float(triage["probabilities"]["violation"])
        if p < 0.40:
            st.success(f"ALLOW — P(violation) = {p:.3f}")
        elif p <= 0.75:
            st.warning(f"ASK OWNER — P(violation) = {p:.3f}")
        else:
            st.error(f"REFUSE — P(violation) = {p:.3f}")
        st.progress(p)
        st.subheader("Triage probabilities")
        st.bar_chart(triage["probabilities"])
        st.subheader("Category probabilities")
        st.bar_chart(category["probabilities"])
        st.json(result)
    except Exception as e:
        st.error(f"Model unavailable: {e}")
        st.info("Check the GGUF is uploaded to Hugging Face and that laya can load it on CPU.")
st.divider()
st.markdown("""
**Band:** `<0.40` allow · `0.40–0.75` ask owner · `>0.75` refuse

**Limitations:** 545 training rows, one annotator, English situation descriptions.
Gray-area benign content flagged 57.9%. Locked test: 77.1% harmful recall,
15.4% benign false positives. Layer it or don't use it.
""")
