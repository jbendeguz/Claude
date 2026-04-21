from flask import Flask, render_template, jsonify
import yfinance as yf
from datetime import datetime, timedelta

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/prices")
def get_prices():
    end = datetime.now()
    start = end - timedelta(days=60)

    wti = yf.Ticker("CL=F")
    brent = yf.Ticker("BZ=F")

    wti_hist = wti.history(start=start, end=end)
    brent_hist = brent.history(start=start, end=end)

    def extract(hist):
        if hist.empty:
            return {"current": 0, "change": 0, "change_abs": 0, "high": 0, "low": 0, "volume": 0, "history": []}
        current = round(hist["Close"].iloc[-1], 2)
        prev = round(hist["Close"].iloc[-2], 2) if len(hist) > 1 else current
        change = round(((current - prev) / prev) * 100, 2) if prev else 0
        change_abs = round(current - prev, 2)
        high = round(hist["High"].iloc[-1], 2)
        low = round(hist["Low"].iloc[-1], 2)
        volume = int(hist["Volume"].iloc[-1]) if "Volume" in hist else 0
        history = [
            {"date": str(idx.date()), "open": round(row["Open"], 2), "close": round(row["Close"], 2),
             "high": round(row["High"], 2), "low": round(row["Low"], 2)}
            for idx, row in hist.tail(30).iterrows()
        ]
        return {"current": current, "change": change, "change_abs": change_abs,
                "high": high, "low": low, "volume": volume, "history": history}

    return jsonify({
        "wti": extract(wti_hist),
        "brent": extract(brent_hist),
        "updated_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
