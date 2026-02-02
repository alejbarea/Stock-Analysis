"""
Sentiment Analysis Module

Performs sentiment analysis including:
- News article fetching from various sources
- Sentiment scoring using NLP
- Trend analysis of sentiment over time
"""
import requests
from bs4 import BeautifulSoup
from textblob import TextBlob
import yfinance as yf
from datetime import datetime, timedelta
import re


class SentimentAnalysis:
    """Class to perform sentiment analysis on stock news."""
    
    def __init__(self, ticker):
        """
        Initialize sentiment analysis for a stock.
        
        Args:
            ticker: Stock ticker symbol
        """
        self.ticker = ticker.upper()
        self.stock = yf.Ticker(self.ticker)
        self.news = []
        self.sentiment_scores = []
        
    def fetch_news_yfinance(self):
        """Fetch news from Yahoo Finance."""
        try:
            news = self.stock.news
            if news:
                for article in news:
                    self.news.append({
                        'title': article.get('title', ''),
                        'publisher': article.get('publisher', ''),
                        'link': article.get('link', ''),
                        'published': datetime.fromtimestamp(article.get('providerPublishTime', 0)),
                        'source': 'Yahoo Finance'
                    })
            return True
        except Exception as e:
            print(f"Error fetching news from Yahoo Finance: {e}")
            return False
    
    def fetch_news_finviz(self):
        """Fetch news from Finviz."""
        try:
            url = f"https://finviz.com/quote.ashx?t={self.ticker}"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                news_table = soup.find(id='news-table')
                
                if news_table:
                    rows = news_table.find_all('tr')
                    current_date = datetime.now()
                    
                    for row in rows[:15]:  # Limit to recent news
                        cells = row.find_all('td')
                        if len(cells) >= 2:
                            date_cell = cells[0].text.strip()
                            news_cell = cells[1]
                            
                            link = news_cell.find('a')
                            if link:
                                title = link.text.strip()
                                href = link.get('href', '')
                                
                                # Parse date
                                try:
                                    if 'Today' in date_cell:
                                        pub_date = current_date
                                    elif len(date_cell.split()) > 1:
                                        pub_date = datetime.strptime(date_cell.split()[0], '%b-%d-%y')
                                    else:
                                        pub_date = current_date
                                except:
                                    pub_date = current_date
                                
                                self.news.append({
                                    'title': title,
                                    'publisher': 'Finviz',
                                    'link': href,
                                    'published': pub_date,
                                    'source': 'Finviz'
                                })
            return True
        except Exception as e:
            print(f"Error fetching news from Finviz: {e}")
            return False
    
    def fetch_all_news(self):
        """Fetch news from all available sources."""
        self.news = []  # Reset news list
        self.fetch_news_yfinance()
        self.fetch_news_finviz()
        
        # Remove duplicates based on title similarity
        seen_titles = set()
        unique_news = []
        for article in self.news:
            title_lower = article['title'].lower()
            if title_lower not in seen_titles:
                seen_titles.add(title_lower)
                unique_news.append(article)
        
        self.news = unique_news
        return len(self.news) > 0
    
    def analyze_sentiment(self, text):
        """
        Analyze sentiment of a text using TextBlob.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dict with polarity and subjectivity scores
        """
        try:
            blob = TextBlob(text)
            return {
                'polarity': blob.sentiment.polarity,  # -1 to 1
                'subjectivity': blob.sentiment.subjectivity  # 0 to 1
            }
        except Exception as e:
            print(f"Error analyzing sentiment: {e}")
            return {'polarity': 0, 'subjectivity': 0}
    
    def classify_sentiment(self, polarity):
        """
        Classify sentiment based on polarity score.
        
        Args:
            polarity: Polarity score (-1 to 1)
            
        Returns:
            Sentiment classification string
        """
        if polarity > 0.3:
            return 'Very Positive'
        elif polarity > 0.1:
            return 'Positive'
        elif polarity > -0.1:
            return 'Neutral'
        elif polarity > -0.3:
            return 'Negative'
        else:
            return 'Very Negative'
    
    def analyze_news_sentiment(self):
        """Analyze sentiment for all fetched news articles."""
        self.sentiment_scores = []
        
        for article in self.news:
            title = article.get('title', '')
            sentiment = self.analyze_sentiment(title)
            
            self.sentiment_scores.append({
                'title': title,
                'published': article.get('published'),
                'source': article.get('source'),
                'link': article.get('link'),
                'polarity': sentiment['polarity'],
                'subjectivity': sentiment['subjectivity'],
                'classification': self.classify_sentiment(sentiment['polarity'])
            })
        
        return self.sentiment_scores
    
    def get_aggregate_sentiment(self):
        """Calculate aggregate sentiment metrics."""
        if not self.sentiment_scores:
            self.analyze_news_sentiment()
        
        if not self.sentiment_scores:
            return {
                'average_polarity': 0,
                'average_subjectivity': 0,
                'overall_sentiment': 'No Data',
                'positive_count': 0,
                'negative_count': 0,
                'neutral_count': 0,
                'total_articles': 0
            }
        
        polarities = [s['polarity'] for s in self.sentiment_scores]
        subjectivities = [s['subjectivity'] for s in self.sentiment_scores]
        
        avg_polarity = sum(polarities) / len(polarities)
        avg_subjectivity = sum(subjectivities) / len(subjectivities)
        
        positive = sum(1 for p in polarities if p > 0.1)
        negative = sum(1 for p in polarities if p < -0.1)
        neutral = len(polarities) - positive - negative
        
        return {
            'average_polarity': avg_polarity,
            'average_subjectivity': avg_subjectivity,
            'overall_sentiment': self.classify_sentiment(avg_polarity),
            'positive_count': positive,
            'negative_count': negative,
            'neutral_count': neutral,
            'total_articles': len(self.sentiment_scores),
            'sentiment_score': avg_polarity * 100  # Scale to -100 to 100
        }
    
    def get_recent_sentiment_trend(self, days=7):
        """
        Analyze sentiment trend over recent days.
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Dict with sentiment trend information
        """
        if not self.sentiment_scores:
            self.analyze_news_sentiment()
        
        cutoff_date = datetime.now() - timedelta(days=days)
        recent_scores = [
            s for s in self.sentiment_scores 
            if s.get('published') and s['published'] >= cutoff_date
        ]
        
        if not recent_scores:
            return {'trend': 'No recent data', 'change': 0}
        
        # Compare first half to second half
        mid = len(recent_scores) // 2
        if mid == 0:
            return {'trend': 'Insufficient data', 'change': 0}
        
        first_half_avg = sum(s['polarity'] for s in recent_scores[:mid]) / mid
        second_half_avg = sum(s['polarity'] for s in recent_scores[mid:]) / (len(recent_scores) - mid)
        
        change = second_half_avg - first_half_avg
        
        if change > 0.1:
            trend = 'Improving'
        elif change < -0.1:
            trend = 'Declining'
        else:
            trend = 'Stable'
        
        return {
            'trend': trend,
            'change': change,
            'recent_average': second_half_avg
        }
    
    def get_top_headlines(self, n=5, sentiment_type=None):
        """
        Get top headlines, optionally filtered by sentiment.
        
        Args:
            n: Number of headlines to return
            sentiment_type: 'positive', 'negative', or None for all
            
        Returns:
            List of headline dictionaries
        """
        if not self.sentiment_scores:
            self.analyze_news_sentiment()
        
        scores = self.sentiment_scores.copy()
        
        if sentiment_type == 'positive':
            scores = [s for s in scores if s['polarity'] > 0.1]
            scores.sort(key=lambda x: x['polarity'], reverse=True)
        elif sentiment_type == 'negative':
            scores = [s for s in scores if s['polarity'] < -0.1]
            scores.sort(key=lambda x: x['polarity'])
        else:
            # Sort by absolute impact
            scores.sort(key=lambda x: abs(x['polarity']), reverse=True)
        
        return scores[:n]
    
    def get_sentiment_summary(self):
        """Get complete sentiment analysis summary."""
        self.fetch_all_news()
        self.analyze_news_sentiment()
        
        return {
            'aggregate': self.get_aggregate_sentiment(),
            'trend': self.get_recent_sentiment_trend(),
            'top_positive': self.get_top_headlines(3, 'positive'),
            'top_negative': self.get_top_headlines(3, 'negative'),
            'all_news': self.sentiment_scores
        }
    
    def interpret_sentiment(self):
        """Provide interpretation of sentiment analysis."""
        aggregate = self.get_aggregate_sentiment()
        trend = self.get_recent_sentiment_trend()
        
        interpretations = []
        
        # Overall sentiment interpretation
        score = aggregate['sentiment_score']
        if score > 20:
            interpretations.append(f"Strong positive sentiment ({score:.1f}): News coverage is predominantly bullish")
        elif score > 5:
            interpretations.append(f"Mildly positive sentiment ({score:.1f}): News coverage leans slightly bullish")
        elif score > -5:
            interpretations.append(f"Neutral sentiment ({score:.1f}): News coverage is balanced")
        elif score > -20:
            interpretations.append(f"Mildly negative sentiment ({score:.1f}): News coverage leans slightly bearish")
        else:
            interpretations.append(f"Strong negative sentiment ({score:.1f}): News coverage is predominantly bearish")
        
        # News volume interpretation
        total = aggregate['total_articles']
        if total > 20:
            interpretations.append(f"High news volume ({total} articles): Stock is receiving significant media attention")
        elif total > 10:
            interpretations.append(f"Moderate news volume ({total} articles): Normal media coverage")
        elif total > 0:
            interpretations.append(f"Low news volume ({total} articles): Limited recent news coverage")
        else:
            interpretations.append("No recent news found for this stock")
        
        # Trend interpretation
        if trend['trend'] == 'Improving':
            interpretations.append("Sentiment trend is improving: Recent news is more positive than earlier")
        elif trend['trend'] == 'Declining':
            interpretations.append("Sentiment trend is declining: Recent news is more negative than earlier")
        else:
            interpretations.append("Sentiment trend is stable: Consistent sentiment in recent coverage")
        
        return interpretations


