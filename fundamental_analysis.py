"""
Fundamental Analysis Module

Performs financial analysis including:
- Financial statements retrieval
- Financial ratios calculation
- Company valuation (DCF model)
"""
import yfinance as yf
import pandas as pd
import numpy as np
from utils import safe_divide, format_large_number, format_percentage, format_ratio, calculate_cagr


class FundamentalAnalysis:
    """Class to perform fundamental analysis on a stock."""
    
    def __init__(self, ticker):
        """
        Initialize fundamental analysis for a stock.
        
        Args:
            ticker: Stock ticker symbol
        """
        self.ticker = ticker.upper()
        self.stock = yf.Ticker(self.ticker)
        self.info = {}
        self.financials = {}
        self.ratios = {}
        self.valuation = {}
        
    def fetch_data(self):
        """Fetch all necessary data for fundamental analysis."""
        try:
            self.info = self.stock.info
            self.financials = {
                'income_statement': self.stock.income_stmt,
                'balance_sheet': self.stock.balance_sheet,
                'cash_flow': self.stock.cashflow
            }
            return True
        except Exception as e:
            print(f"Error fetching data for {self.ticker}: {e}")
            return False
    
    def get_company_info(self):
        """Get basic company information."""
        return {
            'name': self.info.get('longName', 'N/A'),
            'sector': self.info.get('sector', 'N/A'),
            'industry': self.info.get('industry', 'N/A'),
            'country': self.info.get('country', 'N/A'),
            'website': self.info.get('website', 'N/A'),
            'employees': self.info.get('fullTimeEmployees', 'N/A'),
            'description': self.info.get('longBusinessSummary', 'N/A'),
            'market_cap': self.info.get('marketCap', None),
            'enterprise_value': self.info.get('enterpriseValue', None)
        }
    
    def calculate_profitability_ratios(self):
        """Calculate profitability ratios."""
        income_stmt = self.financials.get('income_statement')
        balance_sheet = self.financials.get('balance_sheet')
        
        if income_stmt is None or income_stmt.empty:
            return {}
        
        # Get the most recent data (first column)
        try:
            total_revenue = income_stmt.loc['Total Revenue'].iloc[0] if 'Total Revenue' in income_stmt.index else None
            gross_profit = income_stmt.loc['Gross Profit'].iloc[0] if 'Gross Profit' in income_stmt.index else None
            operating_income = income_stmt.loc['Operating Income'].iloc[0] if 'Operating Income' in income_stmt.index else None
            net_income = income_stmt.loc['Net Income'].iloc[0] if 'Net Income' in income_stmt.index else None
            
            # Get balance sheet items for ROE and ROA
            total_assets = None
            total_equity = None
            if balance_sheet is not None and not balance_sheet.empty:
                total_assets = balance_sheet.loc['Total Assets'].iloc[0] if 'Total Assets' in balance_sheet.index else None
                total_equity = balance_sheet.loc['Stockholders Equity'].iloc[0] if 'Stockholders Equity' in balance_sheet.index else None
            
            ratios = {
                'gross_margin': safe_divide(gross_profit, total_revenue),
                'operating_margin': safe_divide(operating_income, total_revenue),
                'net_margin': safe_divide(net_income, total_revenue),
                'roe': safe_divide(net_income, total_equity),
                'roa': safe_divide(net_income, total_assets)
            }
            
            return ratios
        except Exception as e:
            print(f"Error calculating profitability ratios: {e}")
            return {}
    
    def calculate_liquidity_ratios(self):
        """Calculate liquidity ratios."""
        balance_sheet = self.financials.get('balance_sheet')
        
        if balance_sheet is None or balance_sheet.empty:
            return {}
        
        try:
            current_assets = balance_sheet.loc['Current Assets'].iloc[0] if 'Current Assets' in balance_sheet.index else None
            current_liabilities = balance_sheet.loc['Current Liabilities'].iloc[0] if 'Current Liabilities' in balance_sheet.index else None
            inventory = balance_sheet.loc['Inventory'].iloc[0] if 'Inventory' in balance_sheet.index else 0
            cash = balance_sheet.loc['Cash And Cash Equivalents'].iloc[0] if 'Cash And Cash Equivalents' in balance_sheet.index else None
            
            ratios = {
                'current_ratio': safe_divide(current_assets, current_liabilities),
                'quick_ratio': safe_divide((current_assets - (inventory or 0)), current_liabilities),
                'cash_ratio': safe_divide(cash, current_liabilities)
            }
            
            return ratios
        except Exception as e:
            print(f"Error calculating liquidity ratios: {e}")
            return {}
    
    def calculate_leverage_ratios(self):
        """Calculate leverage/debt ratios."""
        balance_sheet = self.financials.get('balance_sheet')
        income_stmt = self.financials.get('income_statement')
        
        if balance_sheet is None or balance_sheet.empty:
            return {}
        
        try:
            total_debt = balance_sheet.loc['Total Debt'].iloc[0] if 'Total Debt' in balance_sheet.index else None
            total_assets = balance_sheet.loc['Total Assets'].iloc[0] if 'Total Assets' in balance_sheet.index else None
            total_equity = balance_sheet.loc['Stockholders Equity'].iloc[0] if 'Stockholders Equity' in balance_sheet.index else None
            
            # Get EBIT for interest coverage
            ebit = None
            interest_expense = None
            if income_stmt is not None and not income_stmt.empty:
                ebit = income_stmt.loc['EBIT'].iloc[0] if 'EBIT' in income_stmt.index else None
                interest_expense = income_stmt.loc['Interest Expense'].iloc[0] if 'Interest Expense' in income_stmt.index else None
            
            ratios = {
                'debt_to_equity': safe_divide(total_debt, total_equity),
                'debt_to_assets': safe_divide(total_debt, total_assets),
                'interest_coverage': safe_divide(ebit, abs(interest_expense) if interest_expense else None)
            }
            
            return ratios
        except Exception as e:
            print(f"Error calculating leverage ratios: {e}")
            return {}
    
    def calculate_valuation_ratios(self):
        """Calculate valuation ratios."""
        try:
            pe_ratio = self.info.get('trailingPE')
            forward_pe = self.info.get('forwardPE')
            pb_ratio = self.info.get('priceToBook')
            ps_ratio = self.info.get('priceToSalesTrailing12Months')
            peg_ratio = self.info.get('pegRatio')
            ev_ebitda = self.info.get('enterpriseToEbitda')
            ev_revenue = self.info.get('enterpriseToRevenue')
            
            ratios = {
                'pe_ratio': pe_ratio,
                'forward_pe': forward_pe,
                'pb_ratio': pb_ratio,
                'ps_ratio': ps_ratio,
                'peg_ratio': peg_ratio,
                'ev_to_ebitda': ev_ebitda,
                'ev_to_revenue': ev_revenue
            }
            
            return ratios
        except Exception as e:
            print(f"Error calculating valuation ratios: {e}")
            return {}
    
    def calculate_dcf_valuation(self, growth_rate=0.10, discount_rate=0.10, terminal_growth=0.03, projection_years=5):
        """
        Calculate intrinsic value using DCF model.
        
        Args:
            growth_rate: Expected annual growth rate for FCF
            discount_rate: Discount rate (WACC)
            terminal_growth: Terminal growth rate
            projection_years: Number of years to project
            
        Returns:
            Dict with DCF valuation results
        """
        cash_flow = self.financials.get('cash_flow')
        
        if cash_flow is None or cash_flow.empty:
            return {'error': 'Cash flow data not available'}
        
        try:
            # Get Free Cash Flow (Operating Cash Flow - CapEx)
            operating_cf = cash_flow.loc['Operating Cash Flow'].iloc[0] if 'Operating Cash Flow' in cash_flow.index else None
            capex = cash_flow.loc['Capital Expenditure'].iloc[0] if 'Capital Expenditure' in cash_flow.index else 0
            
            if operating_cf is None:
                return {'error': 'Operating cash flow not available'}
            
            fcf = operating_cf + capex  # capex is typically negative
            
            if fcf <= 0:
                return {'error': 'Negative free cash flow, DCF not applicable'}
            
            # Project future FCFs
            projected_fcf = []
            for year in range(1, projection_years + 1):
                future_fcf = fcf * ((1 + growth_rate) ** year)
                discounted_fcf = future_fcf / ((1 + discount_rate) ** year)
                projected_fcf.append(discounted_fcf)
            
            # Terminal Value
            terminal_fcf = fcf * ((1 + growth_rate) ** projection_years) * (1 + terminal_growth)
            terminal_value = terminal_fcf / (discount_rate - terminal_growth)
            discounted_terminal = terminal_value / ((1 + discount_rate) ** projection_years)
            
            # Enterprise Value
            enterprise_value = sum(projected_fcf) + discounted_terminal
            
            # Get shares outstanding
            shares_outstanding = self.info.get('sharesOutstanding', 1)
            
            # Calculate intrinsic value per share
            # Adjust for net debt (total debt - cash)
            balance_sheet = self.financials.get('balance_sheet')
            net_debt = 0
            if balance_sheet is not None and not balance_sheet.empty:
                total_debt = balance_sheet.loc['Total Debt'].iloc[0] if 'Total Debt' in balance_sheet.index else 0
                cash = balance_sheet.loc['Cash And Cash Equivalents'].iloc[0] if 'Cash And Cash Equivalents' in balance_sheet.index else 0
                net_debt = (total_debt or 0) - (cash or 0)
            
            equity_value = enterprise_value - net_debt
            intrinsic_value = equity_value / shares_outstanding
            
            current_price = self.info.get('currentPrice', 0)
            margin_of_safety = safe_divide((intrinsic_value - current_price), intrinsic_value)
            
            return {
                'current_fcf': fcf,
                'enterprise_value': enterprise_value,
                'equity_value': equity_value,
                'intrinsic_value': intrinsic_value,
                'current_price': current_price,
                'margin_of_safety': margin_of_safety,
                'assumptions': {
                    'growth_rate': growth_rate,
                    'discount_rate': discount_rate,
                    'terminal_growth': terminal_growth,
                    'projection_years': projection_years
                }
            }
        except Exception as e:
            return {'error': f'DCF calculation error: {e}'}
    
    def get_all_ratios(self):
        """Get all financial ratios."""
        self.ratios = {
            'profitability': self.calculate_profitability_ratios(),
            'liquidity': self.calculate_liquidity_ratios(),
            'leverage': self.calculate_leverage_ratios(),
            'valuation': self.calculate_valuation_ratios()
        }
        return self.ratios
    
    def get_financial_summary(self):
        """Get a summary of key financial metrics."""
        ratios = self.get_all_ratios()
        dcf = self.calculate_dcf_valuation()
        
        summary = {
            'company_info': self.get_company_info(),
            'ratios': ratios,
            'dcf_valuation': dcf
        }
        
        return summary
    
    def interpret_ratios(self):
        """Provide interpretation of financial ratios."""
        ratios = self.ratios if self.ratios else self.get_all_ratios()
        interpretations = []
        
        # Profitability interpretation
        prof = ratios.get('profitability', {})
        if prof.get('roe'):
            roe = prof['roe']
            if roe > 0.15:
                interpretations.append(f"Strong ROE ({format_percentage(roe)}): Excellent return on shareholder equity")
            elif roe > 0.10:
                interpretations.append(f"Moderate ROE ({format_percentage(roe)}): Acceptable return on equity")
            else:
                interpretations.append(f"Low ROE ({format_percentage(roe)}): Below average return on equity")
        
        # Liquidity interpretation
        liq = ratios.get('liquidity', {})
        if liq.get('current_ratio'):
            cr = liq['current_ratio']
            if cr > 2:
                interpretations.append(f"Strong liquidity (Current Ratio: {format_ratio(cr)}): Company can easily meet short-term obligations")
            elif cr > 1:
                interpretations.append(f"Adequate liquidity (Current Ratio: {format_ratio(cr)}): Company can meet short-term obligations")
            else:
                interpretations.append(f"Weak liquidity (Current Ratio: {format_ratio(cr)}): Potential difficulty meeting short-term obligations")
        
        # Leverage interpretation
        lev = ratios.get('leverage', {})
        if lev.get('debt_to_equity'):
            de = lev['debt_to_equity']
            if de < 0.5:
                interpretations.append(f"Conservative leverage (D/E: {format_ratio(de)}): Low debt relative to equity")
            elif de < 1.5:
                interpretations.append(f"Moderate leverage (D/E: {format_ratio(de)}): Balanced debt structure")
            else:
                interpretations.append(f"High leverage (D/E: {format_ratio(de)}): Significant debt burden")
        
        # Valuation interpretation
        val = ratios.get('valuation', {})
        if val.get('pe_ratio'):
            pe = val['pe_ratio']
            if pe < 15:
                interpretations.append(f"Low P/E ({format_ratio(pe)}): Potentially undervalued or low growth expectations")
            elif pe < 25:
                interpretations.append(f"Moderate P/E ({format_ratio(pe)}): Fairly valued")
            else:
                interpretations.append(f"High P/E ({format_ratio(pe)}): High growth expectations or potentially overvalued")
        
        return interpretations


