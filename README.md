# Stock Analysis Tool

A comprehensive Python application for stock analysis that combines fundamental analysis, technical analysis, and sentiment analysis to generate investment insights.

## Features

### 📊 Fundamental Analysis
- **Financial Statements**: Fetches balance sheet, income statement, and cash flow data
- **Financial Ratios**: 
  - Profitability: ROE, ROA, Gross Margin, Net Margin
  - Liquidity: Current Ratio, Quick Ratio, Cash Ratio
  - Leverage: Debt-to-Equity, Debt-to-Assets, Interest Coverage
  - Valuation: P/E, P/B, P/S, PEG, EV/EBITDA
- **DCF Valuation**: Intrinsic value calculation using Discounted Cash Flow model

### 📈 Technical Analysis
- **Price Data**: Historical prices, 52-week range, volume analysis
- **Technical Indicators**:
  - Moving Averages (SMA 20, 50, 200 & EMA 12, 26)
  - RSI (Relative Strength Index)
  - MACD (Moving Average Convergence Divergence)
  - Bollinger Bands
  - Stochastic Oscillator
  - ATR (Average True Range)
  - VWAP (Volume Weighted Average Price)
- **Trend Analysis**: Identifies market trends and volatility
- **Support/Resistance**: Key price levels

### 📰 Sentiment Analysis
- **News Aggregation**: Fetches latest news from Yahoo Finance and Finviz
- **Sentiment Scoring**: NLP-based sentiment analysis using TextBlob
- **Trend Tracking**: Monitors sentiment changes over time
- **Key Headlines**: Highlights most positive and negative news

### 📋 Comprehensive Reports
- **Investment Recommendation**: BUY/HOLD/SELL based on weighted scoring
- **Text Reports**: Detailed analysis saved to file
- **Interactive Charts**: Price charts with technical indicators (Plotly)

## Installation

### Prerequisites
- Python 3.10 or higher
- pip package manager

### Setup

1. Clone or download this repository:
```bash
cd "Stock Analysis"
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Download NLTK data (required for TextBlob):
```bash
python -c "import nltk; nltk.download('punkt')"
```

## Usage

### Interactive Mode
```bash
python main.py
```
Follow the prompts to enter a stock ticker and view the analysis.

### Command Line Mode
```bash
# Analyze a specific stock
python main.py AAPL

# Save report to file
python main.py MSFT --save

# Save interactive price chart
python main.py GOOGL --chart

# Save both report and chart
python main.py TSLA --all

# Specify output directory
python main.py AMZN --all --output ./reports
```

### As a Module
```python
from report_generator import generate_stock_report

# Generate comprehensive report
report = generate_stock_report("AAPL")
print(report.generate_text_report())

# Access individual analyses
from fundamental_analysis import analyze_stock_fundamentals
from technical_analysis import analyze_stock_technicals
from sentiment_analysis import analyze_stock_sentiment

fundamental = analyze_stock_fundamentals("AAPL")
technical = analyze_stock_technicals("AAPL")
sentiment = analyze_stock_sentiment("AAPL")
```

## Project Structure

```
Stock Analysis/
├── main.py                  # Entry point and CLI interface
├── fundamental_analysis.py  # Financial ratios and valuation
├── technical_analysis.py    # Price data and technical indicators
├── sentiment_analysis.py    # News fetching and sentiment scoring
├── report_generator.py      # Comprehensive report creation
├── utils.py                 # Helper functions
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## Example Output

```
╔══════════════════════════════════════════════════════════════╗
║                    STOCK ANALYSIS TOOL                       ║
║         Fundamental | Technical | Sentiment Analysis         ║
╚══════════════════════════════════════════════════════════════╝

================================================================================
COMPREHENSIVE STOCK ANALYSIS REPORT
Ticker: AAPL
Generated: 2026-02-02 14:30:00
================================================================================

COMPANY OVERVIEW
────────────────────────────────────
Name: Apple Inc.
Sector: Technology
Industry: Consumer Electronics
Market Cap: $3.21T

INVESTMENT RECOMMENDATION
────────────────────────────────────

>>> BUY <<<

Generally positive outlook with some mixed signals

Overall Score: 65.2/100
  • Fundamental Score: 72.0/100
  • Technical Score: 58.0/100
  • Sentiment Score: 61.5/100
...
```

## Dependencies

| Package | Purpose |
|---------|---------|
| yfinance | Stock data and financial statements |
| pandas | Data manipulation and analysis |
| numpy | Numerical computations |
| plotly | Interactive charts and visualizations |
| requests | HTTP requests for web scraping |
| beautifulsoup4 | HTML parsing for news extraction |
| textblob | Natural language processing for sentiment |
| lxml | XML/HTML parsing |

## Limitations

- Data availability depends on Yahoo Finance API
- Sentiment analysis is based on news headlines only
- DCF valuation uses simplified assumptions
- Not all stocks have complete financial data
- News sources are limited to Yahoo Finance and Finviz

## Disclaimer

⚠️ **This tool is for educational and informational purposes only.**

- Not financial advice
- Always do your own research
- Consult with a qualified financial advisor
- Past performance does not guarantee future results
- Market conditions can change rapidly

## Contributing

Feel free to submit issues and enhancement requests!

## License

MIT License - Feel free to use and modify as needed.
