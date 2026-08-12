"""
MarketPulse - Day 6, Part A: Anomaly Detection
Replaces Day 5's fixed 2% threshold with a proper unsupervised ML model
(Isolation Forest) that learns what "normal" price/volume behavior looks like
and flags points that don't fit - without a manually picked cutoff.
"""

import pandas as pd
from sklearn.ensemble import IsolationForest

DATA_DIR = "data"
TICKERS = ["NVDA", "TSLA", "AAPL"]


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Turn raw price data into features the model can learn from.
    Isolation Forest needs numeric inputs that describe 'behavior', not just
    raw prices - so we compute daily % change and volume change instead of
    using Close/Volume directly (raw price level isn't itself anomalous).
    """
    df = df.copy()
    df["pct_change"] = df["Close"].pct_change() * 100
    df["volume_change"] = df["Volume"].pct_change() * 100
    df = df.dropna()  # first row has no "previous day" to compare to
    return df


def detect_anomalies(ticker: str, contamination: float = 0.1):
    """
    contamination: expected proportion of anomalies in the data (0.1 = ~10%).
    This is the one parameter we do choose manually - it reflects how strict
    we want the model to be, similar to a sensitivity setting.
    """
    path = f"{DATA_DIR}/price_{ticker}.csv"
    df = pd.read_csv(path)
    df = build_features(df)

    if len(df) < 5:
        print(f"Not enough data points for {ticker} to detect anomalies.")
        return df

    features = df[["pct_change", "volume_change"]]

    model = IsolationForest(contamination=contamination, random_state=42)
    df["anomaly"] = model.fit_predict(features)
    # IsolationForest returns -1 for anomalies, 1 for normal points
    df["is_anomaly"] = df["anomaly"] == -1

    return df


def main():
    for ticker in TICKERS:
        print(f"\n=== {ticker} ===")
        df = detect_anomalies(ticker)

        anomalies = df[df["is_anomaly"]]
        if anomalies.empty:
            print("No anomalies detected.")
        else:
            for _, row in anomalies.iterrows():
                print(
                    f"  ANOMALY on {row['Date']}: "
                    f"price change {row['pct_change']:+.2f}%, "
                    f"volume change {row['volume_change']:+.2f}%"
                )


if __name__ == "__main__":
    main()
