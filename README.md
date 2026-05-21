# 📈 Stock Market Sentiment Analyser

An AI-powered web app that fetches the latest news about any stock and analyses market sentiment as **Bullish**, **Bearish**, or **Neutral** using **Google Gemini**.

---

## 🚀 Features

- 🔍 Search any stock by ticker (AAPL, TSLA, TCS.NS, RELIANCE.NS, etc.)
- 📰 Fetches live news headlines via Google News RSS
- 📊 Real-time stock price snapshot via Yahoo Finance
- 🤖 AI sentiment analysis (Bullish / Bearish / Neutral) powered by Gemini 1.5 Flash
- 🎯 Confidence level + key factors + risk note in every analysis
- 🌏 Supports both US stocks and Indian NSE stocks

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Frontend / UI | Streamlit |
| LLM | Google Gemini 1.5 Flash |
| Stock Data | yfinance (Yahoo Finance) |
| News | Google News RSS via feedparser |
| Language | Python 3.9+ |

---

## ⚙️ Setup & Run

### 1. Clone the repository
```bash
git clone https://github.com/kartik758/stock-sentiment-analyser.git
cd stock-sentiment-analyser
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Get a free Gemini API key
- Visit [Google AI Studio](https://aistudio.google.com/app/apikey)
- Sign in and click **Create API Key**

### 4. Run the app
```bash
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501), paste your API key in the sidebar, type a ticker and click **Analyse**!

---

## 📸 How It Works

1. User enters a ticker (e.g. `TSLA`) → price data fetched from **Yahoo Finance**
2. Latest news headlines scraped from **Google News RSS**
3. Headlines sent to **Gemini 1.5 Flash** with a structured analysis prompt
4. Gemini returns verdict, confidence, key factors, and risk note
5. Results rendered with color-coded sentiment banner in **Streamlit**

---

## 📁 Project Structure

```
stock-sentiment-analyser/
├── app.py            # Main Streamlit application
├── requirements.txt  # Python dependencies
└── README.md         # Project documentation
```

---

## 🙋 Author

**Kartik** — B.Tech CS & AI/ML | [LinkedIn](https://www.linkedin.com/in/kartik23-1a56b129a) | [GitHub](https://github.com/kartik758)

---

## ⚠️ Disclaimer

This tool is for **educational purposes only** and does not constitute financial advice.

---

## 📄 License

MIT License — free to use and modify.
