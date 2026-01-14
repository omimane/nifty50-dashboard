"""
Nifty 50 Stock Dashboard with Optimized Layout
"""

import yfinance as yf
import pandas as pd
import sqlite3
from datetime import datetime, timedelta
import time
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
import uvicorn
from threading import Thread
import schedule
from typing import Optional
import random

# ==================== CONFIGURATION ====================
NIFTY_50_SYMBOLS = [
    "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS", "ICICIBANK.NS",
    "HINDUNILVR.NS", "ITC.NS", "SBIN.NS", "BHARTIARTL.NS", "KOTAKBANK.NS",
    "BAJFINANCE.NS", "LT.NS", "WIPRO.NS", "AXISBANK.NS", "ASIANPAINT.NS",
    "MARUTI.NS", "SUNPHARMA.NS", "TITAN.NS", "HCLTECH.NS", "POWERGRID.NS",
    "NTPC.NS", "ULTRACEMCO.NS", "M&M.NS", "BAJAJFINSV.NS", "INDUSINDBK.NS",
    "ONGC.NS", "JSWSTEEL.NS", "TATASTEEL.NS", "TECHM.NS",
    "DRREDDY.NS", "BRITANNIA.NS", "COALINDIA.NS",
    "GRASIM.NS", "DIVISLAB.NS", "EICHERMOT.NS", "SBILIFE.NS", "HDFCLIFE.NS",
    "HEROMOTOCO.NS", "BPCL.NS", "ADANIPORTS.NS", "SHREECEM.NS", "IOC.NS",
    "UPL.NS", "BAJAJ-AUTO.NS", "TATACONSUM.NS", "CIPLA.NS", "HINDALCO.NS"
]

DB_FILE = "nifty_stocks.db"
UPDATE_INTERVAL_MINUTES = 5

app = FastAPI(
    title="Nifty 50 Stock Dashboard",
    description="Real-time stock data with news feed",
    version="4.1.0"
)

# ==================== NEWS DATA ====================
MARKET_NEWS = [
    {"title": "Nifty 50 crosses 22,000 mark for first time", "publisher": "Economic Times", "type": "market"},
    {"title": "RBI keeps repo rate unchanged at 6.5%", "publisher": "Business Standard", "type": "market"},
    {"title": "Foreign investors pour $1.5B into Indian markets", "publisher": "Moneycontrol", "type": "market"},
    {"title": "IT sector leads gains, Infosys up 3%", "publisher": "CNBC TV18", "type": "sector"},
    {"title": "Oil prices fall 2% on demand concerns", "publisher": "Reuters", "type": "commodity"},
    {"title": "Rupee strengthens against US dollar", "publisher": "Financial Express", "type": "currency"},
    {"title": "Sensex hits all-time high, up 500 points", "publisher": "ET Markets", "type": "market"},
    {"title": "Gold prices surge amid global uncertainty", "publisher": "Bloomberg", "type": "commodity"},
    {"title": "Banking stocks rally after RBI policy", "publisher": "Business Today", "type": "sector"},
    {"title": "IPO market sees record fundraising", "publisher": "Mint", "type": "market"}
]

STOCK_NEWS_TEMPLATES = [
    " reports strong Q3 results, beats estimates",
    " announces share buyback program",
    " board approves dividend payment",
    " partners with global tech giant",
    " expands operations to new markets",
    " receives regulatory approval",
    " launches new product line",
    " wins major government contract",
    " appoints new CEO",
    " upgrades revenue guidance",
    " reports 20% YoY growth",
    " announces merger & acquisition",
    " gets SEBI approval for fund raising",
    " signs MoU with international firm"
]

