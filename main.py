import sys
import yfinance as yf
import mysql.connector as sql
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
import mplfinance as mpf
import pandas as pd
import requests
import json
from datetime import datetime, timedelta
import feedparser
import re
from urllib.parse import quote
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QStackedWidget, QComboBox, QMessageBox,
    QSpacerItem, QSizePolicy, QCompleter, QTabWidget, QGridLayout,
    QTextEdit, QTableWidget, QTableWidgetItem, QHeaderView, QScrollArea
)
from PyQt5.QtGui import QIcon
from PyQt5.QtCore import Qt, QSize

class StockMarketApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.dbConnection = None
        self.dbCursor = None
        self.isGuest = True
        self.currentUserName = "Guest"
        self.stockSeen = {}
        self.tickerList = self.getTickerList()
        self.portfolio = {}
        self.initWindow()
        self.applyDarkTheme()
        self.initDbConnection()
        self.createHomePage()
        self.stackedWidget.setCurrentWidget(self.homePage)

    def getTickerList(self):
        return [
            "AAPL", "MSFT", "GOOGL", "GOOG", "AMZN", "TSLA", "NVDA", "META", "NFLX", "INTC", "AMD",
            "ORCL", "ADBE", "CRM", "AVGO", "QCOM", "TXN", "MU", "AMAT", "LRCX", "KLAC", "MRVL",
            "SNPS", "CDNS", "FTNT", "PANW", "CRWD", "ZS", "OKTA", "DDOG", "NET", "SNOW",
            "BA", "IBM", "PYPL", "UBER", "LYFT", "DIS", "NKE", "SBUX", "HD", "LOW", "TGT", "COST",
            "PEP", "KO", "MCD", "JPM", "BAC", "WFC", "C", "GS", "MS", "WMT", "T", "VZ", "PFE",
            "JNJ", "UNH", "CVS", "ABBV", "MRK", "LLY", "BMY", "GILD", "AMGN", "CVX", "XOM", "COP",
            "SLB", "HAL", "OXY", "EOG", "PSX", "VLO", "MPC", "KMI", "EPD", "ET", "WMB", "ENPH",
            "SEDG", "FSLR", "PLUG", "BE", "QS", "LCID", "RIVN", "F", "GM", "STLA", "TM", "HMC",
            "V", "MA", "AXP", "BRK-A", "BRK-B", "BLK", "SCHW", "SPGI", "ICE", "CME", "NDAQ", "CBOE",
            "COF", "DFS", "SYF", "ALLY", "SOFI", "AFRM", "SQ", "PYPL", "HOOD", "COIN",
            "MRNA", "BNTX", "PFE", "JNJ", "REGN", "VRTX", "BIIB", "ILMN", "ISRG", "DXCM", "EW",
            "SYK", "BSX", "MDT", "ABT", "TMO", "DHR", "A", "BDX", "BAX", "ZBH", "HOLX",
            "AMZN", "WMT", "TGT", "COST", "HD", "LOW", "TJX", "ROST", "DG", "DLTR", "BBY", "EBAY",
            "ETSY", "W", "WAYFAIR", "CHWY", "PETS", "LULU", "NKE", "ADDYY", "DECK", "CROX",
            "DIS", "NFLX", "PARA", "WBD", "CMCSA", "T", "VZ", "TMUS", "S", "CHTR", "DISH",
            "ROKU", "SPOT", "RBLX", "U", "MTCH", "BMBL", "SNAP", "PINS", "TWTR", "YELP",
            "NEE", "DUK", "SO", "D", "EXC", "AEP", "XEL", "PEG", "SRE", "PCG", "ED", "ETR",
            "WEC", "ES", "FE", "AES", "NRG", "VST", "CEG", "CNP", "CMS", "DTE", "NI", "LNT",
            "AMT", "PLD", "CCI", "EQIX", "PSA", "EXR", "AVB", "EQR", "UDR", "CPT", "MAA", "ESS",
            "WELL", "VTR", "PEAK", "DOC", "HR", "BXP", "KIM", "REG", "FRT", "SPG", "MAC",
            "SPY", "QQQ", "DIA", "IWM", "VTI", "VOO", "VEA", "VWO", "EFA", "EEM", "GLD", "SLV",
            "TLT", "IEF", "LQD", "HYG", "JNK", "XLF", "XLK", "XLE", "XLV", "XLI", "XLP", "XLU",
            "COIN", "MSTR", "RIOT", "MARA", "HUT", "BITF", "CAN", "HIVE", "ARBK", "BTBT",
            "BABA", "JD", "PDD", "BIDU", "NTES", "TME", "BILI", "IQ", "VIPS", "WB", "DIDI",
            "NIO", "XPEV", "LI", "BYD", "TSM", "UMC", "ASX", "ASML", "NVDA", "AMD",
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
            "ASML", "SAP", "ADYEN.AS", "SHOP.TO", "NVO", "UL", "NESN.SW", "ROCHE.SW", "NOVN.SW",
            "MC.PA", "LVMH.PA", "OR.PA", "SAN.PA", "TTE.PA", "AIR.PA", "BN.PA", "CAP.PA",
            "VALE", "ITUB", "BBD", "PBR", "ABEV", "SID", "UGP", "ERJ", "AZUL", "GOL",
            "KB", "LPL", "SHG", "SNP", "PTR", "CEO", "CHL", "CHU", "LFC", "ACH",
            "GLD", "SLV", "GDX", "GDXJ", "SIL", "PALL", "PPLT", "DBA", "DBC", "USO", "UNG",
            "FCX", "NEM", "GOLD", "AEM", "KGC", "AU", "EGO", "HMY", "PAAS", "CDE", "HL",
            "TLRY", "CGC", "ACB", "CRON", "HEXO", "OGI", "SNDL", "CURLF", "GTBIF", "TCNNF",
            "RIVN", "LCID", "GRAB", "DIDI", "HOOD", "RBLX", "COIN", "ABNB", "DASH", "SNOW",
            "PLTR", "CRWD", "ZM", "PTON", "NKLA", "SPCE", "OPEN", "WISH", "CLOV", "AMC", "GME"
        ]

    def getCompanyName(self, ticker):
        company_names = {
            "AAPL": "Apple Inc", "MSFT": "Microsoft Corporation", "GOOGL": "Alphabet Inc", "GOOG": "Alphabet Inc",
            "AMZN": "Amazon.com Inc", "TSLA": "Tesla Inc", "NVDA": "NVIDIA Corporation", "META": "Meta Platforms Inc",
            "NFLX": "Netflix Inc", "INTC": "Intel Corporation", "AMD": "Advanced Micro Devices", "ORCL": "Oracle Corporation",
            "ADBE": "Adobe Inc", "CRM": "Salesforce Inc", "AVGO": "Broadcom Inc", "QCOM": "Qualcomm Incorporated",
            "TXN": "Texas Instruments", "MU": "Micron Technology", "AMAT": "Applied Materials", "LRCX": "Lam Research",
            "BA": "Boeing Company", "IBM": "International Business Machines", "PYPL": "PayPal Holdings",
            "UBER": "Uber Technologies", "LYFT": "Lyft Inc", "DIS": "Walt Disney Company", "NKE": "Nike Inc",
            "SBUX": "Starbucks Corporation", "HD": "Home Depot", "LOW": "Lowe's Companies", "TGT": "Target Corporation",
            "COST": "Costco Wholesale", "PEP": "PepsiCo Inc", "KO": "Coca-Cola Company", "MCD": "McDonald's Corporation",
            "JPM": "JPMorgan Chase", "BAC": "Bank of America", "WFC": "Wells Fargo", "C": "Citigroup Inc",
            "GS": "Goldman Sachs", "MS": "Morgan Stanley", "WMT": "Walmart Inc", "T": "AT&T Inc", "VZ": "Verizon Communications",
            "PFE": "Pfizer Inc", "JNJ": "Johnson & Johnson", "UNH": "UnitedHealth Group", "CVS": "CVS Health",
            "ABBV": "AbbVie Inc", "MRK": "Merck & Co", "LLY": "Eli Lilly", "BMY": "Bristol Myers Squibb",
            "GILD": "Gilead Sciences", "AMGN": "Amgen Inc", "CVX": "Chevron Corporation", "XOM": "Exxon Mobil",
            "V": "Visa Inc", "MA": "Mastercard Inc", "COIN": "Coinbase Global", "HOOD": "Robinhood Markets",
            "RIVN": "Rivian Automotive", "LCID": "Lucid Group", "F": "Ford Motor Company", "GM": "General Motors",
            "BABA": "Alibaba Group", "JD": "JD.com Inc", "PDD": "PDD Holdings", "BIDU": "Baidu Inc",
            "NIO": "NIO Inc", "XPEV": "XPeng Inc", "LI": "Li Auto Inc", "TSM": "Taiwan Semiconductor"
        }
        return company_names.get(ticker, ticker)

    def fetchNewsFromFeeds(self, company_name, ticker):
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
                "https://seekingalpha.com/api/sa/combined/AAPL.xml" if ticker == "AAPL" else f"https://seekingalpha.com/api/sa/combined/{ticker}.xml"
            ]

            for feed_url in rss_feeds:
                try:
                    feed = feedparser.parse(feed_url)

                    for entry in feed.entries[:5]:
                        title = entry.get('title', '')
                        description = entry.get('description', '') or entry.get('summary', '')
                        link = entry.get('link', '')
                        published = entry.get('published', '')

                        if self.isRelevantNews(title, description, company_name, ticker):
                            all_articles.append({
                                'title': title,
                                'description': self.cleanDescription(description),
                                'url': link,
                                'source': {'name': self.getSourceName(feed_url)},
                                'publishedAt': published
                            })

                except Exception as e:
                    continue

            return self.removeDuplicates(all_articles)[:10]

        except Exception as e:
            return self.fetchGoogleNews(company_name, ticker)

    def fetchGoogleNews(self, company_name, ticker):
        try:
            all_articles = []

            search_terms = [
                f"{company_name} stock",
                f"{ticker} earnings",
                f"{ticker} news",
                f"{company_name} financial"
            ]

            for term in search_terms:
                try:
                    encoded_term = quote(term)
                    google_news_url = f"https://news.google.com/rss/search?q={encoded_term}&hl=en-US&gl=US&ceid=US:en"

                    feed = feedparser.parse(google_news_url)

                    for entry in feed.entries[:3]:
                        title = entry.get('title', '')
                        description = entry.get('description', '') or entry.get('summary', '')
                        link = entry.get('link', '')
                        published = entry.get('published', '')
                        source = entry.get('source', {}).get('title', 'Google News')

                        all_articles.append({
                            'title': title,
                            'description': self.cleanDescription(description),
                            'url': link,
                            'source': {'name': source},
                            'publishedAt': published
                        })

                except Exception as e:
                    continue

            return self.removeDuplicates(all_articles)[:10]

        except Exception as e:
            return self.fetchYahooFinanceNews(ticker)

    def fetchYahooFinanceNews(self, ticker):
        try:
            all_articles = []

            yahoo_urls = [
                f"https://feeds.finance.yahoo.com/rss/2.0/headline?s={ticker}&region=US&lang=en-US",
                f"https://finance.yahoo.com/quote/{ticker}/news",
                "https://feeds.finance.yahoo.com/rss/2.0/headline?s=^GSPC&region=US&lang=en-US"
            ]

            for url in yahoo_urls:
                try:
                    if url.endswith('/news'):
                        continue

                    feed = feedparser.parse(url)

                    for entry in feed.entries[:5]:
                        title = entry.get('title', '')
                        description = entry.get('description', '') or entry.get('summary', '')
                        link = entry.get('link', '')
                        published = entry.get('published', '')

                        all_articles.append({
                            'title': title,
                            'description': self.cleanDescription(description),
                            'url': link,
                            'source': {'name': 'Yahoo Finance'},
                            'publishedAt': published
                        })

                except Exception as e:
                    continue

            return self.removeDuplicates(all_articles)[:10]

        except Exception as e:
            return []

    def isRelevantNews(self, title, description, company_name, ticker):
        text = f"{title} {description}".lower()
        company_lower = company_name.lower()
        ticker_lower = ticker.lower()

        keywords = [ticker_lower, company_lower]

        company_words = company_lower.split()
        if len(company_words) > 1:
            keywords.extend(company_words)

        return any(keyword in text for keyword in keywords)

    def cleanDescription(self, description):
        if not description:
            return ""

        clean_text = re.sub(r'<[^>]+>', '', description)
        clean_text = re.sub(r'\s+', ' ', clean_text)
        clean_text = clean_text.strip()

        return clean_text[:300] + "..." if len(clean_text) > 300 else clean_text

    def getSourceName(self, feed_url):
        if 'yahoo' in feed_url:
            return 'Yahoo Finance'
        elif 'reuters' in feed_url:
            return 'Reuters'
        elif 'bloomberg' in feed_url:
            return 'Bloomberg'
        elif 'cnbc' in feed_url:
            return 'CNBC'
        elif 'marketwatch' in feed_url:
            return 'MarketWatch'
        elif 'seekingalpha' in feed_url:
            return 'Seeking Alpha'
        elif 'cnn' in feed_url:
            return 'CNN Business'
        elif 'wsj' in feed_url or 'dj.com' in feed_url:
            return 'Wall Street Journal'
        else:
            return 'Financial News'

    def removeDuplicates(self, articles):
        seen_titles = set()
        unique_articles = []

        for article in articles:
            title = article.get('title', '').lower()
            if title and title not in seen_titles:
                seen_titles.add(title)
                unique_articles.append(article)

        return unique_articles

    def initWindow(self):
        self.setWindowTitle("Stock Market Viewer")
        self.showMaximized()
        self.centralWidgetObj = QWidget()
        self.setCentralWidget(self.centralWidgetObj)
        self.mainLayout = QVBoxLayout(self.centralWidgetObj)
        self.stackedWidget = QStackedWidget()
        self.mainLayout.addWidget(self.stackedWidget)

    def initDbConnection(self):
        try:
            self.dbConnection = sql.connect(host="localhost", user="root", passwd="", db="stock")
            self.dbCursor = self.dbConnection.cursor()
            self.isGuest = False
        except sql.Error:
            self.isGuest = True

    def applyDarkTheme(self):
        self.setStyleSheet("""
            QMainWindow { background-color: #000000; }
            QWidget { background-color: #000000; color: #FFFFFF; font-family: 'Segoe UI'; font-size: 32px; }
            QLabel { color: #FFFFFF; font-size: 35px; }
            QLineEdit {
                border: 1px solid #FFFFFF; padding: 18px; font-size: 32px;
                border-radius: 14px; background-color: #111111; color: #FFFFFF;
            }
            QPushButton {
                background-color: #111111; color: #FFFFFF; border: 1px solid #FFFFFF;
                padding: 22px; font-size: 35px; border-radius: 14px; min-height: 90px;
            }
            QPushButton:hover { background-color: #1C1C1C; }
            QComboBox {
                border: 1px solid #FFFFFF; padding: 18px; background-color: #111111;
                color: #FFFFFF; font-size: 32px; border-radius: 14px;
            }
            QMessageBox { background-color: #000000; color: #FFFFFF; font-size: 32px; }
            QTabWidget::pane { border: none; }
            QTabBar::tab {
                background: #000000; color: #FFFFFF; padding: 22px;
                border: none; border-bottom: none; font-size: 32px;
            }
            QTabBar::tab:selected { background: #1C1C1C; }
            QTableWidget { border: 1px solid #FFFFFF; gridline-color: #FFFFFF; font-size: 30px; }
            QHeaderView::section { background-color: #111111; color: #FFFFFF; padding: 10px; border: 1px solid #FFFFFF; font-size: 30px; }
        """)

    def clearLayout(self, layout):
        if layout:
            while layout.count():
                item = layout.takeAt(0)
                widget = item.widget()
                if widget:
                    widget.deleteLater()

    def createHomePage(self):
        self.homePage = QWidget()
        mainLayout = QVBoxLayout(self.homePage)
        mainLayout.setContentsMargins(90, 36, 90, 36)
        mainLayout.setSpacing(36)
        headerLayout = QHBoxLayout()

        profileIcon = QLabel()
        profileIcon.setPixmap(QIcon("Icons/profile.svg").pixmap(72, 72))
        headerLayout.addWidget(profileIcon)

        welcomeLabel = QLabel(f"Welcome, {self.currentUserName}")
        welcomeLabel.setStyleSheet("font-size: 55px; font-weight: bold;")
        headerLayout.addWidget(welcomeLabel)

        headerLayout.addSpacerItem(QSpacerItem(72, 36, QSizePolicy.Expanding, QSizePolicy.Minimum))
        recentsButton = self.createIconButton("Icons/history.svg", 72)
        recentsButton.clicked.connect(self.showRecentsUI)
        searchButton = self.createIconButton("Icons/search.svg", 72)
        searchButton.clicked.connect(self.showSearchUI)
        headerLayout.addWidget(recentsButton)
        headerLayout.addWidget(searchButton)

        self.pageContentLayout = QVBoxLayout()
        self.pageContentLayout.setAlignment(Qt.AlignCenter)
        
        mainLayout.addLayout(headerLayout)
        mainLayout.addLayout(self.pageContentLayout)
        self.stackedWidget.addWidget(self.homePage)
        self.showSearchUI()

    def createIconButton(self, iconPath, size=72):
        button = QPushButton()
        button.setIcon(QIcon(iconPath))
        button.setIconSize(QSize(size, size))
        button.setFixedSize(size + 36, size + 36)
        button.setStyleSheet("border: none; background-color: transparent;")
        return button

    def showSearchUI(self):
        self.clearLayout(self.pageContentLayout)
        searchWidget = QWidget()
        searchLayout = QVBoxLayout(searchWidget)
        searchWidget.setMaximumWidth(600)
        titleLabel = QLabel("Search Stock")
        titleLabel.setAlignment(Qt.AlignCenter)
        titleLabel.setStyleSheet("font-size: 65px; font-weight: bold;")
        self.companyInput = QLineEdit()
        self.companyInput.setPlaceholderText("Type a company ticker (e.g., AAPL)")
        completer = QCompleter(self.tickerList)
        completer.setCaseSensitivity(Qt.CaseInsensitive)
        completer.setFilterMode(Qt.MatchContains)
        self.companyInput.setCompleter(completer)
        self.dataTypeCombo = QComboBox()
        self.dataTypeCombo.addItems(["OHLC", "Open", "High", "Low", "Close", "Volume"])
        self.timePeriodCombo = QComboBox()
        self.timePeriodCombo.addItems(["7d", "1mo", "6mo", "1y", "2y", "5y", "max"])
        self.timePeriodCombo.setCurrentText("1y")
        submitButton = QPushButton("Analyse Stock")
        submitButton.setStyleSheet("font-size: 42px; font-weight: bold;")
        submitButton.clicked.connect(self.searchStock)
        searchLayout.addWidget(titleLabel)
        searchLayout.addWidget(self.companyInput)
        searchLayout.addWidget(self.dataTypeCombo)
        searchLayout.addWidget(self.timePeriodCombo)
        searchLayout.addWidget(submitButton)
        self.pageContentLayout.addWidget(searchWidget)

    def searchStock(self):
        company = self.companyInput.text().upper()
        dataType = self.dataTypeCombo.currentText()
        timePeriod = self.timePeriodCombo.currentText()
        if not company:
            QMessageBox.warning(self, "Input Error", "Please enter a company ticker.")
            return
        self.stockSeen[company] = [dataType, timePeriod]
        self.createStockPage(company, dataType, timePeriod)

    def createStockPage(self, company, dataType, timePeriod):
        stockPage = QWidget()
        layout = QVBoxLayout(stockPage)
        headerLayout = QHBoxLayout()
        backButton = self.createIconButton("Icons/back.svg", 72)
        backButton.clicked.connect(lambda: self.stackedWidget.setCurrentWidget(self.homePage))
        titleLabel = QLabel(f"{company} - {dataType}")
        titleLabel.setStyleSheet("font-size: 65px; font-weight: bold;")
        headerLayout.addWidget(backButton)
        headerLayout.addWidget(titleLabel)
        layout.addLayout(headerLayout)

        try:
            stock = yf.Ticker(company)
            info = stock.info
            
            tabWidget = QTabWidget()
            
            summaryTab = QWidget()
            summaryLayout = QVBoxLayout(summaryTab)
            detailsText = (
                f"<b>{info.get('longName', 'N/A')} ({info.get('symbol', 'N/A')})</b><br>"
                f"Sector: {info.get('sector', 'N/A')} | Industry: {info.get('industry', 'N/A')}<br>"
                f"Market Cap: {info.get('marketCap', 'N/A'):,} | P/E Ratio: {info.get('trailingPE', 'N/A')}<br>"
                f"Previous Close: {info.get('previousClose', 'N/A')} | 52 Week High: {info.get('fiftyTwoWeekHigh', 'N/A')} | 52 Week Low: {info.get('fiftyTwoWeekLow', 'N/A')}<br>"
                f"Recommendation: {info.get('recommendationKey', 'N/A').capitalize()}<br><br>"
                f"{info.get('longBusinessSummary', 'N/A')}"
            )
            summaryLabel = QLabel(detailsText)
            summaryLabel.setWordWrap(True)
            summaryLayout.addWidget(summaryLabel)
            tabWidget.addTab(summaryTab, "Summary")

            chartTab = self.createChartTab(stock, dataType, timePeriod)
            tabWidget.addTab(chartTab, "Chart")

            financialsTab = self.createFinancialsTab(stock)
            tabWidget.addTab(financialsTab, "Financials")
            
            newsTab = self.createNewsTab(stock)
            tabWidget.addTab(newsTab, "News")

            layout.addWidget(tabWidget)

        except Exception as e:
            errorLabel = QLabel(f"Could not retrieve data for {company}. Error: {e}")
            errorLabel.setStyleSheet("color: red;")
            layout.addWidget(errorLabel)
        
        self.stackedWidget.addWidget(stockPage)
        self.stackedWidget.setCurrentWidget(stockPage)

    def createChartTab(self, stock, dataType, timePeriod):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        df = stock.history(period=timePeriod)
        df.index.name = 'Date'

        fig = plt.figure(figsize=(12, 6))
        fig.patch.set_facecolor('#000000')

        if dataType == "OHLC":
            ax = fig.add_subplot(111)
            ax.set_facecolor('#000000')

            from matplotlib.patches import Rectangle
            from matplotlib.lines import Line2D

            for i, (date, row) in enumerate(df.iterrows()):
                open_price = row['Open']
                high_price = row['High']
                low_price = row['Low']
                close_price = row['Close']

                color = 'green' if close_price >= open_price else 'red'

                ax.plot([i, i], [low_price, high_price], color=color, linewidth=1)

                body_height = abs(close_price - open_price)
                body_bottom = min(open_price, close_price)
                rect = Rectangle((i-0.3, body_bottom), 0.6, body_height,
                               facecolor=color, edgecolor=color, alpha=0.8)
                ax.add_patch(rect)

            ax.set_xlabel("Date", color='white', fontsize=20)
            ax.set_ylabel("Price", color='white', fontsize=20)
            ax.set_title("OHLC Candlestick Chart", color='white', fontsize=22)

            step = max(1, len(df) // 10)
            ax.set_xticks(range(0, len(df), step))
            ax.set_xticklabels([df.index[i].strftime('%Y-%m-%d') for i in range(0, len(df), step)],
                             rotation=45, color='white', fontsize=16)

            ax.spines['bottom'].set_color('white')
            ax.spines['top'].set_color('white')
            ax.spines['right'].set_color('white')
            ax.spines['left'].set_color('white')
            ax.tick_params(axis='x', colors='white', labelsize=24)
            ax.tick_params(axis='y', colors='white', labelsize=24)
            ax.yaxis.label.set_color('white')
            ax.xaxis.label.set_color('white')
            fig.tight_layout()
        else:
            ax = fig.add_subplot(111, xlabel="Date", ylabel="Value")
            ax.set_facecolor('#000000')
            ax.plot(df.index, df[dataType], color='cyan', linewidth=1.5)
            plt.xticks(rotation=15)

            ax.spines['bottom'].set_color('white')
            ax.spines['top'].set_color('white')
            ax.spines['right'].set_color('white')
            ax.spines['left'].set_color('white')
            ax.tick_params(axis='x', colors='white', labelsize=18)
            ax.tick_params(axis='y', colors='white', labelsize=18)
            ax.yaxis.label.set_color('white')
            ax.xaxis.label.set_color('white')
            fig.tight_layout()

        canvas = FigureCanvas(fig)
        layout.addWidget(canvas)
        return widget

    def createFinancialsTab(self, stock):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        financials = stock.financials
        balanceSheet = stock.balance_sheet
        cashflow = stock.cashflow

        if not financials.empty:
            layout.addWidget(QLabel("Income Statement (Annual)"))
            layout.addWidget(self.createTableFromDf(financials))
        if not balanceSheet.empty:
            layout.addWidget(QLabel("Balance Sheet (Annual)"))
            layout.addWidget(self.createTableFromDf(balanceSheet))
        if not cashflow.empty:
            layout.addWidget(QLabel("Cash Flow (Annual)"))
            layout.addWidget(self.createTableFromDf(cashflow))
            
        return widget

    def createTableFromDf(self, df):
        table = QTableWidget()
        df = df.fillna('N/A')
        table.setRowCount(df.shape[0])
        table.setColumnCount(df.shape[1])
        table.setHorizontalHeaderLabels(df.columns.astype(str))
        table.setVerticalHeaderLabels(df.index)
        for i in range(df.shape[0]):
            for j in range(df.shape[1]):
                table.setItem(i, j, QTableWidgetItem(str(df.iloc[i, j])))
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        return table

    def createNewsTab(self, stock):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        try:
            ticker = stock.ticker
            company_name = self.getCompanyName(ticker)

            loadingLabel = QLabel(f"Loading latest news for {company_name}...")
            loadingLabel.setStyleSheet("font-size: 32px; color: #888; text-align: center; padding: 20px;")
            loadingLabel.setAlignment(Qt.AlignCenter)
            layout.addWidget(loadingLabel)

            QApplication.processEvents()

            articles = self.fetchNewsFromFeeds(company_name, ticker)

            layout.removeWidget(loadingLabel)
            loadingLabel.deleteLater()

            if articles and len(articles) > 0:
                scrollArea = QScrollArea()
                scrollWidget = QWidget()
                scrollLayout = QVBoxLayout(scrollWidget)

                headerLabel = QLabel(f"Latest News for {company_name} ({ticker})")
                headerLabel.setStyleSheet("font-size: 36px; color: #4CAF50; font-weight: bold; margin: 15px; text-align: center;")
                headerLabel.setAlignment(Qt.AlignCenter)
                scrollLayout.addWidget(headerLabel)

                for i, article in enumerate(articles):
                    try:
                        title = article.get('title', 'No Title')
                        description = article.get('description', '')
                        url = article.get('url', '#')
                        source = article.get('source', {}).get('name', 'Unknown Source')
                        published = article.get('publishedAt', '')

                        if published:
                            try:
                                if 'GMT' in published or 'UTC' in published:
                                    published = published.split(',')[1].strip() if ',' in published else published
                                    published = published.split(' GMT')[0].strip() if ' GMT' in published else published
                                    published = published.split(' UTC')[0].strip() if ' UTC' in published else published
                                else:
                                    pub_date = datetime.fromisoformat(published.replace('Z', '+00:00'))
                                    published = pub_date.strftime('%Y-%m-%d %H:%M')
                            except:
                                published = published[:16] if len(published) > 16 else published

                        articleWidget = QWidget()
                        articleLayout = QVBoxLayout(articleWidget)
                        articleWidget.setStyleSheet("border: 2px solid #333; margin: 10px; padding: 20px; border-radius: 12px; background-color: #111;")

                        titleLabel = QLabel(f"<a href='{url}' style='color: #4CAF50; text-decoration: none; font-weight: bold;'>{title}</a>")
                        titleLabel.setOpenExternalLinks(True)
                        titleLabel.setWordWrap(True)
                        titleLabel.setStyleSheet("font-size: 32px; margin-bottom: 10px;")

                        metaLabel = QLabel(f"📰 {source} | 📅 {published}")
                        metaLabel.setStyleSheet("font-size: 26px; color: #888; margin-bottom: 10px;")

                        if description and description.strip():
                            descLabel = QLabel(description)
                            descLabel.setWordWrap(True)
                            descLabel.setStyleSheet("font-size: 28px; color: #CCC; margin-bottom: 15px; line-height: 1.4;")
                            articleLayout.addWidget(descLabel)

                        readMoreLabel = QLabel(f"<a href='{url}' style='color: #2196F3; text-decoration: underline;'>Read Full Article →</a>")
                        readMoreLabel.setOpenExternalLinks(True)
                        readMoreLabel.setStyleSheet("font-size: 24px; margin-top: 10px;")

                        articleLayout.addWidget(titleLabel)
                        articleLayout.addWidget(metaLabel)
                        articleLayout.addWidget(readMoreLabel)

                        scrollLayout.addWidget(articleWidget)

                    except Exception as e:
                        continue

                scrollArea.setWidget(scrollWidget)
                scrollArea.setWidgetResizable(True)
                scrollArea.setStyleSheet("border: none;")
                layout.addWidget(scrollArea)

            else:
                noNewsLabel = QLabel(f"📰 No recent news found for {company_name} ({ticker})\n\n🔍 This could be because:\n• Limited recent news coverage for this stock\n• RSS feeds temporarily unavailable\n• Network connectivity issues\n\n💡 Try:\n• Checking major financial websites manually\n• Searching for '{ticker}' on Google News\n• Looking at broader market news")
                noNewsLabel.setWordWrap(True)
                noNewsLabel.setStyleSheet("font-size: 30px; color: #888; text-align: center; padding: 30px; line-height: 1.5;")
                noNewsLabel.setAlignment(Qt.AlignCenter)
                layout.addWidget(noNewsLabel)

        except Exception as e:
            errorLabel = QLabel(f"❌ Error loading news for {ticker}\n\n{str(e)}\n\n🔧 Please check your internet connection and try again.\n\n💡 You can also search for '{ticker} news' manually on financial websites.")
            errorLabel.setWordWrap(True)
            errorLabel.setStyleSheet("font-size: 30px; color: #FF6B6B; text-align: center; padding: 30px; line-height: 1.5;")
            errorLabel.setAlignment(Qt.AlignCenter)
            layout.addWidget(errorLabel)

        return widget
        
    def showPortfolioUI(self):
        self.clearLayout(self.pageContentLayout)
        portfolioWidget = QWidget()
        layout = QVBoxLayout(portfolioWidget)
        title = QLabel("My Portfolio")
        title.setStyleSheet("font-size: 65px; font-weight: bold;")
        layout.addWidget(title)

        addStockLayout = QHBoxLayout()
        self.portfolioTickerInput = QLineEdit()
        self.portfolioTickerInput.setPlaceholderText("Ticker")
        self.portfolioQtyInput = QLineEdit()
        self.portfolioQtyInput.setPlaceholderText("Quantity")
        self.portfolioPriceInput = QLineEdit()
        self.portfolioPriceInput.setPlaceholderText("Purchase Price")
        addStockButton = QPushButton("Add Stock")
        addStockButton.clicked.connect(self.addStockToPortfolio)
        addStockLayout.addWidget(self.portfolioTickerInput)
        addStockLayout.addWidget(self.portfolioQtyInput)
        addStockLayout.addWidget(self.portfolioPriceInput)
        addStockLayout.addWidget(addStockButton)
        layout.addLayout(addStockLayout)
        
        self.portfolioTable = QTableWidget()
        self.portfolioTable.setColumnCount(6)
        self.portfolioTable.setHorizontalHeaderLabels(["Ticker", "Quantity", "Purchase Price", "Current Price", "Total Value", "P/L"])
        layout.addWidget(self.portfolioTable)
        self.updatePortfolioTable()

        self.pageContentLayout.addWidget(portfolioWidget)
        
    def addStockToPortfolio(self):
        ticker = self.portfolioTickerInput.text().upper()
        qty = self.portfolioQtyInput.text()
        price = self.portfolioPriceInput.text()

        if ticker and qty and price:
            try:
                self.portfolio[ticker] = {'quantity': float(qty), 'price': float(price)}
                self.updatePortfolioTable()
                self.portfolioTickerInput.clear()
                self.portfolioQtyInput.clear()
                self.portfolioPriceInput.clear()
            except ValueError:
                QMessageBox.warning(self, "Input Error", "Quantity and Price must be numbers.")
        else:
            QMessageBox.warning(self, "Input Error", "Please fill all fields.")
            
    def updatePortfolioTable(self):
        self.portfolioTable.setRowCount(len(self.portfolio))
        totalPortfolioValue = 0
        totalPortfolioPL = 0
        row = 0
        for ticker, data in self.portfolio.items():
            stock = yf.Ticker(ticker)
            currentPrice = stock.history(period="1d")['Close'].iloc[-1]
            quantity = data['quantity']
            purchasePrice = data['price']
            totalValue = currentPrice * quantity
            pl = (currentPrice - purchasePrice) * quantity
            
            totalPortfolioValue += totalValue
            totalPortfolioPL += pl

            self.portfolioTable.setItem(row, 0, QTableWidgetItem(ticker))
            self.portfolioTable.setItem(row, 1, QTableWidgetItem(str(quantity)))
            self.portfolioTable.setItem(row, 2, QTableWidgetItem(f"{purchasePrice:.2f}"))
            self.portfolioTable.setItem(row, 3, QTableWidgetItem(f"{currentPrice:.2f}"))
            self.portfolioTable.setItem(row, 4, QTableWidgetItem(f"{totalValue:.2f}"))
            itemPL = QTableWidgetItem(f"{pl:.2f}")
            itemPL.setForeground(Qt.green if pl >= 0 else Qt.red)
            self.portfolioTable.setItem(row, 5, itemPL)
            row += 1
        
        self.portfolioTable.resizeColumnsToContents()

    def showRecentsUI(self):
        self.clearLayout(self.pageContentLayout)
        recentsWidget = QWidget()
        recentsLayout = QVBoxLayout(recentsWidget)
        titleLabel = QLabel("Recent Analyses")
        titleLabel.setStyleSheet("font-size: 65px; font-weight: bold;")
        recentsLayout.addWidget(titleLabel)
        if not self.stockSeen:
            recentsLayout.addWidget(QLabel("No recent analyses."))
        else:
            for company, details in self.stockSeen.items():
                label = QLabel(f"{company} — {details[0]} over {details[1]}")
                recentsLayout.addWidget(label)
            clearHistoryButton = QPushButton("Clear History")
            clearHistoryButton.setStyleSheet("font-weight: bold; border: none; background-color: black;")
            clearHistoryButton.clicked.connect(self.clearHistory)
            recentsLayout.addWidget(clearHistoryButton)
        self.pageContentLayout.addWidget(recentsWidget)

    def clearHistory(self):
        self.stockSeen.clear()
        self.showRecentsUI()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = StockMarketApp()
    window.show()
    sys.exit(app.exec_())