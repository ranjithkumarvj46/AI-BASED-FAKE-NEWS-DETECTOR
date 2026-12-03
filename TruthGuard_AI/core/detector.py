import re
import streamlit as st

MODEL_ID = "MYC007/Real-and-Fake-News-Detection"

@st.cache_resource(show_spinner=False)
def load_classifier():
    from transformers import pipeline
    return pipeline("text-classification", model=MODEL_ID, tokenizer=MODEL_ID, truncation=True)

def heuristic_signals(text):
    signals = []
    lower = text.lower()
    sensational = ["shocking", "you won't believe", "miracle cure", "secret exposed",
                   "share before deleted", "wake up", "100% guaranteed", "breaking!!!",
                   "government hiding", "mainstream media won't"]
    hits = [w for w in sensational if w in lower]
    if hits:
        signals.append("Sensational or pressure-based phrases detected: " + ", ".join(hits[:5]))
    if text.count("!") >= 3:
        signals.append("Repeated exclamation marks may indicate sensational presentation.")
    if re.search(r'\b(always|never|everyone|nobody|all doctors|all scientists)\b', lower):
        signals.append("Absolute wording detected; check whether the claim is overstated.")
    if re.search(r'\b(according to|study|research|report|data)\b', lower):
        signals.append("The article references evidence; verify the named study, report, or data directly.")
    if len(text.split()) < 120:
        signals.append("Short input: limited context can reduce model reliability.")
    if not re.search(r'\b(on|at|in)\s+\w+', lower):
        signals.append("Few clear time/place details were detected; check the original source.")
    if not signals:
        signals.append("No strong rule-based language warning was detected. Absence of warnings does not prove accuracy.")
    return signals

def analyze_text(text):
    cleaned = re.sub(r'\s+', ' ', text).strip()
    clf = load_classifier()
    raw = clf(cleaned[:12000], top_k=None)
    if isinstance(raw, list) and raw and isinstance(raw[0], list):
        raw = raw[0]
    best = max(raw, key=lambda x: float(x["score"]))
    label_raw = str(best["label"]).lower()
    score = float(best["score"])
    if "fake" in label_raw:
        label = "LIKELY FAKE"
    elif "real" in label_raw:
        label = "LIKELY REAL"
    else:
        # This checkpoint may expose LABEL_0/LABEL_1; use model config mapping where possible.
        try:
            from transformers import AutoConfig
            cfg = AutoConfig.from_pretrained(MODEL_ID)
            mapped = str(cfg.id2label.get(int(label_raw.split("_")[-1]), "")).lower()
            label = "LIKELY FAKE" if "fake" in mapped else ("LIKELY REAL" if "real" in mapped else "NEEDS REVIEW")
        except Exception:
            label = "NEEDS REVIEW"
    signals = heuristic_signals(cleaned)
    risk = min(100, int((1-score)*35 + len([s for s in signals if "detected" in s.lower() or "phrases" in s.lower()])*15))
    if score < 0.65:
        label = "NEEDS REVIEW"
    summary = {
        "LIKELY FAKE": "The text resembles patterns learned as misinformation by the classifier. Independent verification is essential.",
        "LIKELY REAL": "The text resembles patterns learned from real-news examples. This is not independent confirmation.",
        "NEEDS REVIEW": "The model output is uncertain or its label could not be mapped safely. Verify manually."
    }[label]
    return {"label":label, "confidence":score, "risk_score":risk, "word_count":len(cleaned.split()),
            "signals":signals, "summary":summary, "model_name":MODEL_ID,
            "model_note":"Text-pattern classifier; not a claim-level evidence verifier."}
