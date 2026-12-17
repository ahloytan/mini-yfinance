import math
from curl_cffi import requests
from ._variables import *
import yfinance as yf


def send_message(chat_id, text, reply_markup = None):
    payload = {"chat_id": chat_id, "text": text}
    if reply_markup:
        payload["reply_markup"] = reply_markup
    else:
        payload["parse_mode"] = "HTML"
        
    requests.post(telegram_url, json=payload)

def get_main_menu():
    return {
        "keyboard": [
            [{"text": "/fng"}, {"text": "/info cspx"}, {"text": "/strategy"}]
        ],
        "resize_keyboard": True,
        "is_persistent": True
    }

def get_fng_data():
    response = requests.get(cnn_fng_url, headers=headers).json()

    fear_and_greed = response["fear_and_greed"]
    score = math.ceil(fear_and_greed["score"])
    sentiment = ""
    if score <= 25:
        emoji = "🔴"
        sentiment = "Extreme Fear"
    elif score <= 49:
        emoji = "🟠"
        sentiment = "Fear"
    elif score == 50:
        emoji = "🟡"
        sentiment = "Neutral"
    elif score <= 75:
        emoji = "🟢"
        sentiment = "Greed"
    else:
        emoji = "🚀"
        sentiment = "Extreme Greed"

    previous_close = math.ceil(fear_and_greed["previous_close"])
    previous_1_week = math.ceil(fear_and_greed["previous_1_week"])
    previous_1_month = math.ceil(fear_and_greed["previous_1_month"])

    return (
        f"Fear & Greed: <b>{score} ({sentiment}) {emoji}</b>\n"
        f"Prev close: <b>{previous_close}</b>\n"
        f"1 week: <b>{previous_1_week}</b>\n"
        f"1 month: <b>{previous_1_month}</b>\n"
    )

def get_stock_info(stock):
    ticker_raw = stock.strip().upper()
    ticker = tickers_map.get(ticker_raw, ticker_raw)
    response = yf.Ticker(ticker)
    hist = response.history(period="1y")
    if hist.empty:
            return f"No data found for {ticker_raw} ({ticker})"

    current_price = hist["Close"].iloc[-1]
    prev_close = hist["Close"].iloc[-2]
    daily_change_pct = ((current_price - prev_close) / prev_close) * 100

    high_52w = hist["High"].max()
    high_52w_date = hist["High"].idxmax().strftime("%d %b")
    low_52w = hist["Low"].min()
    from_high_pct = ((current_price - high_52w) / high_52w) * 100

    emoji = "🟢"
    if from_high_pct < -20:
        emoji = "🔴"
    elif from_high_pct < -10:
        emoji = "🟠"
    elif from_high_pct < -5:
        emoji = "🟡"

    return (
        f"<b>{ticker_raw}</b>\n\n"
        f"Price: <b>{current_price:.2f} ({daily_change_pct:+.1f}%)</b>\n"
        f"52w high: <b>{high_52w:.2f} ({high_52w_date})</b>\n"
        f"52w low: <b>{low_52w:.2f}</b>\n"
        f"From high: <b>{from_high_pct:.1f}%</b> {emoji}"
    )