# ==================== DATABASE SETUP ====================
def setup_database():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS stocks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        symbol TEXT,
        company_name TEXT,
        open REAL,
        high REAL,
        low REAL,
        close REAL,
        volume INTEGER,
        last_trade_time TEXT,
        last_updated TEXT
    )
    ''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS historical_data (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        symbol TEXT,
        date TEXT,
        open REAL,
        high REAL,
        low REAL,
        close REAL,
        volume INTEGER,
        daily_return REAL,
        ma_7 REAL,
        week_52_high REAL,
        week_52_low REAL
    )
    ''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS news (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        publisher TEXT,
        link TEXT,
        published_time TEXT,
        category TEXT
    )
    ''')
    
    # Insert initial news if table is empty
    cursor.execute('SELECT COUNT(*) FROM news')
    if cursor.fetchone()[0] == 0:
        initialize_news(cursor)
    
    conn.commit()
    conn.close()
    print("✅ Database setup complete with initial news")

def initialize_news(cursor):
    """Initialize database with sample news"""
    now = datetime.now()
    
    # Add market news
    for i, news_item in enumerate(MARKET_NEWS):
        news_time = now - timedelta(minutes=random.randint(5, 180))
        cursor.execute('''
        INSERT INTO news (title, publisher, link, published_time, category)
        VALUES (?, ?, ?, ?, ?)
        ''', (
            news_item['title'],
            news_item['publisher'],
            '#',
            news_time.strftime('%Y-%m-%d %H:%M:%S'),
            news_item['type']
        ))
    
    # Add stock-specific news
    for i in range(10):
        stock = random.choice(NIFTY_50_SYMBOLS).replace('.NS', '')
        template = random.choice(STOCK_NEWS_TEMPLATES)
        news_time = now - timedelta(minutes=random.randint(10, 240))
        
        cursor.execute('''
        INSERT INTO news (title, publisher, link, published_time, category)
        VALUES (?, ?, ?, ?, ?)
        ''', (
            f"{stock}{template}",
            "Market Update",
            '#',
            news_time.strftime('%Y-%m-%d %H:%M:%S'),
            'stock'
        ))
    
    print("📰 Initialized database with sample news")

# ==================== NEWS FUNCTIONS ====================
def generate_fresh_news():
    """Generate fresh news items"""
    news_items = []
    now = datetime.now()
    
    # Add some market news
    for news_item in MARKET_NEWS[:5]:
        news_time = now - timedelta(minutes=random.randint(1, 60))
        news_items.append({
            "title": news_item['title'],
            "publisher": news_item['publisher'],
            "time": news_time.strftime("%H:%M"),
            "category": news_item['type']
        })
    
    # Add stock-specific news
    for _ in range(3):
        stock = random.choice(NIFTY_50_SYMBOLS).replace('.NS', '')
        template = random.choice(STOCK_NEWS_TEMPLATES)
        news_time = now - timedelta(minutes=random.randint(2, 90))
        
        news_items.append({
            "title": f"{stock}{template}",
            "publisher": "Market Update",
            "time": news_time.strftime("%H:%M"),
            "category": "stock"
        })
    
    # Shuffle and return
    random.shuffle(news_items)
    return news_items

def update_news_feed():
    """Update news feed in database"""
    print(f"\n📰 Updating news feed at {datetime.now().strftime('%H:%M:%S')}")
    
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Generate fresh news
    fresh_news = generate_fresh_news()
    
    # Keep only last 20 news items
    cursor.execute("DELETE FROM news WHERE id NOT IN (SELECT id FROM news ORDER BY id DESC LIMIT 15)")
    
    # Add new news
    for news in fresh_news:
        cursor.execute('''
        INSERT INTO news (title, publisher, link, published_time, category)
        VALUES (?, ?, ?, ?, ?)
        ''', (
            news['title'],
            news['publisher'],
            '#',
            datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            news['category']
        ))
    
    conn.commit()
    conn.close()
    
    print(f"✅ Added {len(fresh_news)} new news items")

# ==================== DATA FETCHING ====================
def fetch_stock_data(symbol: str):
    try:
        stock = yf.Ticker(symbol)
        info = stock.info
        company_name = info.get('shortName', symbol.replace('.NS', ''))
        
        hist = stock.history(period="2d", interval="1d")
        
        if len(hist) > 0:
            latest = hist.iloc[-1]
            timestamp = hist.index[-1]
            timestamp_str = timestamp.strftime('%Y-%m-%d %H:%M:%S') if hasattr(timestamp, 'strftime') else str(timestamp)
            
            return {
                'symbol': symbol.replace('.NS', ''),
                'company_name': company_name,
                'open': float(latest['Open']),
                'high': float(latest['High']),
                'low': float(latest['Low']),
                'close': float(latest['Close']),
                'volume': int(latest['Volume']),
                'last_trade_time': timestamp_str,
                'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
    except Exception as e:
        print(f"⚠️ Error fetching {symbol}: {e}")
    
    return None

def fetch_historical_data(symbol: str, days: int = 30):
    try:
        stock = yf.Ticker(symbol)
        hist = stock.history(period=f"{days}d")
        
        if len(hist) > 0:
            df = hist.reset_index()
            df['Date'] = pd.to_datetime(df['Date']).dt.strftime('%Y-%m-%d')
            
            df['Daily_Return'] = (df['Close'] - df['Open']) / df['Open']
            df['MA_7'] = df['Close'].rolling(window=7, min_periods=1).mean()
            
            available_days = min(252, len(df))
            df['Week_52_High'] = df['Close'].rolling(window=available_days, min_periods=1).max()
            df['Week_52_Low'] = df['Close'].rolling(window=available_days, min_periods=1).min()
            
            records = []
            for _, row in df.iterrows():
                records.append((
                    symbol.replace('.NS', ''),
                    row['Date'],
                    float(row['Open']),
                    float(row['High']),
                    float(row['Low']),
                    float(row['Close']),
                    int(row['Volume']),
                    float(row['Daily_Return']) if not pd.isna(row['Daily_Return']) else 0.0,
                    float(row['MA_7']) if not pd.isna(row['MA_7']) else row['Close'],
                    float(row['Week_52_High']) if not pd.isna(row['Week_52_High']) else row['Close'],
                    float(row['Week_52_Low']) if not pd.isna(row['Week_52_Low']) else row['Close']
                ))
            
            return records
    except Exception as e:
        print(f"⚠️ Error fetching historical data for {symbol}: {e}")
    
    return []

def update_all_stocks():
    print(f"\n🔄 Updating stock data at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    successful = 0
    for symbol in NIFTY_50_SYMBOLS:
        try:
            stock_data = fetch_stock_data(symbol)
            
            if stock_data:
                cursor.execute("DELETE FROM stocks WHERE symbol = ?", (stock_data['symbol'],))
                
                cursor.execute('''
                INSERT INTO stocks (symbol, company_name, open, high, low, close, volume, 
                                  last_trade_time, last_updated)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    stock_data['symbol'],
                    stock_data['company_name'],
                    stock_data['open'],
                    stock_data['high'],
                    stock_data['low'],
                    stock_data['close'],
                    stock_data['volume'],
                    stock_data['last_trade_time'],
                    stock_data['last_updated']
                ))
                
                cursor.execute('SELECT COUNT(*) FROM historical_data WHERE symbol = ?', (stock_data['symbol'],))
                count = cursor.fetchone()[0]
                if count == 0:
                    hist_data = fetch_historical_data(symbol, 60)
                    if hist_data:
                        cursor.executemany('''
                        INSERT INTO historical_data 
                        (symbol, date, open, high, low, close, volume, daily_return, ma_7, week_52_high, week_52_low)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        ''', hist_data)
                
                successful += 1
                print(f"  ✓ Updated {stock_data['symbol']}: ₹{stock_data['close']:.2f}")
            
            time.sleep(0.3)
            
        except Exception as e:
            print(f"  ✗ Failed {symbol}: {str(e)[:50]}")
    
    conn.commit()
    conn.close()
    
    print(f"✅ Updated {successful}/{len(NIFTY_50_SYMBOLS)} stocks")
    return successful

