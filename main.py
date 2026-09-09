import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import feedparser
import re
from datetime import datetime
from urllib.parse import quote

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

TICKER_LIST = [
    "AAPL", "MSFT", "GOOGL", "GOOG", "AMZN", "TSLA", "NVDA", "META", "NFLX", "INTC", "AMD",
    "ORCL", "ADBE", "CRM", "AVGO", "QCOM", "TXN", "MU", "AMAT", "LRCX", "KLAC", "MRVL",
    "SNPS", "CDNS", "FTNT", "PANW", "CRWD", "ZS", "OKTA", "DDOG", "NET", "SNOW",
    "BA", "IBM", "PYPL", "UBER", "LYFT", "DIS", "NKE", "SBUX", "HD", "LOW", "TGT", "COST",
    "PEP", "KO", "MCD", "JPM", "BAC", "WFC", "C", "GS", "MS", "WMT", "T", "VZ", "PFE",
    "JNJ", "UNH", "CVS", "ABBV", "MRK", "LLY", "BMY", "GILD", "AMGN", "CVX", "XOM", "COP",
    "SLB", "HAL", "OXY", "EOG", "PSX", "VLO", "MPC", "KMI", "EPD", "ET", "WMB", "ENPH",
    "SEDG", "FSLR", "PLUG", "BE", "QS", "LCID", "RIVN", "F", "GM", "STLA", "TM", "HMC",
    "V", "MA", "AXP", "BRK-A", "BRK-B", "BLK", "SCHW", "SPGI", "ICE", "CME", "NDAQ", "CBOE",
    "COF", "DFS", "SYF", "ALLY", "SOFI", "AFRM", "SQ", "HOOD", "COIN",
    "MRNA", "BNTX", "REGN", "VRTX", "BIIB", "ILMN", "ISRG", "DXCM", "EW",
    "SYK", "BSX", "MDT", "ABT", "TMO", "DHR", "A", "BDX", "BAX", "ZBH", "HOLX",
    "TJX", "ROST", "DG", "DLTR", "BBY", "EBAY",
    "ETSY", "WAYFAIR", "CHWY", "PETS", "LULU", "ADDYY", "DECK", "CROX",
    "PARA", "WBD", "CMCSA", "TMUS", "S", "CHTR", "DISH",
    "ROKU", "SPOT", "RBLX", "U", "MTCH", "BMBL", "SNAP", "PINS", "YELP",
    "NEE", "DUK", "SO", "D", "EXC", "AEP", "XEL", "PEG", "SRE", "PCG", "ED", "ETR",
    "WEC", "ES", "FE", "AES", "NRG", "VST", "CEG", "CNP", "CMS", "DTE", "NI", "LNT",
    "AMT", "PLD", "CCI", "EQIX", "PSA", "EXR", "AVB", "EQR", "UDR", "CPT", "MAA", "ESS",
    "WELL", "VTR", "PEAK", "DOC", "HR", "BXP", "KIM", "REG", "FRT", "SPG", "MAC",
    "SPY", "QQQ", "DIA", "IWM", "VTI", "VOO", "VEA", "VWO", "EFA", "EEM", "GLD", "SLV",
    "TLT", "IEF", "LQD", "HYG", "JNK", "XLF", "XLK", "XLE", "XLV", "XLI", "XLP", "XLU",
    "MSTR", "RIOT", "MARA", "HUT", "BITF", "CAN", "HIVE", "ARBK", "BTBT",
    "BABA", "JD", "PDD", "BIDU", "NTES", "TME", "BILI", "IQ", "VIPS", "WB", "DIDI",
    "NIO", "XPEV", "LI", "BYD", "TSM", "UMC", "ASX", "ASML",
    "RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS", "HINDUNILVR.NS",
    "BHARTIARTL.NS", "KOTAKBANK.NS", "ITC.NS", "LT.NS", "HDFC.NS", "AXISBANK.NS",
    "MARUTI.NS", "BAJFINANCE.NS", "NTPC.NS", "SBIN.NS", "SUNPHARMA.NS", "ULTRACEMCO.NS",
    "WIPRO.NS", "HCLTECH.NS", "M&M.NS", "POWERGRID.NS", "TITAN.NS", "ONGC.NS",
    "ASIANPAINT.NS", "HDFCAMC.NS", "DRREDDY.NS", "DIVISLAB.NS", "TATAMOTORS.NS",
    "CIPLA.NS", "INDUSINDBK.NS", "HDFCLIFE.NS", "BAJAJ-AUTO.NS", "SHREECEM.NS",
    "MARICO.NS", "NESTLEIND.NS", "ADANIGREEN.NS", "BAJAJFINSV.NS", "TATACONSUM.NS",
    "BRITANNIA.NS", "MOTHERSUMI.NS", "GAIL.NS", "HINDALCO.NS", "IOC.NS", "COALINDIA.NS",
    "TECHM.NS", "HEROMOTOCO.NS", "EICHERMOT.NS", "BPCL.NS", "JSWSTEEL.NS", "TATASTEEL.NS",
    "ADANIPORTS.NS", "GODREJCP.NS", "DABUR.NS", "COLPAL.NS", "PIDILITIND.NS", "BERGEPAINT.NS",
    "SAP", "ADYEN.AS", "SHOP.TO", "NVO", "UL", "NESN.SW", "ROCHE.SW", "NOVN.SW",
    "MC.PA", "LVMH.PA", "OR.PA", "SAN.PA", "TTE.PA", "AIR.PA", "BN.PA", "CAP.PA",
    "VALE", "ITUB", "BBD", "PBR", "ABEV", "SID", "UGP", "ERJ", "AZUL", "GOL",
    "KB", "LPL", "SHG", "SNP", "PTR", "CEO", "CHL", "CHU", "LFC", "ACH",
    "GDX", "GDXJ", "SIL", "PALL", "PPLT", "DBA", "DBC", "USO", "UNG",
    "FCX", "NEM", "GOLD", "AEM", "KGC", "AU", "EGO", "HMY", "PAAS", "CDE", "HL",
    "TLRY", "CGC", "ACB", "CRON", "HEXO", "OGI", "SNDL", "CURLF", "GTBIF", "TCNNF",
    "GRAB", "ABNB", "DASH",
    "PLTR", "ZM", "PTON", "NKLA", "SPCE", "OPEN", "WISH", "CLOV", "AMC", "GME",
]

