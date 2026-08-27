"""
sentiment.py
------------
Adds sentiment analysis to the WhatsApp chat analyzer.

Uses a multilingual transformer model (cardiffnlp/twitter-xlm-roberta-base-sentiment)
which works reasonably well on Hindi, English, and Hinglish (code-mixed) text —
unlike VADER/TextBlob, which are English-only and will misjudge Hinglish messages.

Install requirements (run once):
    pip install transformers torch

Usage (after you already have df from preprocess.preprocess(data)):

    from sentiment import add_sentiment, sentiment_over_time, sentiment_by_user

    df = add_sentiment(df)
    timeline = sentiment_over_time(df)
    per_user = sentiment_by_user(df)
"""

import pandas as pd
from functools import lru_cache

# Use your fine-tuned English model (from train_sentiment_model.py) for
# English messages if it exists, otherwise fall back to the generic
# pretrained multilingual model, which is still your best bet for Hinglish
# messages since the fine-tuned model was trained on English tweets only.
import os

_LOCAL_MODEL_DIR = "./sentiment_model_english"
MODEL_NAME = (
    _LOCAL_MODEL_DIR
    if os.path.isdir(_LOCAL_MODEL_DIR)
    else "cardiffnlp/twitter-xlm-roberta-base-sentiment"
)

# Messages that should never be scored (system notifications, deleted/media placeholders)
_SKIP_VALUES = {
    "<Media omitted>",
    "This message was deleted",
    "",
}


@lru_cache(maxsize=1)
def _get_pipeline():
    """
    Loads the model once and caches it (lru_cache keeps it warm across calls,
    important for a Streamlit app that reruns the script on every interaction).
    """
    from transformers import pipeline

    return pipeline(
        "sentiment-analysis",
        model=MODEL_NAME,
        tokenizer=MODEL_NAME,
        truncation=True,
        max_length=512,
    )


def _clean_for_scoring(df: pd.DataFrame) -> pd.DataFrame:
    """Filters out rows that shouldn't be sentiment-scored."""
    mask = (
        (df["user"] != "group_notification")
        & (~df["message"].str.strip().isin(_SKIP_VALUES))
        & (df["message"].str.strip().str.len() > 0)
    )
    return df[mask]


def add_sentiment(df: pd.DataFrame, batch_size: int = 32) -> pd.DataFrame:
    """
    Adds two columns to df:
        - sentiment_label : 'positive' | 'neutral' | 'negative'
        - sentiment_score : model confidence for that label (0 to 1)

    Rows that are system notifications, media placeholders, or empty get
    sentiment_label = 'not_scored' and sentiment_score = None.
    """
    df = df.copy()
    df["sentiment_label"] = "not_scored"
    df["sentiment_score"] = pd.NA

    scorable = _clean_for_scoring(df)

    if scorable.empty:
        return df

    clf = _get_pipeline()

    messages = scorable["message"].tolist()
    labels = []
    scores = []

    for i in range(0, len(messages), batch_size):
        batch = messages[i:i + batch_size]
        results = clf(batch)
        for r in results:
            labels.append(r["label"].lower())
            scores.append(round(r["score"], 4))

    df.loc[scorable.index, "sentiment_label"] = labels
    df.loc[scorable.index, "sentiment_score"] = scores

    return df


# --------------------------------------------------
# Aggregation helpers — for your charts/UI layer
# --------------------------------------------------

def sentiment_over_time(df: pd.DataFrame) -> pd.DataFrame:
    """
    Daily sentiment counts, ready to feed into a line chart.
    Columns: only_date, positive, neutral, negative
    """
    scored = df[df["sentiment_label"] != "not_scored"]
    pivot = (
        scored.groupby(["only_date", "sentiment_label"])
        .size()
        .unstack(fill_value=0)
        .reset_index()
    )
    for col in ["positive", "neutral", "negative"]:
        if col not in pivot.columns:
            pivot[col] = 0
    return pivot[["only_date", "positive", "neutral", "negative"]]


def sentiment_by_user(df: pd.DataFrame) -> pd.DataFrame:
    """
    Per-user sentiment breakdown + a net score to rank
    'most positive' / 'most negative' participants.
    Net score = (positive_count - negative_count) / total_scored_messages
    """
    scored = df[
        (df["sentiment_label"] != "not_scored")
        & (df["user"] != "group_notification")
    ]

    pivot = (
        scored.groupby(["user", "sentiment_label"])
        .size()
        .unstack(fill_value=0)
        .reset_index()
    )
    for col in ["positive", "neutral", "negative"]:
        if col not in pivot.columns:
            pivot[col] = 0

    pivot["total"] = pivot["positive"] + pivot["neutral"] + pivot["negative"]
    pivot["net_sentiment"] = (
        (pivot["positive"] - pivot["negative"]) / pivot["total"].replace(0, pd.NA)
    ).round(3)

    return pivot.sort_values("net_sentiment", ascending=False)


def most_positive_negative_day(df: pd.DataFrame):
    """
    Returns (most_positive_day, most_negative_day) based on net sentiment per day.
    Useful for flagging 'heated' days in the group.
    """
    timeline = sentiment_over_time(df)
    timeline["net"] = timeline["positive"] - timeline["negative"]

    if timeline.empty:
        return None, None

    most_positive = timeline.loc[timeline["net"].idxmax(), "only_date"]
    most_negative = timeline.loc[timeline["net"].idxmin(), "only_date"]
    return most_positive, most_negative
