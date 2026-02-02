"""
Technical Analysis Module

Performs technical analysis including:
- Price data retrieval
- Technical indicators (RSI, MACD, Moving Averages, Bollinger Bands)
- Trend analysis
- Support and resistance levels
"""
import yfinance as yf
import pandas as pd
import numpy as np
from utils import interpret_signal


class TechnicalAnalysis:
    """Class to perform technical analysis on a stock."""
    
    def __init__(self, ticker, period='1y'):
        """
        Initialize technical analysis for a stock.
        
        Args:
            ticker: Stock ticker symbol
            period: Data period ('1m', '3m', '6m', '1y', '2y', '5y')
        """
        self.ticker = ticker.upper()
        self.period = period
        self.stock = yf.Ticker(self.ticker)
        self.data = None
        self.indicators = {}
        
    def fetch_data(self):
        """Fetch historical price data."""
        try:
            self.data = self.stock.history(period=self.period)
            if self.data.empty:
                print(f"No price data available for {self.ticker}")
                return False
            return True
        except Exception as e:
            print(f"Error fetching price data for {self.ticker}: {e}")
            return False
    
    def calculate_sma(self, window):
        """
        Calculate Simple Moving Average.
        
        Args:
            window: Number of periods for moving average
            
        Returns:
            Series with SMA values
        """
        if self.data is None or self.data.empty:
            return None
        return self.data['Close'].rolling(window=window).mean()
    
    def calculate_ema(self, window):
        """
        Calculate Exponential Moving Average.
        
        Args:
            window: Number of periods for moving average
            
        Returns:
            Series with EMA values
        """
        if self.data is None or self.data.empty:
            return None
        return self.data['Close'].ewm(span=window, adjust=False).mean()
    
    def calculate_rsi(self, window=14):
        """
        Calculate Relative Strength Index.
        
        Args:
            window: RSI period (default 14)
            
        Returns:
            Series with RSI values
        """
        if self.data is None or self.data.empty:
            return None
        
        delta = self.data['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    def calculate_macd(self, fast=12, slow=26, signal=9):
        """
        Calculate MACD (Moving Average Convergence Divergence).
        
        Args:
            fast: Fast EMA period
            slow: Slow EMA period
            signal: Signal line period
            
        Returns:
            Dict with MACD line, signal line, and histogram
        """
        if self.data is None or self.data.empty:
            return None
        
        ema_fast = self.data['Close'].ewm(span=fast, adjust=False).mean()
        ema_slow = self.data['Close'].ewm(span=slow, adjust=False).mean()
        
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()
        histogram = macd_line - signal_line
        
        return {
            'macd_line': macd_line,
            'signal_line': signal_line,
            'histogram': histogram
        }
    
    def calculate_bollinger_bands(self, window=20, num_std=2):
        """
        Calculate Bollinger Bands.
        
        Args:
            window: Moving average period
            num_std: Number of standard deviations
            
        Returns:
            Dict with upper, middle, and lower bands
        """
        if self.data is None or self.data.empty:
            return None
        
        middle = self.data['Close'].rolling(window=window).mean()
        std = self.data['Close'].rolling(window=window).std()
        
        upper = middle + (std * num_std)
        lower = middle - (std * num_std)
        
        return {
            'upper': upper,
            'middle': middle,
            'lower': lower
        }
    
    def calculate_stochastic(self, k_window=14, d_window=3):
        """
        Calculate Stochastic Oscillator.
        
        Args:
            k_window: %K period
            d_window: %D smoothing period
            
        Returns:
            Dict with %K and %D values
        """
        if self.data is None or self.data.empty:
            return None
        
        low_min = self.data['Low'].rolling(window=k_window).min()
        high_max = self.data['High'].rolling(window=k_window).max()
        
        k = 100 * ((self.data['Close'] - low_min) / (high_max - low_min))
        d = k.rolling(window=d_window).mean()
        
        return {
            'k': k,
            'd': d
        }
    
    def calculate_atr(self, window=14):
        """
        Calculate Average True Range (volatility indicator).
        
        Args:
            window: ATR period
            
        Returns:
            Series with ATR values
        """
        if self.data is None or self.data.empty:
            return None
        
        high = self.data['High']
        low = self.data['Low']
        close = self.data['Close']
        
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        
        true_range = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = true_range.rolling(window=window).mean()
        
        return atr
    
    def calculate_vwap(self):
        """
        Calculate Volume Weighted Average Price.
        
        Returns:
            Series with VWAP values
        """
        if self.data is None or self.data.empty:
            return None
        
        typical_price = (self.data['High'] + self.data['Low'] + self.data['Close']) / 3
        vwap = (typical_price * self.data['Volume']).cumsum() / self.data['Volume'].cumsum()
        
        return vwap
    
    def calculate_all_indicators(self):
        """Calculate all technical indicators."""
        if self.data is None:
            return {}
        
        self.indicators = {
            'sma_20': self.calculate_sma(20),
            'sma_50': self.calculate_sma(50),
            'sma_200': self.calculate_sma(200),
            'ema_12': self.calculate_ema(12),
            'ema_26': self.calculate_ema(26),
            'rsi': self.calculate_rsi(),
            'macd': self.calculate_macd(),
            'bollinger_bands': self.calculate_bollinger_bands(),
            'stochastic': self.calculate_stochastic(),
            'atr': self.calculate_atr(),
            'vwap': self.calculate_vwap()
        }
        
        return self.indicators
    
    def get_current_price_info(self):
        """Get current price and basic statistics."""
        if self.data is None or self.data.empty:
            return {}
        
        current_price = self.data['Close'].iloc[-1]
        
        return {
            'current_price': current_price,
            'open': self.data['Open'].iloc[-1],
            'high': self.data['High'].iloc[-1],
            'low': self.data['Low'].iloc[-1],
            'volume': self.data['Volume'].iloc[-1],
            '52w_high': self.data['High'].max(),
            '52w_low': self.data['Low'].min(),
            'avg_volume': self.data['Volume'].mean(),
            'price_change_1d': ((current_price / self.data['Close'].iloc[-2]) - 1) if len(self.data) > 1 else 0,
            'price_change_1w': ((current_price / self.data['Close'].iloc[-5]) - 1) if len(self.data) > 5 else 0,
            'price_change_1m': ((current_price / self.data['Close'].iloc[-21]) - 1) if len(self.data) > 21 else 0
        }
    
    def get_signals(self):
        """Generate trading signals based on indicators."""
        if not self.indicators:
            self.calculate_all_indicators()
        
        signals = {}
        current_price = self.data['Close'].iloc[-1]
        
        # RSI Signal
        rsi = self.indicators.get('rsi')
        if rsi is not None and not rsi.empty:
            rsi_value = rsi.iloc[-1]
            signals['rsi'] = {
                'value': rsi_value,
                'signal': interpret_signal(rsi_value, 30, 70),
                'interpretation': 'Oversold' if rsi_value < 30 else ('Overbought' if rsi_value > 70 else 'Neutral')
            }
        
        # MACD Signal
        macd = self.indicators.get('macd')
        if macd is not None:
            macd_value = macd['macd_line'].iloc[-1]
            signal_value = macd['signal_line'].iloc[-1]
            histogram = macd['histogram'].iloc[-1]
            
            macd_signal = 'Bullish' if histogram > 0 else 'Bearish'
            signals['macd'] = {
                'macd_line': macd_value,
                'signal_line': signal_value,
                'histogram': histogram,
                'signal': macd_signal,
                'interpretation': 'MACD above signal line' if histogram > 0 else 'MACD below signal line'
            }
        
        # Moving Average Signal
        sma_20 = self.indicators.get('sma_20')
        sma_50 = self.indicators.get('sma_50')
        sma_200 = self.indicators.get('sma_200')
        
        if sma_20 is not None and sma_50 is not None:
            sma_20_val = sma_20.iloc[-1]
            sma_50_val = sma_50.iloc[-1]
            
            if current_price > sma_20_val > sma_50_val:
                ma_signal = 'Bullish'
                ma_interp = 'Price above both 20 and 50 SMA (uptrend)'
            elif current_price < sma_20_val < sma_50_val:
                ma_signal = 'Bearish'
                ma_interp = 'Price below both 20 and 50 SMA (downtrend)'
            else:
                ma_signal = 'Neutral'
                ma_interp = 'Mixed signals from moving averages'
            
            signals['moving_averages'] = {
                'sma_20': sma_20_val,
                'sma_50': sma_50_val,
                'sma_200': sma_200.iloc[-1] if sma_200 is not None else None,
                'signal': ma_signal,
                'interpretation': ma_interp
            }
        
        # Bollinger Bands Signal
        bb = self.indicators.get('bollinger_bands')
        if bb is not None:
            upper = bb['upper'].iloc[-1]
            lower = bb['lower'].iloc[-1]
            middle = bb['middle'].iloc[-1]
            
            if current_price > upper:
                bb_signal = 'Overbought'
                bb_interp = 'Price above upper band (potential reversal)'
            elif current_price < lower:
                bb_signal = 'Oversold'
                bb_interp = 'Price below lower band (potential reversal)'
            else:
                bb_signal = 'Neutral'
                bb_interp = 'Price within Bollinger Bands'
            
            signals['bollinger_bands'] = {
                'upper': upper,
                'middle': middle,
                'lower': lower,
                'signal': bb_signal,
                'interpretation': bb_interp
            }
        
        # Stochastic Signal
        stoch = self.indicators.get('stochastic')
        if stoch is not None:
            k = stoch['k'].iloc[-1]
            d = stoch['d'].iloc[-1]
            
            if k > 80 and d > 80:
                stoch_signal = 'Overbought'
            elif k < 20 and d < 20:
                stoch_signal = 'Oversold'
            else:
                stoch_signal = 'Neutral'
            
            signals['stochastic'] = {
                'k': k,
                'd': d,
                'signal': stoch_signal,
                'interpretation': f'%K: {k:.1f}, %D: {d:.1f}'
            }
        
        return signals
    
    def get_trend_analysis(self):
        """Analyze overall price trend."""
        if self.data is None or len(self.data) < 50:
            return {'trend': 'Insufficient data'}
        
        current_price = self.data['Close'].iloc[-1]
        price_30d_ago = self.data['Close'].iloc[-30] if len(self.data) > 30 else self.data['Close'].iloc[0]
        price_90d_ago = self.data['Close'].iloc[-90] if len(self.data) > 90 else self.data['Close'].iloc[0]
        
        short_term_change = ((current_price / price_30d_ago) - 1) * 100
        medium_term_change = ((current_price / price_90d_ago) - 1) * 100
        
        # Determine trend
        if short_term_change > 5 and medium_term_change > 10:
            trend = 'Strong Uptrend'
        elif short_term_change > 0 and medium_term_change > 0:
            trend = 'Uptrend'
        elif short_term_change < -5 and medium_term_change < -10:
            trend = 'Strong Downtrend'
        elif short_term_change < 0 and medium_term_change < 0:
            trend = 'Downtrend'
        else:
            trend = 'Sideways/Consolidation'
        
        # Calculate volatility
        volatility = self.data['Close'].pct_change().std() * np.sqrt(252) * 100  # Annualized
        
        return {
            'trend': trend,
            'short_term_change': short_term_change,
            'medium_term_change': medium_term_change,
            'volatility': volatility,
            'volatility_assessment': 'High' if volatility > 40 else ('Moderate' if volatility > 20 else 'Low')
        }
    
    def get_support_resistance(self):
        """Identify potential support and resistance levels."""
        if self.data is None or len(self.data) < 20:
            return {}
        
        # Simple method: use recent highs/lows and moving averages
        recent_high = self.data['High'].tail(20).max()
        recent_low = self.data['Low'].tail(20).min()
        
        sma_50 = self.data['Close'].rolling(50).mean().iloc[-1] if len(self.data) >= 50 else None
        sma_200 = self.data['Close'].rolling(200).mean().iloc[-1] if len(self.data) >= 200 else None
        
        return {
            'resistance_1': recent_high,
            'support_1': recent_low,
            'sma_50_level': sma_50,
            'sma_200_level': sma_200
        }
    
    def get_technical_summary(self):
        """Get complete technical analysis summary."""
        self.calculate_all_indicators()
        
        return {
            'price_info': self.get_current_price_info(),
            'signals': self.get_signals(),
            'trend_analysis': self.get_trend_analysis(),
            'support_resistance': self.get_support_resistance()
        }


def analyze_stock_technicals(ticker, period='1y'):
    """
    Main function to perform technical analysis.
    
    Args:
        ticker: Stock ticker symbol
        period: Data period
        
    Returns:
        TechnicalAnalysis object with all data
    """
    analysis = TechnicalAnalysis(ticker, period)
    
    if not analysis.fetch_data():
        print(f"Failed to fetch price data for {ticker}")
        return None
    
    return analysis


if __name__ == "__main__":
    # Test with a sample ticker
    ticker = "AAPL"
    analysis = analyze_stock_technicals(ticker)
    
    if analysis:
        summary = analysis.get_technical_summary()
        
        print(f"\n=== Technical Analysis for {ticker} ===\n")
        
        price_info = summary['price_info']
        print(f"Current Price: ${price_info['current_price']:.2f}")
        print(f"52-Week High: ${price_info['52w_high']:.2f}")
        print(f"52-Week Low: ${price_info['52w_low']:.2f}")
        
        print("\n--- Trend Analysis ---")
        trend = summary['trend_analysis']
        print(f"Overall Trend: {trend['trend']}")
        print(f"30-Day Change: {trend['short_term_change']:.2f}%")
        print(f"90-Day Change: {trend['medium_term_change']:.2f}%")
        print(f"Volatility: {trend['volatility']:.2f}% ({trend['volatility_assessment']})")
        
        print("\n--- Signals ---")
        for indicator, data in summary['signals'].items():
            print(f"{indicator.upper()}: {data['signal']} - {data.get('interpretation', '')}")
