"""
Report Generator Module

Generates comprehensive stock analysis reports combining:
- Fundamental analysis
- Technical analysis
- Sentiment analysis
- Overall investment recommendation
"""
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime

from fundamental_analysis import FundamentalAnalysis
from technical_analysis import TechnicalAnalysis
from sentiment_analysis import SentimentAnalysis
from utils import format_large_number, format_percentage, format_ratio


class ReportGenerator:
    """Class to generate comprehensive stock analysis reports."""
    
    def __init__(self, ticker):
        """
        Initialize report generator for a stock.
        
        Args:
            ticker: Stock ticker symbol
        """
        self.ticker = ticker.upper()
        self.fundamental = None
        self.technical = None
        self.sentiment = None
        self.report_data = {}
        
    def run_analysis(self):
        """Run all analysis modules."""
        print(f"Running comprehensive analysis for {self.ticker}...")
        
        # Fundamental Analysis
        print("  - Performing fundamental analysis...")
        self.fundamental = FundamentalAnalysis(self.ticker)
        if self.fundamental.fetch_data():
            self.report_data['fundamental'] = self.fundamental.get_financial_summary()
        else:
            print("    Warning: Could not fetch fundamental data")
            self.report_data['fundamental'] = None
        
        # Technical Analysis
        print("  - Performing technical analysis...")
        self.technical = TechnicalAnalysis(self.ticker)
        if self.technical.fetch_data():
            self.report_data['technical'] = self.technical.get_technical_summary()
        else:
            print("    Warning: Could not fetch technical data")
            self.report_data['technical'] = None
        
        # Sentiment Analysis
        print("  - Performing sentiment analysis...")
        self.sentiment = SentimentAnalysis(self.ticker)
        self.sentiment.fetch_all_news()
        self.sentiment.analyze_news_sentiment()
        self.report_data['sentiment'] = self.sentiment.get_sentiment_summary()
        
        print("Analysis complete!")
        return self.report_data
    
    def calculate_overall_score(self):
        """
        Calculate overall investment score based on all analyses.
        
        Returns:
            Dict with scores and recommendation
        """
        scores = {
            'fundamental_score': 0,
            'technical_score': 0,
            'sentiment_score': 0,
            'overall_score': 0
        }
        weights = {
            'fundamental': 0.4,
            'technical': 0.35,
            'sentiment': 0.25
        }
        
        # Fundamental Score (0-100)
        if self.report_data.get('fundamental'):
            fund_data = self.report_data['fundamental']
            ratios = fund_data.get('ratios', {})
            
            fund_score = 50  # Start neutral
            
            # Profitability
            prof = ratios.get('profitability', {})
            if prof.get('roe'):
                if prof['roe'] > 0.15:
                    fund_score += 10
                elif prof['roe'] > 0.10:
                    fund_score += 5
                elif prof['roe'] < 0:
                    fund_score -= 10
            
            if prof.get('net_margin'):
                if prof['net_margin'] > 0.15:
                    fund_score += 10
                elif prof['net_margin'] > 0.05:
                    fund_score += 5
                elif prof['net_margin'] < 0:
                    fund_score -= 10
            
            # Liquidity
            liq = ratios.get('liquidity', {})
            if liq.get('current_ratio'):
                if liq['current_ratio'] > 2:
                    fund_score += 5
                elif liq['current_ratio'] < 1:
                    fund_score -= 10
            
            # Leverage
            lev = ratios.get('leverage', {})
            if lev.get('debt_to_equity'):
                if lev['debt_to_equity'] < 0.5:
                    fund_score += 10
                elif lev['debt_to_equity'] > 2:
                    fund_score -= 10
            
            # Valuation
            val = ratios.get('valuation', {})
            if val.get('pe_ratio'):
                if val['pe_ratio'] < 15:
                    fund_score += 5
                elif val['pe_ratio'] > 40:
                    fund_score -= 5
            
            # DCF
            dcf = fund_data.get('dcf_valuation', {})
            if dcf.get('margin_of_safety'):
                if dcf['margin_of_safety'] > 0.2:
                    fund_score += 15
                elif dcf['margin_of_safety'] > 0:
                    fund_score += 5
                elif dcf['margin_of_safety'] < -0.2:
                    fund_score -= 10
            
            scores['fundamental_score'] = max(0, min(100, fund_score))
        
        # Technical Score (0-100)
        if self.report_data.get('technical'):
            tech_data = self.report_data['technical']
            signals = tech_data.get('signals', {})
            
            tech_score = 50  # Start neutral
            
            # Count bullish/bearish signals
            for indicator, data in signals.items():
                signal = data.get('signal', '').lower()
                if signal == 'bullish':
                    tech_score += 8
                elif signal == 'bearish':
                    tech_score -= 8
                elif signal == 'oversold':
                    tech_score += 5  # Potential buy opportunity
                elif signal == 'overbought':
                    tech_score -= 5  # Potential sell signal
            
            # Trend analysis
            trend = tech_data.get('trend_analysis', {})
            trend_status = trend.get('trend', '').lower()
            if 'strong uptrend' in trend_status:
                tech_score += 10
            elif 'uptrend' in trend_status:
                tech_score += 5
            elif 'strong downtrend' in trend_status:
                tech_score -= 10
            elif 'downtrend' in trend_status:
                tech_score -= 5
            
            scores['technical_score'] = max(0, min(100, tech_score))
        
        # Sentiment Score (0-100)
        if self.report_data.get('sentiment'):
            sent_data = self.report_data['sentiment']
            agg = sent_data.get('aggregate', {})
            
            # Convert polarity (-1 to 1) to score (0-100)
            polarity = agg.get('average_polarity', 0)
            sent_score = 50 + (polarity * 50)
            
            # Adjust for trend
            trend = sent_data.get('trend', {})
            if trend.get('trend') == 'Improving':
                sent_score += 10
            elif trend.get('trend') == 'Declining':
                sent_score -= 10
            
            scores['sentiment_score'] = max(0, min(100, sent_score))
        
        # Calculate weighted overall score
        total_weight = 0
        weighted_sum = 0
        
        if scores['fundamental_score'] > 0:
            weighted_sum += scores['fundamental_score'] * weights['fundamental']
            total_weight += weights['fundamental']
        
        if scores['technical_score'] > 0:
            weighted_sum += scores['technical_score'] * weights['technical']
            total_weight += weights['technical']
        
        if scores['sentiment_score'] > 0:
            weighted_sum += scores['sentiment_score'] * weights['sentiment']
            total_weight += weights['sentiment']
        
        if total_weight > 0:
            scores['overall_score'] = weighted_sum / total_weight
        
        # Generate recommendation
        overall = scores['overall_score']
        if overall >= 70:
            scores['recommendation'] = 'STRONG BUY'
            scores['recommendation_text'] = 'Strong fundamentals, positive technical signals, and favorable market sentiment'
        elif overall >= 60:
            scores['recommendation'] = 'BUY'
            scores['recommendation_text'] = 'Generally positive outlook with some mixed signals'
        elif overall >= 45:
            scores['recommendation'] = 'HOLD'
            scores['recommendation_text'] = 'Mixed signals - monitor for clearer direction'
        elif overall >= 35:
            scores['recommendation'] = 'SELL'
            scores['recommendation_text'] = 'Negative signals outweigh positive indicators'
        else:
            scores['recommendation'] = 'STRONG SELL'
            scores['recommendation_text'] = 'Significant concerns across multiple analysis dimensions'
        
        return scores
    
    def create_price_chart(self):
        """Create interactive price chart with technical indicators."""
        if not self.technical or self.technical.data is None:
            return None
        
        data = self.technical.data
        indicators = self.technical.indicators if self.technical.indicators else self.technical.calculate_all_indicators()
        
        fig = make_subplots(
            rows=3, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.05,
            row_heights=[0.6, 0.2, 0.2],
            subplot_titles=(f'{self.ticker} Price', 'Volume', 'RSI')
        )
        
        # Candlestick chart
        fig.add_trace(
            go.Candlestick(
                x=data.index,
                open=data['Open'],
                high=data['High'],
                low=data['Low'],
                close=data['Close'],
                name='Price'
            ),
            row=1, col=1
        )
        
        # Moving averages
        if indicators.get('sma_20') is not None:
            fig.add_trace(
                go.Scatter(x=data.index, y=indicators['sma_20'], name='SMA 20', line=dict(color='orange', width=1)),
                row=1, col=1
            )
        
        if indicators.get('sma_50') is not None:
            fig.add_trace(
                go.Scatter(x=data.index, y=indicators['sma_50'], name='SMA 50', line=dict(color='blue', width=1)),
                row=1, col=1
            )
        
        # Bollinger Bands
        bb = indicators.get('bollinger_bands')
        if bb is not None:
            fig.add_trace(
                go.Scatter(x=data.index, y=bb['upper'], name='BB Upper', line=dict(color='gray', dash='dash', width=1)),
                row=1, col=1
            )
            fig.add_trace(
                go.Scatter(x=data.index, y=bb['lower'], name='BB Lower', line=dict(color='gray', dash='dash', width=1), fill='tonexty', fillcolor='rgba(128,128,128,0.1)'),
                row=1, col=1
            )
        
        # Volume
        colors = ['red' if data['Close'].iloc[i] < data['Open'].iloc[i] else 'green' for i in range(len(data))]
        fig.add_trace(
            go.Bar(x=data.index, y=data['Volume'], name='Volume', marker_color=colors),
            row=2, col=1
        )
        
        # RSI
        if indicators.get('rsi') is not None:
            fig.add_trace(
                go.Scatter(x=data.index, y=indicators['rsi'], name='RSI', line=dict(color='purple')),
                row=3, col=1
            )
            # Add RSI levels
            fig.add_hline(y=70, line_dash="dash", line_color="red", row=3, col=1)
            fig.add_hline(y=30, line_dash="dash", line_color="green", row=3, col=1)
        
        fig.update_layout(
            title=f'{self.ticker} Technical Analysis',
            xaxis_rangeslider_visible=False,
            height=800,
            showlegend=True
        )
        
        return fig
    
    def generate_text_report(self):
        """Generate a comprehensive text report."""
        if not self.report_data:
            self.run_analysis()
        
        scores = self.calculate_overall_score()
        
        report = []
        report.append("=" * 80)
        report.append(f"COMPREHENSIVE STOCK ANALYSIS REPORT")
        report.append(f"Ticker: {self.ticker}")
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("=" * 80)
        
        # Company Overview
        if self.report_data.get('fundamental'):
            info = self.report_data['fundamental'].get('company_info', {})
            report.append("\n" + "─" * 40)
            report.append("COMPANY OVERVIEW")
            report.append("─" * 40)
            report.append(f"Name: {info.get('name', 'N/A')}")
            report.append(f"Sector: {info.get('sector', 'N/A')}")
            report.append(f"Industry: {info.get('industry', 'N/A')}")
            report.append(f"Market Cap: {format_large_number(info.get('market_cap'))}")
        
        # Overall Score & Recommendation
        report.append("\n" + "─" * 40)
        report.append("INVESTMENT RECOMMENDATION")
        report.append("─" * 40)
        report.append(f"\n>>> {scores['recommendation']} <<<")
        report.append(f"\n{scores['recommendation_text']}")
        report.append(f"\nOverall Score: {scores['overall_score']:.1f}/100")
        report.append(f"  • Fundamental Score: {scores['fundamental_score']:.1f}/100")
        report.append(f"  • Technical Score: {scores['technical_score']:.1f}/100")
        report.append(f"  • Sentiment Score: {scores['sentiment_score']:.1f}/100")
        
        # Fundamental Analysis Summary
        if self.report_data.get('fundamental'):
            report.append("\n" + "─" * 40)
            report.append("FUNDAMENTAL ANALYSIS")
            report.append("─" * 40)
            
            ratios = self.report_data['fundamental'].get('ratios', {})
            
            # Valuation
            val = ratios.get('valuation', {})
            report.append("\nValuation Metrics:")
            report.append(f"  P/E Ratio: {format_ratio(val.get('pe_ratio'))}")
            report.append(f"  Forward P/E: {format_ratio(val.get('forward_pe'))}")
            report.append(f"  P/B Ratio: {format_ratio(val.get('pb_ratio'))}")
            report.append(f"  EV/EBITDA: {format_ratio(val.get('ev_to_ebitda'))}")
            
            # Profitability
            prof = ratios.get('profitability', {})
            report.append("\nProfitability:")
            report.append(f"  Gross Margin: {format_percentage(prof.get('gross_margin'))}")
            report.append(f"  Net Margin: {format_percentage(prof.get('net_margin'))}")
            report.append(f"  ROE: {format_percentage(prof.get('roe'))}")
            report.append(f"  ROA: {format_percentage(prof.get('roa'))}")
            
            # DCF Valuation
            dcf = self.report_data['fundamental'].get('dcf_valuation', {})
            if dcf and not dcf.get('error'):
                report.append("\nDCF Valuation:")
                report.append(f"  Current Price: ${dcf.get('current_price', 0):.2f}")
                report.append(f"  Intrinsic Value: ${dcf.get('intrinsic_value', 0):.2f}")
                margin = dcf.get('margin_of_safety')
                if margin:
                    report.append(f"  Margin of Safety: {format_percentage(margin)}")
                    if margin > 0:
                        report.append("  → Stock appears UNDERVALUED")
                    else:
                        report.append("  → Stock appears OVERVALUED")
            
            # Interpretations
            if self.fundamental:
                report.append("\nKey Insights:")
                for interp in self.fundamental.interpret_ratios():
                    report.append(f"  • {interp}")
        
        # Technical Analysis Summary
        if self.report_data.get('technical'):
            report.append("\n" + "─" * 40)
            report.append("TECHNICAL ANALYSIS")
            report.append("─" * 40)
            
            tech = self.report_data['technical']
            price_info = tech.get('price_info', {})
            
            report.append(f"\nCurrent Price: ${price_info.get('current_price', 0):.2f}")
            report.append(f"52-Week Range: ${price_info.get('52w_low', 0):.2f} - ${price_info.get('52w_high', 0):.2f}")
            report.append(f"1-Day Change: {format_percentage(price_info.get('price_change_1d'))}")
            report.append(f"1-Month Change: {format_percentage(price_info.get('price_change_1m'))}")
            
            # Trend
            trend = tech.get('trend_analysis', {})
            report.append(f"\nTrend: {trend.get('trend', 'N/A')}")
            report.append(f"Volatility: {trend.get('volatility', 0):.1f}% ({trend.get('volatility_assessment', 'N/A')})")
            
            # Signals
            signals = tech.get('signals', {})
            report.append("\nTechnical Signals:")
            for indicator, data in signals.items():
                report.append(f"  {indicator.upper()}: {data.get('signal', 'N/A')} - {data.get('interpretation', '')[:50]}")
        
        # Sentiment Analysis Summary
        if self.report_data.get('sentiment'):
            report.append("\n" + "─" * 40)
            report.append("SENTIMENT ANALYSIS")
            report.append("─" * 40)
            
            sent = self.report_data['sentiment']
            agg = sent.get('aggregate', {})
            
            report.append(f"\nOverall Sentiment: {agg.get('overall_sentiment', 'N/A')}")
            report.append(f"Sentiment Score: {agg.get('sentiment_score', 0):.1f}")
            report.append(f"Articles Analyzed: {agg.get('total_articles', 0)}")
            report.append(f"  Positive: {agg.get('positive_count', 0)} | Neutral: {agg.get('neutral_count', 0)} | Negative: {agg.get('negative_count', 0)}")
            
            trend = sent.get('trend', {})
            report.append(f"Sentiment Trend: {trend.get('trend', 'N/A')}")
            
            # Top Headlines
            top_pos = sent.get('top_positive', [])
            if top_pos:
                report.append("\nTop Positive News:")
                for article in top_pos[:3]:
                    report.append(f"  + {article['title'][:70]}...")
            
            top_neg = sent.get('top_negative', [])
            if top_neg:
                report.append("\nTop Negative News:")
                for article in top_neg[:3]:
                    report.append(f"  - {article['title'][:70]}...")
            
            # Interpretations
            if self.sentiment:
                report.append("\nKey Insights:")
                for interp in self.sentiment.interpret_sentiment():
                    report.append(f"  • {interp}")
        
        # Disclaimer
        report.append("\n" + "=" * 80)
        report.append("DISCLAIMER")
        report.append("=" * 80)
        report.append("This report is for informational purposes only and should not be")
        report.append("considered as financial advice. Always conduct your own research")
        report.append("and consult with a qualified financial advisor before making")
        report.append("investment decisions.")
        report.append("=" * 80)
        
        return "\n".join(report)
    
    def save_report(self, filename=None):
        """Save the report to a file."""
        if filename is None:
            filename = f"{self.ticker}_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        
        report = self.generate_text_report()
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"Report saved to {filename}")
        return filename
    
    def save_chart(self, filename=None):
        """Save the price chart to an HTML file."""
        if filename is None:
            filename = f"{self.ticker}_chart_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        
        fig = self.create_price_chart()
        if fig:
            fig.write_html(filename)
            print(f"Chart saved to {filename}")
            return filename
        return None


def generate_stock_report(ticker):
    """
    Main function to generate a comprehensive stock report.
    
    Args:
        ticker: Stock ticker symbol
        
    Returns:
        ReportGenerator object with complete analysis
    """
    generator = ReportGenerator(ticker)
    generator.run_analysis()
    return generator


if __name__ == "__main__":
    # Test with a sample ticker
    ticker = "AAPL"
    report = generate_stock_report(ticker)
    
    # Print text report
    print(report.generate_text_report())
    
    # Optionally save files
    # report.save_report()
    # report.save_chart()