def analyze_stock_sentiment(ticker):
    """
    Main function to perform sentiment analysis.
    
    Args:
        ticker: Stock ticker symbol
        
    Returns:
        SentimentAnalysis object with all data
    """
    analysis = SentimentAnalysis(ticker)
    analysis.fetch_all_news()
    analysis.analyze_news_sentiment()
    
    return analysis


if __name__ == "__main__":
    # Test with a sample ticker
    ticker = "AAPL"
    analysis = analyze_stock_sentiment(ticker)
    
    summary = analysis.get_sentiment_summary()
    
    print(f"\n=== Sentiment Analysis for {ticker} ===\n")
    
    agg = summary['aggregate']
    print(f"Overall Sentiment: {agg['overall_sentiment']}")
    print(f"Sentiment Score: {agg['sentiment_score']:.2f}")
    print(f"Total Articles Analyzed: {agg['total_articles']}")
    print(f"Positive: {agg['positive_count']} | Neutral: {agg['neutral_count']} | Negative: {agg['negative_count']}")
    
    print("\n--- Sentiment Trend ---")
    print(f"Trend: {summary['trend']['trend']}")
    
    print("\n--- Top Positive Headlines ---")
    for headline in summary['top_positive']:
        print(f"  [{headline['classification']}] {headline['title'][:60]}...")
    
    print("\n--- Top Negative Headlines ---")
    for headline in summary['top_negative']:
        print(f"  [{headline['classification']}] {headline['title'][:60]}...")
    
    print("\n--- Interpretations ---")
    for interp in analysis.interpret_sentiment():
        print(f"• {interp}")