COMPANY_NAMES = {
    "AAPL": "Apple Inc", "MSFT": "Microsoft Corporation", "GOOGL": "Alphabet Inc",
    "GOOG": "Alphabet Inc", "AMZN": "Amazon.com Inc", "TSLA": "Tesla Inc",
    "NVDA": "NVIDIA Corporation", "META": "Meta Platforms Inc", "NFLX": "Netflix Inc",
    "INTC": "Intel Corporation", "AMD": "Advanced Micro Devices",
    "ORCL": "Oracle Corporation", "ADBE": "Adobe Inc", "CRM": "Salesforce Inc",
    "AVGO": "Broadcom Inc", "QCOM": "Qualcomm Incorporated",
    "TXN": "Texas Instruments", "MU": "Micron Technology",
    "AMAT": "Applied Materials", "LRCX": "Lam Research",
    "BA": "Boeing Company", "IBM": "International Business Machines",
    "PYPL": "PayPal Holdings", "UBER": "Uber Technologies", "LYFT": "Lyft Inc",
    "DIS": "Walt Disney Company", "NKE": "Nike Inc", "SBUX": "Starbucks Corporation",
    "HD": "Home Depot", "LOW": "Lowe's Companies", "TGT": "Target Corporation",
    "COST": "Costco Wholesale", "PEP": "PepsiCo Inc", "KO": "Coca-Cola Company",
    "MCD": "McDonald's Corporation", "JPM": "JPMorgan Chase",
    "BAC": "Bank of America", "WFC": "Wells Fargo", "C": "Citigroup Inc",
    "GS": "Goldman Sachs", "MS": "Morgan Stanley", "WMT": "Walmart Inc",
    "T": "AT&T Inc", "VZ": "Verizon Communications", "PFE": "Pfizer Inc",
    "JNJ": "Johnson & Johnson", "UNH": "UnitedHealth Group", "CVS": "CVS Health",
    "ABBV": "AbbVie Inc", "MRK": "Merck & Co", "LLY": "Eli Lilly",
    "BMY": "Bristol Myers Squibb", "GILD": "Gilead Sciences", "AMGN": "Amgen Inc",
    "CVX": "Chevron Corporation", "XOM": "Exxon Mobil", "V": "Visa Inc",
    "MA": "Mastercard Inc", "COIN": "Coinbase Global", "HOOD": "Robinhood Markets",
    "RIVN": "Rivian Automotive", "LCID": "Lucid Group", "F": "Ford Motor Company",
    "GM": "General Motors", "BABA": "Alibaba Group", "JD": "JD.com Inc",
    "PDD": "PDD Holdings", "BIDU": "Baidu Inc", "NIO": "NIO Inc",
    "XPEV": "XPeng Inc", "LI": "Li Auto Inc", "TSM": "Taiwan Semiconductor",
}

