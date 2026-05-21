"""
Stock Market Sentiment Analyser — Powered by Google Gemini
------------------------------------------------------------
Enter any stock ticker (e.g. TSLA, AAPL, RELIANCE.NS) and get:
  • Recent news headlines fetched live
  • AI-powered sentiment analysis (Bullish / Bearish / Neutral)
  • Price snapshot from Yahoo Finance
  • A summary verdict with reasoning

Author : Kartik
Tech   : Streamlit · yfinance · feedparser · Google Generative AI (Gemini)
"""

import streamlit as st
import google.generativeai as genai
import yfinance as yf
import feedparser
import datetime

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Stock Sentiment Analyser",
    page_icon="📈",
    layout="centered",
)

st.title("📈 Stock Market Sentiment Analyser")
st.markdown("Enter a stock ticker to get **AI-powered sentiment analysis** based on latest news.")

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("⚙️ Configuration")
    api_key = st.text_input(
        "Google Gemini API Key",
        type="password",
        help="Free key at https://aistudio.google.com/app/apikey",
    )
    st.markdown("---")
    st.markdown("**Example tickers:**")
    st.markdown("- `AAPL` — Apple\n- `TSLA` — Tesla\n- `GOOGL` — Google\n- `RELIANCE.NS` — Reliance (NSE)\n- `TCS.NS` — TCS (NSE)")
    st.markdown("---")
    num_articles = st.slider("Number of news articles to analyse", 3, 10, 5)

# ── Helpers ───────────────────────────────────────────────────────────────────
def fetch_stock_info(ticker: str):
    """Fetch current stock price and basic info from Yahoo Finance."""
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        hist = stock.history(period="5d")
        if hist.empty:
            return None, None
        current_price = hist["Close"].iloc[-1]
        prev_price    = hist["Close"].iloc[-2] if len(hist) > 1 else current_price
        change_pct    = ((current_price - prev_price) / prev_price) * 100
        return info, {"price": current_price, "change_pct": change_pct, "history": hist}
    except Exception as e:
        return None, None

def fetch_news_headlines(ticker: str, company_name: str, n: int = 5):
    """Fetch recent news headlines via Google News RSS."""
    query = company_name if company_name else ticker
    url   = f"https://news.google.com/rss/search?q={query}+stock&hl=en-US&gl=US&ceid=US:en"
    feed  = feedparser.parse(url)
    headlines = []
    for entry in feed.entries[:n]:
        headlines.append({
            "title":     entry.title,
            "published": entry.get("published", "N/A"),
            "link":      entry.link,
        })
    return headlines

def analyse_sentiment(api_key: str, ticker: str, company: str, headlines: list):
    """Use Gemini to analyse sentiment from headlines."""
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-1.5-flash")

    headlines_text = "\n".join([f"- {h['title']}" for h in headlines])

    prompt = f"""You are a financial analyst. Analyse the following recent news headlines about {company} ({ticker}) 
and provide a sentiment analysis.

Headlines:
{headlines_text}

Respond in this exact format:
VERDICT: [BULLISH / BEARISH / NEUTRAL]
CONFIDENCE: [HIGH / MEDIUM / LOW]
SUMMARY: [2-3 sentence summary of what the news suggests about the stock]
KEY_FACTORS:
- [factor 1]
- [factor 2]
- [factor 3]
RISK_NOTE: [One sentence about what investors should watch out for]"""

    response = model.generate_content(prompt)
    return response.text

def parse_verdict(text: str):
    """Extract the verdict from Gemini's response."""
    for line in text.splitlines():
        if line.startswith("VERDICT:"):
            v = line.replace("VERDICT:", "").strip().upper()
            if "BULLISH" in v:   return "BULLISH",  "🟢", "#22c55e"
            if "BEARISH" in v:   return "BEARISH",  "🔴", "#ef4444"
            return "NEUTRAL", "🟡", "#eab308"
    return "NEUTRAL", "🟡", "#eab308"

# ── Main UI ───────────────────────────────────────────────────────────────────
col1, col2 = st.columns([3, 1])
with col1:
    ticker_input = st.text_input("🔍 Enter Stock Ticker", placeholder="e.g. AAPL, TSLA, TCS.NS").upper().strip()