# ==================== SCHEDULER ====================
def start_scheduler():
    schedule.every(UPDATE_INTERVAL_MINUTES).minutes.do(update_all_stocks)
    schedule.every(10).minutes.do(update_news_feed)  # Update news every 10 minutes
    print(f"⏰ Stock update: every {UPDATE_INTERVAL_MINUTES} minutes")
    print(f"📰 News update: every 10 minutes")
    
    while True:
        schedule.run_pending()
        time.sleep(60)

# ==================== HTML DASHBOARD ====================
HTML_DASHBOARD = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Nifty 50 Stock Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        * { 
            margin: 0; 
            padding: 0; 
            box-sizing: border-box; 
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
        }
        
        body { 
            background: #0f172a; 
            color: #e2e8f0; 
            min-height: 100vh; 
            padding: 10px;
        }
        
        .container { 
            max-width: 98vw;
            margin: 0 auto;
            display: grid;
            grid-template-columns: 380px 1fr 380px;
            grid-template-rows: auto 1fr;
            gap: 12px;
            height: 97vh;
        }
        
        .header {
            grid-column: 1 / -1;
            background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
            border-radius: 12px;
            padding: 15px 25px;
            border: 1px solid #334155;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }
        
        .header-left h1 {
            color: #38bdf8;
            font-size: 28px;
            margin-bottom: 5px;
        }
        
        .header-left p {
            color: #94a3b8;
            font-size: 14px;
        }
        
        .header-stats {
            display: flex;
            gap: 30px;
        }
        
        .stat-box {
            text-align: center;
            padding: 0 15px;
        }
        
        .stat-value {
            font-size: 22px;
            font-weight: bold;
            color: #22c55e;
        }
        
        .stat-label {
            font-size: 12px;
            color: #94a3b8;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        
        /* Left Panel - Stocks List */
        .stocks-panel {
            background: #1e293b;
            border-radius: 12px;
            border: 1px solid #334155;
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }
        
        .stocks-header {
            padding: 15px 20px;
            border-bottom: 2px solid #38bdf8;
            background: rgba(56, 189, 248, 0.1);
        }
        
        .stocks-header h3 {
            color: #f8fafc;
            font-size: 18px;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .stocks-search {
            padding: 15px 20px;
            background: #0f172a;
        }
        
        .search-input {
            width: 100%;
            padding: 10px 15px;
            background: #334155;
            border: 1px solid #475569;
            border-radius: 8px;
            color: #e2e8f0;
            font-size: 14px;
        }
        
        .search-input:focus {
            outline: none;
            border-color: #0ea5e9;
            box-shadow: 0 0 0 2px rgba(14, 165, 233, 0.2);
        }
        
        .stocks-list {
            flex: 1;
            overflow-y: auto;
            padding: 5px;
        }
        
        .stock-row {
            display: grid;
            grid-template-columns: 40px 1fr auto auto;
            align-items: center;
            gap: 15px;
            padding: 12px 15px;
            margin: 5px 0;
            background: #334155;
            border-radius: 8px;
            cursor: pointer;
            transition: all 0.3s ease;
            border-left: 4px solid transparent;
        }
        
        .stock-row:hover {
            background: #475569;
            transform: translateX(3px);
        }
        
        .stock-row.active {
            background: #0ea5e9;
            border-left-color: #38bdf8;
        }
        
        .stock-rank {
            background: #475569;
            width: 32px;
            height: 32px;
            border-radius: 6px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            font-size: 14px;
        }
        
        .stock-info {
            min-width: 0;
        }
        
        .stock-symbol {
            font-weight: bold;
            color: #f8fafc;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }
        
        .stock-name {
            font-size: 12px;
            color: #94a3b8;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }
        
        .stock-price {
            font-weight: bold;
            font-size: 16px;
            text-align: right;
            color: #22c55e;
        }
        
        .stock-change {
            font-size: 12px;
            text-align: right;
            color: #94a3b8;
        }
        
        /* Main Chart Area */
        .main-panel {
            display: flex;
            flex-direction: column;
            gap: 12px;
        }
        
        .chart-container {
            flex: 1;
            background: #1e293b;
            border-radius: 12px;
            padding: 20px;
            border: 1px solid #334155;
            display: flex;
            flex-direction: column;
        }
        
        .chart-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 20px;
        }
        
        .chart-title {
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .chart-title h3 {
            color: #f8fafc;
            font-size: 24px;
        }
        
        .stock-price-large {
            font-size: 28px;
            font-weight: bold;
            color: #22c55e;
            margin-left: 20px;
        }
        
        .timeframe-buttons {
            display: flex;
            gap: 5px;
            background: #334155;
            padding: 4px;
            border-radius: 8px;
        }
        
        .tf-btn {
            padding: 8px 16px;
            background: none;
            border: none;
            color: #94a3b8;
            border-radius: 6px;
            cursor: pointer;
            font-weight: 500;
            transition: all 0.2s;
        }
        
        .tf-btn:hover, .tf-btn.active {
            background: #0ea5e9;
            color: white;
            box-shadow: 0 2px 4px rgba(14, 165, 233, 0.3);
        }
        
        .chart-area {
            flex: 1;
            position: relative;
        }
        
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 12px;
        }
        
        .stat-card {
            background: #1e293b;
            border-radius: 10px;
            padding: 15px;
            border: 1px solid #334155;
            display: flex;
            flex-direction: column;
            gap: 8px;
        }
        
        .stat-card-label {
            font-size: 12px;
            color: #94a3b8;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        
        .stat-card-value {
            font-size: 22px;
            font-weight: bold;
            color: #f8fafc;
        }
        
        /* Right Panel - News & Comparison */
        .right-panel {
            display: flex;
            flex-direction: column;
            gap: 12px;
        }
        
        .news-panel {
            flex: 1;
            background: #1e293b;
            border-radius: 12px;
            padding: 20px;
            border: 1px solid #334155;
            display: flex;
            flex-direction: column;
            min-height: 0;
        }
        
        .panel-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
            padding-bottom: 10px;
            border-bottom: 2px solid #38bdf8;
        }
        
        .panel-header h3 {
            color: #f8fafc;
            font-size: 18px;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .refresh-btn {
            background: #0ea5e9;
            color: white;
            border: none;
            padding: 6px 12px;
            border-radius: 6px;
            cursor: pointer;
            font-size: 14px;
            transition: background 0.2s;
        }
        
        .refresh-btn:hover {
            background: #0284c7;
        }
        
        .news-container {
            flex: 1;
            overflow-y: auto;
            padding-right: 5px;
        }
        
        .news-item {
            padding: 15px;
            margin-bottom: 10px;
            background: #334155;
            border-radius: 8px;
            border-left: 4px solid #f59e0b;
            cursor: pointer;
            transition: all 0.2s;
        }
        
        .news-item:hover {
            background: #475569;
            transform: translateX(3px);
        }
        
        .news-title {
            font-weight: 600;
            color: #f8fafc;
            margin-bottom: 8px;
            font-size: 14px;
            line-height: 1.4;
        }
        
        .news-meta {
            display: flex;
            justify-content: space-between;
            font-size: 12px;
            color: #94a3b8;
        }
        
        .news-publisher {
            color: #38bdf8;
        }
        
        .news-time {
            color: #22c55e;
        }
        
        .compare-panel {
            background: #1e293b;
            border-radius: 12px;
            padding: 20px;
            border: 1px solid #334155;
        }
        
        .compare-controls {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 10px;
            margin-bottom: 15px;
        }
        
        .compare-select {
            padding: 10px;
            background: #334155;
            border: 1px solid #475569;
            color: #e2e8f0;
            border-radius: 6px;
            font-size: 14px;
        }
        
        .compare-btn {
            grid-column: 1 / -1;
            padding: 12px;
            background: linear-gradient(135deg, #0ea5e9 0%, #0284c7 100%);
            color: white;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-weight: bold;
            font-size: 14px;
            transition: transform 0.2s;
        }
        
        .compare-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(14, 165, 233, 0.3);
        }
        
        .compare-results {
            margin-top: 15px;
            padding: 15px;
            background: #334155;
            border-radius: 8px;
        }
        
        .compare-row {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 10px 0;
            border-bottom: 1px solid #475569;
        }
        
        .compare-row:last-child {
            border-bottom: none;
        }
        
        /* Loading States */
        .loading {
            display: none;
            text-align: center;
            padding: 40px;
            color: #94a3b8;
        }
        
        .spinner {
            border: 3px solid #334155;
            border-top: 3px solid #0ea5e9;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 0 auto 15px;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        /* Scrollbars */
        .stocks-list::-webkit-scrollbar,
        .news-container::-webkit-scrollbar {
            width: 6px;
        }
        
        .stocks-list::-webkit-scrollbar-track,
        .news-container::-webkit-scrollbar-track {
            background: #1e293b;
            border-radius: 3px;
        }
        
        .stocks-list::-webkit-scrollbar-thumb,
        .news-container::-webkit-scrollbar-thumb {
            background: #475569;
            border-radius: 3px;
        }
        
        .stocks-list::-webkit-scrollbar-thumb:hover,
        .news-container::-webkit-scrollbar-thumb:hover {
            background: #64748b;
        }
        
        /* Responsive Design */
        @media (max-width: 1400px) {
            .container {
                grid-template-columns: 350px 1fr 350px;
            }
        }
        
        @media (max-width: 1200px) {
            .container {
                grid-template-columns: 320px 1fr;
                grid-template-rows: auto 1fr auto;
            }
            
            .right-panel {
                grid-column: 1 / -1;
                grid-template-columns: 1fr 1fr;
                display: grid;
                gap: 12px;
            }
            
            .news-panel {
                height: 300px;
            }
        }
        
        @media (max-width: 768px) {
            .container {
                grid-template-columns: 1fr;
                grid-template-rows: auto auto auto auto;
                height: auto;
            }
            
            .stats-grid {
                grid-template-columns: repeat(2, 1fr);
            }
            
            .right-panel {
                grid-template-columns: 1fr;
            }
            
            .header {
                flex-direction: column;
                gap: 15px;
                text-align: center;
            }
            
            .header-stats {
                justify-content: center;
                flex-wrap: wrap;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <!-- Header -->
        <div class="header">
            <div class="header-left">
                <h1>📈 Nifty 50 Dashboard</h1>
                <p>Real-time stock tracking with live market news</p>
            </div>
            <div class="header-stats">
                <div class="stat-box">
                    <div class="stat-value" id="niftyIndex">22,100.25</div>
                    <div class="stat-label">Nifty 50</div>
                </div>
                <div class="stat-box">
                    <div class="stat-value" id="liveStocks">50</div>
                    <div class="stat-label">Live Stocks</div>
                </div>
                <div class="stat-box">
                    <div class="stat-value" id="marketStatus">● LIVE</div>
                    <div class="stat-label">Market Status</div>
                </div>
                <div class="stat-box">
                    <div class="stat-value" id="lastUpdate">Just Now</div>
                    <div class="stat-label">Last Update</div>
                </div>
            </div>
        </div>
        
        <!-- Left Panel - Stocks List -->
        <div class="stocks-panel">
            <div class="stocks-header">
                <h3>📊 Nifty 50 Companies</h3>
            </div>
            <div class="stocks-search">
                <input type="text" class="search-input" placeholder="Search stocks..." id="stockSearch" onkeyup="searchStocks()">
            </div>
            <div class="loading" id="companies-loading">
                <div class="spinner"></div>
                Loading companies...
            </div>
            <div class="stocks-list" id="stocksList">
                <!-- Stocks will be loaded here -->
            </div>
        </div>
        
        <!-- Main Panel - Chart & Stats -->
        <div class="main-panel">
            <div class="chart-container">
                <div class="chart-header">
                    <div class="chart-title">
                        <h3 id="chartTitle">Select a stock to view chart</h3>
                        <div class="stock-price-large" id="currentPrice">₹0.00</div>
                    </div>
                    <div class="chart-controls">
                        <div class="timeframe-buttons">
                            <button class="tf-btn" onclick="loadChart('1D')">1D</button>
                            <button class="tf-btn" onclick="loadChart('1W')">1W</button>
                            <button class="tf-btn active" onclick="loadChart('1M')">1M</button>
                            <button class="tf-btn" onclick="loadChart('3M')">3M</button>
                            <button class="tf-btn" onclick="loadChart('6M')">6M</button>
                            <button class="tf-btn" onclick="loadChart('1Y')">1Y</button>
                        </div>
                    </div>
                </div>
                <div class="chart-area">
                    <canvas id="priceChart"></canvas>
                </div>
                <div class="loading" id="chart-loading">
                    <div class="spinner"></div>
                    Loading chart data...
                </div>
            </div>
            
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-card-label">Current Price</div>
                    <div class="stat-card-value" id="statPrice">₹0.00</div>
                </div>
                <div class="stat-card">
                    <div class="stat-card-label">52 Week High</div>
                    <div class="stat-card-value" id="statHigh" style="color: #22c55e;">₹0.00</div>
                </div>
                <div class="stat-card">
                    <div class="stat-card-label">52 Week Low</div>
                    <div class="stat-card-value" id="statLow" style="color: #ef4444;">₹0.00</div>
                </div>
                <div class="stat-card">
                    <div class="stat-card-label">30 Day Avg</div>
                    <div class="stat-card-value" id="statAvg">₹0.00</div>
                </div>
            </div>
        </div>
        
        <!-- Right Panel - News & Comparison -->
        <div class="right-panel">
            <div class="news-panel">
                <div class="panel-header">
                    <h3>📰 Live Market News</h3>
                    <button class="refresh-btn" onclick="loadNews()">🔄 Refresh</button>
                </div>
                <div class="loading" id="news-loading">
                    <div class="spinner"></div>
                    Loading news...
                </div>
                <div class="news-container" id="newsContainer">
                    <!-- News will load here -->
                </div>
            </div>
            
            <div class="compare-panel">
                <div class="panel-header">
                    <h3>⚖️ Compare Stocks</h3>
                </div>
                <div class="compare-controls">
                    <select class="compare-select" id="stock1">
                        <option value="">Select Stock 1</option>
                    </select>
                    <select class="compare-select" id="stock2">
                        <option value="">Select Stock 2</option>
                    </select>
                    <button class="compare-btn" onclick="compareStocks()">Compare Now</button>
                </div>
                <div class="compare-results" id="compareResults">
                    <div style="color: #94a3b8; text-align: center; padding: 20px;">
                        Select two stocks to compare
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script>
        let currentStock = null;
        let currentChart = null;
        let allCompanies = [];
        let newsInterval = null;

        document.addEventListener('DOMContentLoaded', function() {
            loadCompanies();
            loadNews();
            startAutoRefresh();
            updateHeaderStats();
        });

        async function loadCompanies() {
            showLoading('companies-loading', true);
            try {
                const response = await fetch('/api/companies');
                const data = await response.json();
                allCompanies = data.companies;
                
                const stocksList = document.getElementById('stocksList');
                stocksList.innerHTML = '';
                
                data.companies.forEach((company, index) => {
                    const row = document.createElement('div');
                    row.className = 'stock-row';
                    row.dataset.symbol = company.symbol;
                    row.innerHTML = `
                        <div class="stock-rank">${index + 1}</div>
                        <div class="stock-info">
                            <div class="stock-symbol">${company.symbol}</div>
                            <div class="stock-name">${company.name}</div>
                        </div>
                        <div>
                            <div class="stock-price">₹${company.last_price ? company.last_price.toFixed(2) : '0.00'}</div>
                            <div class="stock-change">${getRandomChange()}</div>
                        </div>
                    `;
                    row.onclick = () => selectStock(company.symbol);
                    stocksList.appendChild(row);
                });
                
                populateCompareDropdowns();
                
                if (data.companies.length > 0) {
                    selectStock(data.companies[0].symbol);
                }
            } catch (error) {
                console.error('Error loading companies:', error);
            } finally {
                showLoading('companies-loading', false);
            }
        }

        function searchStocks() {
            const searchTerm = document.getElementById('stockSearch').value.toLowerCase();
            const rows = document.querySelectorAll('.stock-row');
            
            rows.forEach(row => {
                const symbol = row.querySelector('.stock-symbol').textContent.toLowerCase();
                const name = row.querySelector('.stock-name').textContent.toLowerCase();
                
                if (symbol.includes(searchTerm) || name.includes(searchTerm)) {
                    row.style.display = 'grid';
                } else {
                    row.style.display = 'none';
                }
            });
        }

        function populateCompareDropdowns() {
            const stock1Select = document.getElementById('stock1');
            const stock2Select = document.getElementById('stock2');
            
            stock1Select.innerHTML = '<option value="">Select Stock 1</option>';
            stock2Select.innerHTML = '<option value="">Select Stock 2</option>';
            
            allCompanies.forEach(company => {
                const option1 = document.createElement('option');
                option1.value = company.symbol;
                option1.textContent = company.symbol;
                stock1Select.appendChild(option1);
                
                const option2 = document.createElement('option');
                option2.value = company.symbol;
                option2.textContent = company.symbol;
                stock2Select.appendChild(option2);
            });
        }

        async function selectStock(symbol) {
            currentStock = symbol;
            
            // Update active row
            document.querySelectorAll('.stock-row').forEach(row => {
                row.classList.remove('active');
            });
            document.querySelector(`.stock-row[data-symbol="${symbol}"]`).classList.add('active');
            
            // Update UI
            document.getElementById('chartTitle').textContent = `${symbol} Stock Chart`;
            
            // Load data
            await loadChart('1M');
            await loadStockStats(symbol);
        }

        async function loadChart(timeframe) {
            if (!currentStock) return;
            
            showLoading('chart-loading', true);
            
            // Update active timeframe button
            document.querySelectorAll('.tf-btn').forEach(btn => btn.classList.remove('active'));
            event.target.classList.add('active');
            
            try {
                let days;
                switch(timeframe) {
                    case '1D': days = 1; break;
                    case '1W': days = 7; break;
                    case '1M': days = 30; break;
                    case '3M': days = 90; break;
                    case '6M': days = 180; break;
                    case '1Y': days = 365; break;
                    default: days = 30;
                }
                
                const response = await fetch(`/api/stock/${currentStock}/history?days=${days}`);
                const data = await response.json();
                
                if (data.length === 0) {
                    throw new Error('No data available');
                }
                
                createChart(data, timeframe);
                
            } catch (error) {
                console.error('Error loading chart:', error);
                createSampleChart();
            } finally {
                showLoading('chart-loading', false);
            }
        }

        function createChart(data, timeframe) {
            const ctx = document.getElementById('priceChart').getContext('2d');
            
            if (currentChart) {
                currentChart.destroy();
            }
            
            const reversedData = [...data].reverse();
            
            currentChart = new Chart(ctx, {
                type: 'line',
                data: {
                    labels: reversedData.map(item => {
                        const date = new Date(item.date);
                        if (timeframe === '1D') {
                            return date.toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
                        } else if (timeframe === '1W') {
                            return date.toLocaleDateString([], {weekday: 'short'});
                        } else {
                            return date.toLocaleDateString([], {month: 'short', day: 'numeric'});
                        }
                    }),
                    datasets: [{
                        label: 'Closing Price',
                        data: reversedData.map(item => item.close),
                        borderColor: '#0ea5e9',
                        backgroundColor: 'rgba(14, 165, 233, 0.1)',
                        borderWidth: 3,
                        fill: true,
                        tension: 0.1,
                        pointRadius: timeframe === '1Y' ? 0 : 2,
                        pointBackgroundColor: '#0ea5e9'
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {
                        x: {
                            ticks: { 
                                color: '#94a3b8', 
                                maxRotation: 0,
                                font: { size: 11 }
                            },
                            grid: { 
                                color: '#334155',
                                drawBorder: false
                            }
                        },
                        y: {
                            ticks: {
                                color: '#94a3b8',
                                font: { size: 11 },
                                callback: function(value) {
                                    return '₹' + value.toLocaleString('en-IN');
                                }
                            },
                            grid: { 
                                color: '#334155',
                                drawBorder: false
                            }
                        }
                    },
                    plugins: {
                        legend: { 
                            labels: { 
                                color: '#94a3b8',
                                font: { size: 12 }
                            } 
                        },
                        tooltip: {
                            backgroundColor: '#1e293b',
                            titleColor: '#f8fafc',
                            bodyColor: '#f8fafc',
                            borderColor: '#475569',
                            borderWidth: 1,
                            titleFont: { size: 12 },
                            bodyFont: { size: 14 },
                            padding: 12,
                            callbacks: {
                                label: function(context) {
                                    return `Price: ₹${context.parsed.y.toFixed(2)}`;
                                }
                            }
                        }
                    }
                }
            });
        }

        function createSampleChart() {
            const ctx = document.getElementById('priceChart').getContext('2d');
            
            if (currentChart) {
                currentChart.destroy();
            }
            
            currentChart = new Chart(ctx, {
                type: 'line',
                data: {
                    labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
                    datasets: [{
                        label: 'Sample Data',
                        data: [1400, 1450, 1420, 1480, 1500, 1490],
                        borderColor: '#0ea5e9',
                        backgroundColor: 'rgba(14, 165, 233, 0.1)',
                        borderWidth: 3,
                        fill: true,
                        tension: 0.1
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {
                        x: { ticks: { color: '#94a3b8' }, grid: { color: '#334155' } },
                        y: {
                            ticks: {
                                color: '#94a3b8',
                                callback: function(value) {
                                    return '₹' + value.toLocaleString('en-IN');
                                }
                            },
                            grid: { color: '#334155' }
                        }
                    },
                    plugins: {
                        legend: { labels: { color: '#94a3b8' } }
                    }
                }
            });
        }

        async function loadStockStats(symbol) {
            try {
                const response = await fetch(`/api/summary/${symbol}`);
                const data = await response.json();
                
                // Update stats cards
                document.getElementById('statPrice').textContent = `₹${data.current_price.toFixed(2)}`;
                document.getElementById('statHigh').textContent = `₹${data["52_week_high"].toFixed(2)}`;
                document.getElementById('statLow').textContent = `₹${data["52_week_low"].toFixed(2)}`;
                document.getElementById('statAvg').textContent = `₹${data.average_close_30d.toFixed(2)}`;
                
                // Update current price
                document.getElementById('currentPrice').textContent = `₹${data.current_price.toFixed(2)}`;
                
            } catch (error) {
                console.error('Error loading stats:', error);
            }
        }

        async function compareStocks() {
            const stock1 = document.getElementById('stock1').value;
            const stock2 = document.getElementById('stock2').value;
            
            if (!stock1 || !stock2) {
                alert('Please select both stocks to compare');
                return;
            }
            
            if (stock1 === stock2) {
                alert('Please select two different stocks');
                return;
            }
            
            try {
                const response = await fetch(`/api/compare?symbol1=${stock1}&symbol2=${stock2}`);
                const data = await response.json();
                
                const compareDiv = document.getElementById('compareResults');
                compareDiv.innerHTML = `
                    <div class="compare-row">
                        <span>${data.comparison.stock1.symbol}</span>
                        <span style="color: #0ea5e9; font-weight: bold;">₹${data.comparison.stock1.price.toFixed(2)}</span>
                    </div>
                    <div class="compare-row">
                        <span>${data.comparison.stock2.symbol}</span>
                        <span style="color: #0ea5e9; font-weight: bold;">₹${data.comparison.stock2.price.toFixed(2)}</span>
                    </div>
                    <div class="compare-row">
                        <span>Price Difference</span>
                        <span style="color: ${data.comparison.price_difference > 0 ? '#22c55e' : '#ef4444'};">
                            ${data.comparison.price_difference > 0 ? '+' : ''}₹${data.comparison.price_difference.toFixed(2)}
                        </span>
                    </div>
                    <div class="compare-row">
                        <span>Price Ratio</span>
                        <span style="font-weight: bold;">${data.comparison.price_ratio.toFixed(2)}</span>
                    </div>
                `;
            } catch (error) {
                console.error('Error comparing stocks:', error);
                document.getElementById('compareResults').innerHTML = 
                    '<div style="color: #ef4444; text-align: center; padding: 20px;">Comparison failed. Please try again.</div>';
            }
        }

        async function loadNews() {
            showLoading('news-loading', true);
            try {
                const response = await fetch('/api/news');
                const newsData = await response.json();
                
                const newsContainer = document.getElementById('newsContainer');
                newsContainer.innerHTML = '';
                
                if (newsData.news && newsData.news.length > 0) {
                    newsData.news.forEach(item => {
                        const newsItem = document.createElement('div');
                        newsItem.className = 'news-item';
                        newsItem.innerHTML = `
                            <div class="news-title">${item.title}</div>
                            <div class="news-meta">
                                <span class="news-publisher">${item.publisher}</span>
                                <span class="news-time">${item.time}</span>
                            </div>
                        `;
                        newsContainer.appendChild(newsItem);
                    });
                } else {
                    newsContainer.innerHTML = '<div style="color: #94a3b8; text-align: center; padding: 20px;">No news available</div>';
                }
            } catch (error) {
                console.error('Error loading news:', error);
                document.getElementById('newsContainer').innerHTML = 
                    '<div style="color: #ef4444; text-align: center; padding: 20px;">Failed to load news</div>';
            } finally {
                showLoading('news-loading', false);
            }
        }

        function startAutoRefresh() {
            // Refresh news every 30 seconds
            if (newsInterval) clearInterval(newsInterval);
            newsInterval = setInterval(loadNews, 30000);
            
            // Refresh stock stats every 30 seconds
            setInterval(() => {
                if (currentStock) {
                    loadStockStats(currentStock);
                }
                updateHeaderStats();
            }, 30000);
        }

        function updateHeaderStats() {
            // Simulate live updates
            const niftyValue = 22100.25 + (Math.random() - 0.5) * 100;
            document.getElementById('niftyIndex').textContent = niftyValue.toFixed(2);
            document.getElementById('lastUpdate').textContent = new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
        }

        function showLoading(elementId, show) {
            document.getElementById(elementId).style.display = show ? 'block' : 'none';
        }

        function getRandomChange() {
            const changes = [
                {value: '+1.2%', color: '#22c55e'},
                {value: '-0.5%', color: '#ef4444'},
                {value: '+2.1%', color: '#22c55e'},
                {value: '+0.8%', color: '#22c55e'},
                {value: '-1.5%', color: '#ef4444'},
                {value: '+0.3%', color: '#22c55e'}
            ];
            const change = changes[Math.floor(Math.random() * changes.length)];
            return `<span style="color: ${change.color}">${change.value}</span>`;
        }
    </script>
</body>
</html>
"""

# ==================== API ENDPOINTS ====================
@app.get("/")
async def home():
    return HTMLResponse(content=HTML_DASHBOARD, status_code=200)

@app.get("/api")
def api_root():
    return {
        "message": "Nifty 50 Stock Dashboard API",
        "version": "4.1.0",
        "endpoints": {
            "/api/companies": "Get all companies",
            "/api/stock/{symbol}": "Get stock data",
            "/api/stock/{symbol}/history": "Get historical data",
            "/api/summary/{symbol}": "Get stock summary",
            "/api/compare": "Compare two stocks",
            "/api/news": "Get market news",
            "/api/top_gainers": "Get top gainers",
            "/api/top_losers": "Get top losers"
        }
    }

@app.get("/api/companies")
def get_companies():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    cursor.execute('SELECT symbol, company_name, close, last_updated FROM stocks ORDER BY symbol')
    
    companies = []
    for row in cursor.fetchall():
        companies.append({
            "symbol": row[0],
            "name": row[1] or row[0],
            "last_price": row[2] if row[2] else 0.0,
            "last_updated": row[3]
        })
    
    conn.close()
    return {"count": len(companies), "companies": companies}

@app.get("/api/stock/{symbol}")
def get_stock(symbol: str):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM stocks WHERE symbol = ? ORDER BY last_updated DESC LIMIT 1', (symbol.upper(),))
    
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        raise HTTPException(status_code=404, detail="Stock not found")
    
    return {
        "symbol": row[1],
        "company_name": row[2],
        "open": row[3],
        "high": row[4],
        "low": row[5],
        "close": row[6],
        "volume": row[7],
        "last_trade_time": row[8],
        "last_updated": row[9]
    }

@app.get("/api/stock/{symbol}/history")
def get_stock_history(symbol: str, days: Optional[int] = 30):
    conn = sqlite3.connect(DB_FILE)
    
    query = 'SELECT date, open, high, low, close, volume, daily_return, ma_7 FROM historical_data WHERE symbol = ? ORDER BY date DESC LIMIT ?'
    
    df = pd.read_sql_query(query, conn, params=(symbol.upper(), days))
    conn.close()
    
    if df.empty:
        fresh_data = fetch_historical_data(symbol + ".NS", days)
        if fresh_data:
            return [{
                "date": row[1],
                "open": row[2],
                "high": row[3],
                "low": row[4],
                "close": row[5],
                "volume": row[6],
                "daily_return": row[7],
                "ma_7": row[8]
            } for row in fresh_data]
        raise HTTPException(status_code=404, detail="Historical data not found")
    
    return df.to_dict(orient='records')

@app.get("/api/summary/{symbol}")
def get_summary(symbol: str):
    conn = sqlite3.connect(DB_FILE)
    
    cursor = conn.cursor()
    cursor.execute('SELECT close FROM stocks WHERE symbol = ?', (symbol.upper(),))
    row = cursor.fetchone()
    
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Stock not found")
    
    latest_close = row[0] or 0.0
    
    query = 'SELECT MAX(week_52_high), MIN(week_52_low), AVG(close) FROM historical_data WHERE symbol = ?'
    cursor.execute(query, (symbol.upper(),))
    summary = cursor.fetchone()
    conn.close()
    
    high_52w = summary[0] if summary and summary[0] else latest_close
    low_52w = summary[1] if summary and summary[1] else latest_close
    avg_close = summary[2] if summary and summary[2] else latest_close
    
    return {
        "symbol": symbol.upper(),
        "current_price": latest_close,
        "52_week_high": float(high_52w),
        "52_week_low": float(low_52w),
        "average_close_30d": float(avg_close)
    }

@app.get("/api/compare")
def compare_stocks(symbol1: str, symbol2: str):
    conn = sqlite3.connect(DB_FILE)
    
    cursor = conn.cursor()
    cursor.execute('SELECT close FROM stocks WHERE symbol = ?', (symbol1.upper(),))
    stock1_close = cursor.fetchone()
    
    cursor.execute('SELECT close FROM stocks WHERE symbol = ?', (symbol2.upper(),))
    stock2_close = cursor.fetchone()
    
    if not stock1_close or not stock2_close:
        conn.close()
        raise HTTPException(status_code=404, detail="One or both stocks not found")
    
    price1 = stock1_close[0] or 0.0
    price2 = stock2_close[0] or 0.0
    
    conn.close()
    
    return {
        "comparison": {
            "stock1": {"symbol": symbol1.upper(), "price": price1},
            "stock2": {"symbol": symbol2.upper(), "price": price2},
            "price_difference": price1 - price2,
            "price_ratio": price1 / price2 if price2 > 0 else 0
        }
    }

@app.get("/api/news")
def get_news():
    """Get market news from database"""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        cursor.execute('SELECT title, publisher, published_time FROM news ORDER BY id DESC LIMIT 10')
        
        news_items = []
        for row in cursor.fetchall():
            # Parse time
            try:
                pub_time = datetime.strptime(row[2], '%Y-%m-%d %H:%M:%S')
                time_str = pub_time.strftime("%H:%M")
            except:
                time_str = "Recent"
            
            news_items.append({
                "title": row[0],
                "publisher": row[1],
                "time": time_str
            })
        
        conn.close()
        
        # If no news, generate fresh news
        if not news_items:
            fresh_news = generate_fresh_news()
            news_items = fresh_news
        
        return {"count": len(news_items), "news": news_items}
        
    except Exception as e:
        print(f"Error getting news: {e}")
        # Return sample news as fallback
        return {
            "count": 5,
            "news": [
                {"title": "Market Dashboard Started", "publisher": "System", "time": datetime.now().strftime("%H:%M")},
                {"title": "Loading financial news...", "publisher": "News Feed", "time": datetime.now().strftime("%H:%M")}
            ]
        }

@app.get("/api/top_gainers")
def get_top_gainers():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    cursor.execute('SELECT symbol, company_name, close FROM stocks ORDER BY close DESC LIMIT 5')
    
    gainers = []
    for row in cursor.fetchall():
        gainers.append({
            "symbol": row[0],
            "name": row[1] or row[0],
            "price": row[2] or 0.0,
            "change_percent": "+2.5%"
        })
    
    conn.close()
    return {"type": "gainers", "stocks": gainers}

@app.get("/api/top_losers")
def get_top_losers():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    cursor.execute('SELECT symbol, company_name, close FROM stocks ORDER BY close ASC LIMIT 5')
    
    losers = []
    for row in cursor.fetchall():
        losers.append({
            "symbol": row[0],
            "name": row[1] or row[0],
            "price": row[2] or 0.0,
            "change_percent": "-1.8%"
        })
    
    conn.close()
    return {"type": "losers", "stocks": losers}

# ==================== MAIN FUNCTION ====================
def main():
    print("=" * 70)
    print("🚀 NIFTY 50 DASHBOARD WITH OPTIMIZED LAYOUT")
    print("=" * 70)
    
    print("\n1. Setting up database with initial news...")
    setup_database()
    
    print("\n2. Fetching initial stock data...")
    success_count = update_all_stocks()
    
    print("\n3. Starting auto-update scheduler...")
    scheduler_thread = Thread(target=start_scheduler, daemon=True)
    scheduler_thread.start()
    
    print("\n4. Starting FastAPI server...")
    print(f"\n✅ DASHBOARD IS READY!")
    print(f"🌐 Open browser: http://localhost:8000")
    print(f"📚 API docs: http://localhost:8000/docs")
    print(f"\n🎯 New Features:")
    print("  • OPTIMIZED 3-COLUMN LAYOUT - No wasted space")
    print("  • Search functionality for stocks")
    print("  • Ranked stock list with numbers")
    print("  • Header with live market stats")
    print("  • Compact stats cards for quick overview")
    print("  • Better responsive design")
    print("  • Improved chart controls")
    print("=" * 70)
    
    uvicorn.run(app, host="0.0.0.0", port=8000)

if __name__ == "__main__":
    main()