def analyze_stock_fundamentals(ticker):
    """
    Main function to perform fundamental analysis.
    
    Args:
        ticker: Stock ticker symbol
        
    Returns:
        FundamentalAnalysis object with all data
    """
    analysis = FundamentalAnalysis(ticker)
    
    if not analysis.fetch_data():
        print(f"Failed to fetch data for {ticker}")
        return None
    
    return analysis


if __name__ == "__main__":
    # Test with a sample ticker
    ticker = "AAPL"
    analysis = analyze_stock_fundamentals(ticker)
    
    if analysis:
        summary = analysis.get_financial_summary()
        print(f"\n=== Fundamental Analysis for {ticker} ===\n")
        print(f"Company: {summary['company_info']['name']}")
        print(f"Sector: {summary['company_info']['sector']}")
        print(f"Market Cap: {format_large_number(summary['company_info']['market_cap'])}")
        
        print("\n--- Key Ratios ---")
        for category, metrics in summary['ratios'].items():
            print(f"\n{category.upper()}:")
            for metric, value in metrics.items():
                if value is not None:
                    if 'margin' in metric or 'roe' in metric or 'roa' in metric:
                        print(f"  {metric}: {format_percentage(value)}")
                    else:
                        print(f"  {metric}: {format_ratio(value)}")
        
        print("\n--- Interpretations ---")
        for interp in analysis.interpret_ratios():
            print(f"• {interp}")