with col2:
    st.markdown("<br>", unsafe_allow_html=True)
    analyse_btn = st.button("Analyse", use_container_width=True, type="primary")

if analyse_btn and ticker_input:
    if not api_key:
        st.error("⚠️ Please enter your Gemini API key in the sidebar.")
    else:
        # ── Stock price snapshot ──────────────────────────────────────────────
        with st.spinner(f"Fetching data for {ticker_input}..."):
            info, price_data = fetch_stock_info(ticker_input)

        if price_data is None:
            st.error(f"❌ Could not find stock data for **{ticker_input}**. Check the ticker symbol.")
        else:
            company_name = info.get("longName", ticker_input) if info else ticker_input

            # Price card
            st.markdown("---")
            st.subheader(f"🏢 {company_name}  `{ticker_input}`")

            price   = price_data["price"]
            chg     = price_data["change_pct"]
            chg_str = f"+{chg:.2f}%" if chg >= 0 else f"{chg:.2f}%"
            color   = "#22c55e" if chg >= 0 else "#ef4444"

            m1, m2, m3 = st.columns(3)
            m1.metric("Current Price", f"${price:.2f}" if "." not in ticker_input else f"₹{price:.2f}")
            m2.metric("Day Change", chg_str, delta=chg_str)
            sector   = info.get("sector", "N/A") if info else "N/A"
            m3.metric("Sector", sector)

            # ── Fetch news ────────────────────────────────────────────────────
            st.markdown("---")
            st.subheader("📰 Latest News Headlines")
            with st.spinner("Fetching latest news..."):
                headlines = fetch_news_headlines(ticker_input, company_name, num_articles)

            if not headlines:
                st.warning("No recent news found.")
            else:
                for i, h in enumerate(headlines, 1):
                    st.markdown(f"**{i}.** [{h['title']}]({h['link']})  \n<small>🕒 {h['published']}</small>", unsafe_allow_html=True)

                # ── AI Sentiment ──────────────────────────────────────────────
                st.markdown("---")
                st.subheader("🤖 AI Sentiment Analysis")
                with st.spinner("Analysing sentiment with Gemini..."):
                    try:
                        result   = analyse_sentiment(api_key, ticker_input, company_name, headlines)
                        verdict, emoji, vcolor = parse_verdict(result)

                        # Verdict banner
                        st.markdown(
                            f"<div style='background:{vcolor}22; border-left:5px solid {vcolor}; "
                            f"padding:16px; border-radius:8px; margin-bottom:16px;'>"
                            f"<h2 style='color:{vcolor}; margin:0;'>{emoji} {verdict}</h2></div>",
                            unsafe_allow_html=True,
                        )

                        # Full analysis
                        with st.expander("📋 Full Analysis", expanded=True):
                            for line in result.splitlines():
                                if line.startswith("VERDICT:"):
                                    continue
                                elif line.startswith("SUMMARY:"):
                                    st.markdown("**📝 Summary**")
                                    st.markdown(line.replace("SUMMARY:", "").strip())
                                elif line.startswith("CONFIDENCE:"):
                                    st.markdown(f"**🎯 Confidence:** {line.replace('CONFIDENCE:', '').strip()}")
                                elif line.startswith("KEY_FACTORS:"):
                                    st.markdown("**🔑 Key Factors**")
                                elif line.startswith("RISK_NOTE:"):
                                    st.markdown("**⚠️ Risk Note**")
                                    st.markdown(line.replace("RISK_NOTE:", "").strip())
                                elif line.strip().startswith("-"):
                                    st.markdown(line)

                    except Exception as e:
                        st.error(f"Gemini error: {e}")

elif analyse_btn and not ticker_input:
    st.warning("Please enter a stock ticker first.")

# ── Disclaimer ────────────────────────────────────────────────────────────────
st.markdown("---")
st.caption("⚠️ This tool is for educational purposes only and does not constitute financial advice. Always do your own research before investing.")
st.markdown(
    "<p style='text-align:center; color:grey;'>Built by Kartik · Powered by Google Gemini, yfinance & Streamlit</p>",
    unsafe_allow_html=True,
)
