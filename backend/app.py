import re
import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel
from scipy.sparse import hstack

# ---------- Load artifacts ----------
MODEL_PATH = "models/sentiment_model.pkl"
VECT_PATH = "models/vectorizer.pkl"

xgb_model = joblib.load(MODEL_PATH)
vectorizer = joblib.load(VECT_PATH)

tfidf_weight = 0.7
lex_weight = 0.3

Afinn_df = pd.read_csv(
    "/Users/kalparunsarkar/Documents/EmailPrediction/Afinn.csv",
    encoding="latin1",
    dtype=str,
    keep_default_na=False
)
afinn_dict = dict(zip(Afinn_df["word"], Afinn_df["value"]))

app = FastAPI(title="Mail Sentiment API")

class MailInput(BaseModel):
    text: str

# ---------- Text utils ----------
def clean_text(text):
    text = text.lower()
    text = re.sub(r"http\S+", "", text)
    text = re.sub(r"@\w+", "", text)
    text = re.sub(r"[^a-zA-Z0-9\s]", "", text)
    return text.strip()

def handle_negations(text):
    return re.sub(
        r"\b(?:not|no|never)\s+(\w+(?:\s+\w+)?)",
        lambda m: "not_" + m.group(1).replace(" ", "_"),
        text
    )

# ⚠️ MUST be the SAME function used during training
def check_lexicon(text):
    if not isinstance(text, str):
        return 0
    total = 0
    for word in text.split():
        total += float(afinn_dict.get(word, 0))
    return normalize_score(total)

# ---------- Endpoint ----------
@app.post("/predict")
def predict(mail: MailInput):
    try:
        if not mail.text.strip():
            return {"sentiment": "neutral", "score": 0.0}

        text = handle_negations(clean_text(mail.text))

        tfidf_vec = vectorizer.transform([text]) * tfidf_weight
        lex_score = np.array([[check_lexicon(text) * lex_weight]])

        combined = hstack([tfidf_vec, lex_score])

        score = np.tanh(xgb_model.predict(combined)[0])

        if score > 0.3:
            sentiment = "positive"
        elif score < -0.3:
            sentiment = "negative"
        else:
            sentiment = "neutral"

        return {
            "sentiment": sentiment,
            "score": float(score)
        }

    except Exception as e:
        print("Prediction error:", e)
        return {"sentiment": "neutral", "score": 0.0}