DATA_TYPES = ["OHLC", "Open", "High", "Low", "Close", "Volume"]
TIME_PERIODS = ["7d", "1mo", "6mo", "1y", "2y", "5y", "max"]

# ---------------------------------------------------------------------------
# Streamlit page configuration
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="Stock Market Viewer",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
    .stApp { background-color: #0e1117; }
    [data-testid="stSidebar"] { background-color: #0e1117; }
    .stButton > button {
        background-color: #1a1a2e; color: #ffffff; border: 1px solid #333;
        border-radius: 8px; padding: 0.5rem 1.5rem; font-weight: 600;
        transition: background-color 0.2s;
    }
    .stButton > button:hover { background-color: #16213e; border-color: #555; }
    .block-container { padding-top: 2rem; }
    div[data-testid="stMetric"] {
        background-color: #1a1a2e; border-radius: 10px; padding: 12px;
        border: 1px solid #333;
    }
    .news-card {
        border: 1px solid #333; border-radius: 10px; padding: 18px;
        margin-bottom: 14px; background-color: #1a1a2e;
    }
    .news-card a { color: #4CAF50; text-decoration: none; font-weight: 600; font-size: 1.05em; }
    .news-card a:hover { text-decoration: underline; }
    .news-meta { color: #888; font-size: 0.85em; margin-bottom: 8px; }
    .news-desc { color: #ccc; font-size: 0.95em; margin-bottom: 8px; }
    .news-readmore a { color: #2196F3; text-decoration: underline; font-size: 0.9em; }
    .stTabs [data-baseweb="tab-list"] { gap: 2px; }
    .stTabs [data-baseweb="tab"] {
        padding: 10px 24px; background-color: #1a1a2e; border-radius: 8px 8px 0 0;
        color: #aaa; font-weight: 600;
    }
    .stTabs [aria-selected="true"] { background-color: #16213e; color: #fff; }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Session state initialisation
# ---------------------------------------------------------------------------

if "page" not in st.session_state:
    st.session_state.page = "home"
if "stock_seen" not in st.session_state:
    st.session_state.stock_seen = {}
if "portfolio" not in st.session_state:
    st.session_state.portfolio = {}

# ---------------------------------------------------------------------------
# Navigation helpers
# ---------------------------------------------------------------------------


def navigate(page: str, **kwargs):
    st.session_state.page = page
    for key, val in kwargs.items():
        st.session_state[key] = val
    st.rerun()


# ---------------------------------------------------------------------------
# Data / business logic helpers
# ---------------------------------------------------------------------------


def get_company_name(ticker: str) -> str:
    return COMPANY_NAMES.get(ticker, ticker)


def get_stock_info(ticker: str) -> dict:
    cache_key = f"info_{ticker}"
    if cache_key not in st.session_state:
        try:
            stock = yf.Ticker(ticker)
            st.session_state[cache_key] = stock.info
        except Exception:
            st.session_state[cache_key] = {}
    return st.session_state[cache_key]


def get_stock_history(ticker: str, period: str) -> pd.DataFrame:
    cache_key = f"hist_{ticker}_{period}"
    if cache_key not in st.session_state:
        try:
            stock = yf.Ticker(ticker)
            df = stock.history(period=period)
            df.index.name = "Date"
            st.session_state[cache_key] = df
        except Exception:
            st.session_state[cache_key] = pd.DataFrame()
    return st.session_state[cache_key]


def get_stock_financials(ticker: str):
    cache_key = f"fin_{ticker}"
    if cache_key not in st.session_state:
        try:
            stock = yf.Ticker(ticker)
            st.session_state[cache_key] = {
                "income": stock.financials,
                "balance": stock.balance_sheet,
                "cashflow": stock.cashflow,
            }
        except Exception:
            st.session_state[cache_key] = {"income": pd.DataFrame(),
                                             "balance": pd.DataFrame(),
                                             "cashflow": pd.DataFrame()}
    return st.session_state[cache_key]


def clean_description(description: str) -> str:
    if not description:
        return ""
    text = re.sub(r"<[^>]+>", "", description)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:300] + "..." if len(text) > 300 else text


def get_source_name(feed_url: str) -> str:
    url_lower = feed_url.lower()
    mapping = [
        ("yahoo", "Yahoo Finance"), ("reuters", "Reuters"),
        ("bloomberg", "Bloomberg"), ("cnbc", "CNBC"),
        ("marketwatch", "MarketWatch"), ("seekingalpha", "Seeking Alpha"),
        ("cnn", "CNN Business"),
    ]
    for key, name in mapping:
        if key in url_lower:
            return name
    if "wsj" in url_lower or "dj.com" in url_lower:
        return "Wall Street Journal"
    return "Financial News"


def is_relevant_news(title: str, description: str, company_name: str, ticker: str) -> bool:
    text = f"{title} {description}".lower()
    keywords = [ticker.lower(), company_name.lower()]
    words = company_name.lower().split()
    if len(words) > 1:
        keywords.extend(words)
    return any(kw in text for kw in keywords)


def remove_duplicates(articles: list) -> list:
    seen = set()
    unique = []
    for article in articles:
        title = article.get("title", "").lower()
        if title and title not in seen:
            seen.add(title)
            unique.append(article)
    return unique


def fetch_news_from_feeds(company_name: str, ticker: str) -> list:
    try:
        all_articles = []
        rss_feeds = [
            f"https://feeds.finance.yahoo.com/rss/2.0/headline?s={ticker}&region=US&lang=en-US",
            f"https://finance.yahoo.com/rss/headline?s={ticker}",
            "https://feeds.a.dj.com/rss/RSSMarketsMain.xml",
            "https://feeds.reuters.com/reuters/businessNews",
            "https://rss.cnn.com/rss/money_latest.rss",
            "https://feeds.bloomberg.com/markets/news.rss",
            "https://www.cnbc.com/id/100003114/device/rss/rss.html",
            "https://feeds.marketwatch.com/marketwatch/marketpulse/",
            (f"https://seekingalpha.com/api/sa/combined/{ticker}.xml"
             if ticker != "AAPL"
             else "https://seekingalpha.com/api/sa/combined/AAPL.xml"),
        ]
        for feed_url in rss_feeds:
            try:
                feed = feedparser.parse(feed_url)
                for entry in feed.entries[:5]:
                    title = entry.get("title", "")
                    description = entry.get("description", "") or entry.get("summary", "")
                    link = entry.get("link", "")
                    published = entry.get("published", "")
                    if is_relevant_news(title, description, company_name, ticker):
                        all_articles.append({
                            "title": title,
                            "description": clean_description(description),
                            "url": link,
                            "source": {"name": get_source_name(feed_url)},
                            "publishedAt": published,
                        })
            except Exception:
                continue
        return remove_duplicates(all_articles)[:10]
    except Exception:
        return fetch_google_news(company_name, ticker)


def fetch_google_news(company_name: str, ticker: str) -> list:
    try:
        all_articles = []
        search_terms = [
            f"{company_name} stock",
            f"{ticker} earnings",
            f"{ticker} news",
            f"{company_name} financial",
        ]
        for term in search_terms:
            try:
                encoded = quote(term)
                url = f"https://news.google.com/rss/search?q={encoded}&hl=en-US&gl=US&ceid=US:en"
                feed = feedparser.parse(url)
                for entry in feed.entries[:3]:
                    title = entry.get("title", "")
                    description = entry.get("description", "") or entry.get("summary", "")
                    link = entry.get("link", "")
                    published = entry.get("published", "")
                    source = entry.get("source", {}).get("title", "Google News")
                    all_articles.append({
                        "title": title,
                        "description": clean_description(description),
                        "url": link,
                        "source": {"name": source},
                        "publishedAt": published,
                    })
            except Exception:
                continue
        return remove_duplicates(all_articles)[:10]
    except Exception:
        return fetch_yahoo_finance_news(ticker)


def fetch_yahoo_finance_news(ticker: str) -> list:
    try:
        all_articles = []
        yahoo_urls = [
            f"https://feeds.finance.yahoo.com/rss/2.0/headline?s={ticker}&region=US&lang=en-US",
            "https://feeds.finance.yahoo.com/rss/2.0/headline?s=^GSPC&region=US&lang=en-US",
        ]
        for url in yahoo_urls:
            try:
                feed = feedparser.parse(url)
                for entry in feed.entries[:5]:
                    title = entry.get("title", "")
                    description = entry.get("description", "") or entry.get("summary", "")
                    link = entry.get("link", "")
                    published = entry.get("published", "")
                    all_articles.append({
                        "title": title,
                        "description": clean_description(description),
                        "url": link,
                        "source": {"name": "Yahoo Finance"},
                        "publishedAt": published,
                    })
            except Exception:
                continue
        return remove_duplicates(all_articles)[:10]
    except Exception:
        return []


def format_published(published: str) -> str:
    if not published:
        return ""
    try:
        if "GMT" in published or "UTC" in published:
            published = published.split(",")[1].strip() if "," in published else published
            published = published.split(" GMT")[0].strip() if " GMT" in published else published
            published = published.split(" UTC")[0].strip() if " UTC" in published else published
        else:
            pub_date = datetime.fromisoformat(published.replace("Z", "+00:00"))
            published = pub_date.strftime("%Y-%m-%d %H:%M")
    except Exception:
        published = published[:16] if len(published) > 16 else published
    return published


def format_large_number(value):
    if value is None or value == "N/A":
        return "N/A"
    try:
        value = float(value)
        if abs(value) >= 1e12:
            return f"${value / 1e12:,.2f}T"
        if abs(value) >= 1e9:
            return f"${value / 1e9:,.2f}B"
        if abs(value) >= 1e6:
            return f"${value / 1e6:,.2f}M"
        return f"{value:,.2f}"
    except (TypeError, ValueError):
        return str(value)


# ---------------------------------------------------------------------------
# Page renderers
# ---------------------------------------------------------------------------


def render_home():
    st.markdown("## Welcome, Guest")

    tab1, tab2 = st.tabs(["Search Stock", "Recent Analyses"])

    with tab1:
        st.markdown("### Search Stock")
        col1, col2 = st.columns([3, 1])
        with col1:
            company_input = st.text_input(
                "Ticker symbol",
                placeholder="Type a company ticker (e.g., AAPL)",
                label_visibility="collapsed",
            )
        with col2:
            data_type = st.selectbox("Data type", DATA_TYPES, label_visibility="collapsed")

        time_period = st.selectbox("Time period", TIME_PERIODS,
                                   index=TIME_PERIODS.index("1y"))

        if st.button("Analyse Stock", type="primary", use_container_width=True):
            ticker = company_input.strip().upper()
            if not ticker:
                st.error("Please enter a company ticker.")
            else:
                st.session_state.stock_seen[ticker] = [data_type, time_period]
                navigate("stock", ticker=ticker, data_type=data_type, time_period=time_period)

    with tab2:
        st.markdown("### Recent Analyses")
        if not st.session_state.stock_seen:
            st.info("No recent analyses.")
        else:
            for ticker, details in st.session_state.stock_seen.items():
                c1, c2, c3 = st.columns([3, 3, 1])
                c1.write(f"**{ticker}**")
                c2.write(f"{details[0]} over {details[1]}")
                if c3.button("View", key=f"view_{ticker}"):
                    navigate("stock", ticker=ticker, data_type=details[0],
                             time_period=details[1])
            if st.button("Clear History"):
                st.session_state.stock_seen.clear()
                st.rerun()


def render_stock():
    ticker = st.session_state.get("ticker", "")
    data_type = st.session_state.get("data_type", "OHLC")
    time_period = st.session_state.get("time_period", "1y")

    if st.button("Back to Home"):
        navigate("home")

    st.markdown(f"## {ticker} — {data_type}")

    with st.spinner("Loading stock data..."):
        info = get_stock_info(ticker)

    if not info:
        st.error(f"Could not retrieve data for **{ticker}**. "
                 "Please check the ticker symbol and try again.")
        return

    tab_summary, tab_chart, tab_financials, tab_news = st.tabs(
        ["Summary", "Chart", "Financials", "News"]
    )

    # -- Summary --
    with tab_summary:
        name = info.get("longName", ticker)
        symbol = info.get("symbol", ticker)
        st.markdown(f"### {name} ({symbol})")

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Sector", info.get("sector", "N/A"))
        c2.metric("Industry", info.get("industry", "N/A"))
        c3.metric("Market Cap", format_large_number(info.get("marketCap")))
        c4.metric("P/E Ratio", info.get("trailingPE", "N/A"))

        c5, c6, c7 = st.columns(3)
        c5.metric("Previous Close", info.get("previousClose", "N/A"))
        c6.metric("52 Week High", info.get("fiftyTwoWeekHigh", "N/A"))
        c7.metric("52 Week Low", info.get("fiftyTwoWeekLow", "N/A"))

        rec = info.get("recommendationKey", "N/A")
        if rec and rec != "N/A":
            color = "green" if rec.lower() in ("buy", "strong_buy") else (
                "red" if rec.lower() in ("sell", "strong_sell") else "orange")
            st.markdown(
                f"**Recommendation:** :{color}[{rec.replace('_', ' ').title()}]"
            )

        summary = info.get("longBusinessSummary", "")
        if summary:
            st.markdown("---")
            st.markdown(summary)

    # -- Chart --
    with tab_chart:
        with st.spinner("Loading chart data..."):
            df = get_stock_history(ticker, time_period)

        if df.empty:
            st.warning("No historical data available for this ticker/period.")
        elif data_type == "OHLC":
            fig = go.Figure(
                data=[
                    go.Candlestick(
                        x=df.index,
                        open=df["Open"],
                        high=df["High"],
                        low=df["Low"],
                        close=df["Close"],
                        increasing_line_color="#26a69a",
                        decreasing_line_color="#ef5350",
                        name="OHLC",
                    )
                ]
            )
            fig.update_layout(
                template="plotly_dark",
                title=f"OHLC Candlestick Chart — {ticker}",
                xaxis_title="Date",
                yaxis_title="Price",
                xaxis_rangeslider_visible=False,
                height=520,
                margin=dict(l=40, r=20, t=50, b=40),
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            fig = px.line(
                df,
                x=df.index,
                y=data_type,
                title=f"{data_type} — {ticker}",
                labels={"x": "Date", data_type: data_type},
                template="plotly_dark",
            )
            fig.update_traces(line=dict(color="cyan", width=2))
            fig.update_layout(
                height=520,
                margin=dict(l=40, r=20, t=50, b=40),
            )
            st.plotly_chart(fig, use_container_width=True)

    # -- Financials --
    with tab_financials:
        with st.spinner("Loading financial statements..."):
            fin = get_stock_financials(ticker)

        for label, key in [("Income Statement (Annual)", "income"),
                           ("Balance Sheet (Annual)", "balance"),
                           ("Cash Flow (Annual)", "cashflow")]:
            df_fin = fin.get(key, pd.DataFrame())
            if not df_fin.empty:
                st.markdown(f"**{label}**")
                display_df = df_fin.fillna("N/A").copy()
                display_df.columns = [str(c) for c in display_df.columns]
                st.dataframe(display_df, use_container_width=True)
                st.markdown("")

    # -- News --
    with tab_news:
        company_name = get_company_name(ticker)
        st.markdown(f"### Latest News for {company_name} ({ticker})")

        with st.spinner(f"Loading news for {company_name}..."):
            articles = fetch_news_from_feeds(company_name, ticker)

        if not articles:
            st.info(
                f"No recent news found for **{company_name}** ({ticker}).\n\n"
                "This could be because:\n"
                "- Limited recent news coverage for this stock\n"
                "- RSS feeds temporarily unavailable\n"
                "- Network connectivity issues\n\n"
                "Try searching for `{ticker} news` on Google News."
            )
        else:
            for article in articles:
                title = article.get("title", "No Title")
                url = article.get("url", "#")
                source = article.get("source", {}).get("name", "Unknown Source")
                published = format_published(article.get("publishedAt", ""))
                description = article.get("description", "")

                st.markdown(
                    f"""<div class="news-card">
<a href="{url}" target="_blank">{title}</a>
<div class="news-meta">{source} &nbsp;|&nbsp; {published}</div>
{"<div class='news-desc'>" + description + "</div>" if description else ""}
<div class="news-readmore"><a href="{url}" target="_blank">Read Full Article &rarr;</a></div>
</div>""",
                    unsafe_allow_html=True,
                )


def render_portfolio():
    st.markdown("## My Portfolio")

    with st.form("add_stock_form", clear_on_submit=True):
        st.markdown("### Add Stock")
        fc1, fc2, fc3, fc4 = st.columns([2, 1, 1, 1])
        with fc1:
            pf_ticker = st.text_input("Ticker", placeholder="e.g. AAPL")
        with fc2:
            pf_qty = st.text_input("Quantity", placeholder="10")
        with fc3:
            pf_price = st.text_input("Purchase Price", placeholder="150.00")
        with fc4:
            submitted = st.form_submit_button("Add Stock", type="primary")

        if submitted:
            ticker_up = pf_ticker.strip().upper()
            if not ticker_up or not pf_qty or not pf_price:
                st.error("Please fill all fields.")
            else:
                try:
                    qty = float(pf_qty)
                    price = float(pf_price)
                    if qty <= 0 or price <= 0:
                        st.error("Quantity and price must be positive numbers.")
                    else:
                        st.session_state.portfolio[ticker_up] = {
                            "quantity": qty,
                            "price": price,
                        }
                        st.rerun()
                except ValueError:
                    st.error("Quantity and Price must be valid numbers.")

    if not st.session_state.portfolio:
        st.info("No stocks in your portfolio. Add one above.")
        return

    st.markdown("### Holdings")

    total_value = 0.0
    total_cost = 0.0
    rows = []

    for tk, data in st.session_state.portfolio.items():
        with st.spinner(f"Fetching price for {tk}..."):
            try:
                stock = yf.Ticker(tk)
                hist = stock.history(period="1d")
                current_price = float(hist["Close"].iloc[-1]) if not hist.empty else 0.0
            except Exception:
                current_price = 0.0

        qty = data["quantity"]
        purchase = data["price"]
        value = current_price * qty
        pl = (current_price - purchase) * qty
        total_value += value
        total_cost += purchase * qty
        rows.append({
            "Ticker": tk,
            "Quantity": qty,
            "Purchase Price": f"{purchase:.2f}",
            "Current Price": f"{current_price:.2f}",
            "Total Value": f"{value:.2f}",
            "P/L": f"{pl:+.2f}",
            "_pl": pl,
        })

    total_pl = total_value - total_cost

    mc1, mc2, mc3 = st.columns(3)
    mc1.metric("Total Invested", f"${total_cost:,.2f}")
    mc2.metric("Current Value", f"${total_value:,.2f}")
    mc3.metric("Overall P/L", f"${total_pl:+,.2f}",
               delta="+" if total_pl >= 0 else "-")

    display_df = pd.DataFrame([
        {k: v for k, v in row.items() if k != "_pl"} for row in rows
    ])
    st.dataframe(display_df, use_container_width=True, hide_index=True)

    st.markdown("---")
    remove_tk = st.selectbox(
        "Select stock to remove",
        list(st.session_state.portfolio.keys()),
        key="remove_select",
    )
    if st.button("Remove Stock", type="secondary"):
        st.session_state.portfolio.pop(remove_tk, None)
        st.rerun()


def render_recents():
    st.markdown("## Recent Analyses")

    if not st.session_state.stock_seen:
        st.info("No recent analyses.")
        return

    for tk, details in st.session_state.stock_seen.items():
        c1, c2, c3 = st.columns([3, 3, 1])
        c1.write(f"**{tk}**")
        c2.write(f"{details[0]} over {details[1]}")
        if c3.button("Analyse", key=f"recent_{tk}"):
            navigate("stock", ticker=tk, data_type=details[0],
                     time_period=details[1])

    if st.button("Clear History"):
        st.session_state.stock_seen.clear()
        st.rerun()


# ---------------------------------------------------------------------------
# Main routing
# ---------------------------------------------------------------------------

page = st.session_state.get("page", "home")

if page == "home":
    render_home()
elif page == "stock":
    render_stock()
elif page == "portfolio":
    render_portfolio()
elif page == "recents":
    render_recents()
else:
    st.error("Unknown page.")
    navigate("home")

# Persistent sidebar navigation
with st.sidebar:
    st.markdown("## Navigation")
    if st.button("Home", use_container_width=True):
        navigate("home")
    if st.button("Portfolio", use_container_width=True):
        navigate("portfolio")
    if st.button("Recent Analyses", use_container_width=True):
        navigate("recents")
    st.markdown("---")
    st.caption("Stock Market Viewer — Streamlit Edition")
