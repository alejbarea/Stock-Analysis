<!-- Use this file to provide workspace-specific custom instructions to Copilot. -->

# Stock Analysis Application

## Project Overview
A comprehensive Python stock analysis tool that performs fundamental analysis, technical analysis, and sentiment analysis on user-specified stocks.

## Features
- Fetch financial statements (balance sheet, income statement, cash flow)
- Calculate financial ratios (P/E, P/B, ROE, ROA, debt ratios)
- Company valuation (DCF model)
- Technical indicators (RSI, MACD, moving averages, Bollinger bands)
- News sentiment analysis
- Generate comprehensive analysis reports

## Tech Stack
- Python 3.10+
- yfinance for stock data
- pandas & numpy for data processing
- plotly for visualizations
- requests & beautifulsoup4 for web scraping
- textblob/nltk for sentiment analysis

## Project Structure
- `main.py` - Entry point and CLI interface
- `fundamental_analysis.py` - Financial ratios and valuation
- `technical_analysis.py` - Price data and technical indicators
- `sentiment_analysis.py` - News fetching and sentiment scoring
- `report_generator.py` - Comprehensive report creation
- `utils.py` - Helper functions
