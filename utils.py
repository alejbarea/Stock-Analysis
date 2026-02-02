"""
Utility functions for stock analysis application.
"""
from datetime import datetime
import pandas as pd


def format_large_number(num):
    """
    Format large numbers into readable strings (K, M, B, T).
    
    Args:
        num: Number to format
        
    Returns:
        Formatted string representation
    """
    if num is None or pd.isna(num):
        return "N/A"
    
    num = float(num)
    if abs(num) >= 1e12:
        return f"${num/1e12:.2f}T"
    elif abs(num) >= 1e9:
        return f"${num/1e9:.2f}B"
    elif abs(num) >= 1e6:
        return f"${num/1e6:.2f}M"
    elif abs(num) >= 1e3:
        return f"${num/1e3:.2f}K"
    else:
        return f"${num:.2f}"


def format_percentage(value, decimals=2):
    """
    Format a decimal value as percentage.
    
    Args:
        value: Decimal value to format
        decimals: Number of decimal places
        
    Returns:
        Formatted percentage string
    """
    if value is None or pd.isna(value):
        return "N/A"
    return f"{value * 100:.{decimals}f}%"


def format_ratio(value, decimals=2):
    """
    Format a ratio value.
    
    Args:
        value: Ratio value to format
        decimals: Number of decimal places
        
    Returns:
        Formatted ratio string
    """
    if value is None or pd.isna(value):
        return "N/A"
    return f"{value:.{decimals}f}"


def safe_divide(numerator, denominator):
    """
    Safely divide two numbers, handling zero division.
    
    Args:
        numerator: The numerator
        denominator: The denominator
        
    Returns:
        Division result or None if invalid
    """
    try:
        if denominator is None or denominator == 0 or pd.isna(denominator):
            return None
        if numerator is None or pd.isna(numerator):
            return None
        return numerator / denominator
    except (TypeError, ZeroDivisionError):
        return None


def get_date_range(period='1y'):
    """
    Get start and end dates for a given period.
    
    Args:
        period: Period string ('1m', '3m', '6m', '1y', '2y', '5y')
        
    Returns:
        Tuple of (start_date, end_date)
    """
    end_date = datetime.now()
    
    period_days = {
        '1m': 30,
        '3m': 90,
        '6m': 180,
        '1y': 365,
        '2y': 730,
        '5y': 1825
    }
    
    days = period_days.get(period, 365)
    start_date = end_date - pd.Timedelta(days=days)
    
    return start_date, end_date


def validate_ticker(ticker):
    """
    Validate a stock ticker symbol.
    
    Args:
        ticker: Stock ticker symbol
        
    Returns:
        Cleaned ticker string or None if invalid
    """
    if not ticker or not isinstance(ticker, str):
        return None
    
    # Clean the ticker
    ticker = ticker.strip().upper()
    
    # Basic validation: alphanumeric with optional dots/dashes
    if not all(c.isalnum() or c in '.-' for c in ticker):
        return None
    
    if len(ticker) > 10 or len(ticker) < 1:
        return None
    
    return ticker


def calculate_cagr(start_value, end_value, years):
    """
    Calculate Compound Annual Growth Rate.
    
    Args:
        start_value: Starting value
        end_value: Ending value
        years: Number of years
        
    Returns:
        CAGR as decimal or None if invalid
    """
    if start_value is None or end_value is None or years is None:
        return None
    if start_value <= 0 or years <= 0:
        return None
    
    try:
        return (end_value / start_value) ** (1 / years) - 1
    except (TypeError, ZeroDivisionError, ValueError):
        return None


def get_rating(value, thresholds, labels):
    """
    Get a rating label based on value and thresholds.
    
    Args:
        value: Value to rate
        thresholds: List of threshold values (ascending)
        labels: List of labels (one more than thresholds)
        
    Returns:
        Rating label string
    """
    if value is None or pd.isna(value):
        return "N/A"
    
    for i, threshold in enumerate(thresholds):
        if value < threshold:
            return labels[i]
    return labels[-1]


def interpret_signal(value, bearish_threshold, bullish_threshold):
    """
    Interpret a technical indicator value as signal.
    
    Args:
        value: Indicator value
        bearish_threshold: Threshold below which is bearish
        bullish_threshold: Threshold above which is bullish
        
    Returns:
        Signal string: 'Bullish', 'Bearish', or 'Neutral'
    """
    if value is None or pd.isna(value):
        return "N/A"
    
    if value < bearish_threshold:
        return "Bearish"
    elif value > bullish_threshold:
        return "Bullish"
    else:
        return "Neutral"
