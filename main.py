"""
Stock Analysis Application

A comprehensive Python tool for stock analysis that performs:
- Fundamental Analysis (financial ratios, DCF valuation)
- Technical Analysis (RSI, MACD, moving averages, Bollinger bands)
- Sentiment Analysis (news sentiment scoring)
- Generates comprehensive investment reports

Usage:
    python main.py                    # Interactive mode
    python main.py AAPL               # Analyze Apple stock
    python main.py AAPL --save        # Save report to file
    python main.py AAPL --chart       # Save price chart
"""
import sys
import argparse
from utils import validate_ticker
from report_generator import ReportGenerator


def print_banner():
    """Print application banner."""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                    STOCK ANALYSIS TOOL                       ║
║         Fundamental | Technical | Sentiment Analysis         ║
╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)


def get_ticker_interactive():
    """Get ticker symbol from user input."""
    while True:
        ticker = input("\nEnter stock ticker symbol (e.g., AAPL, MSFT, GOOGL): ").strip()
        validated = validate_ticker(ticker)
        
        if validated:
            return validated
        else:
            print("Invalid ticker symbol. Please enter a valid stock ticker.")


def main():
    """Main entry point for the stock analysis application."""
    parser = argparse.ArgumentParser(
        description='Comprehensive Stock Analysis Tool',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                  Interactive mode
  python main.py AAPL             Analyze Apple Inc.
  python main.py MSFT --save      Analyze Microsoft and save report
  python main.py GOOGL --chart    Analyze Google and save chart
  python main.py TSLA --all       Full analysis with all outputs
        """
    )
    
    parser.add_argument(
        'ticker',
        nargs='?',
        help='Stock ticker symbol (e.g., AAPL, MSFT, GOOGL)'
    )
    
    parser.add_argument(
        '--save', '-s',
        action='store_true',
        help='Save the analysis report to a text file'
    )
    
    parser.add_argument(
        '--chart', '-c',
        action='store_true',
        help='Save the price chart to an HTML file'
    )
    
    parser.add_argument(
        '--all', '-a',
        action='store_true',
        help='Save both report and chart'
    )
    
    parser.add_argument(
        '--output', '-o',
        help='Output directory for saved files (default: current directory)'
    )
    
    args = parser.parse_args()
    
    # Print banner
    print_banner()
    
    # Get ticker
    if args.ticker:
        ticker = validate_ticker(args.ticker)
        if not ticker:
            print(f"Error: Invalid ticker symbol '{args.ticker}'")
            sys.exit(1)
    else:
        ticker = get_ticker_interactive()
    
    print(f"\nAnalyzing {ticker}...")
    print("-" * 50)
    
    try:
        # Run analysis
        report_gen = ReportGenerator(ticker)
        report_gen.run_analysis()
        
        # Generate and print report
        report = report_gen.generate_text_report()
        print("\n" + report)
        
        # Save files if requested
        if args.save or args.all:
            output_dir = args.output or "."
            filename = f"{output_dir}/{ticker}_analysis_report.txt"
            report_gen.save_report(filename)
        
        if args.chart or args.all:
            output_dir = args.output or "."
            filename = f"{output_dir}/{ticker}_price_chart.html"
            saved = report_gen.save_chart(filename)
            if saved:
                print(f"\nTip: Open {filename} in a browser to view interactive chart")
        
        # Interactive continuation
        if not args.ticker:  # Only in interactive mode
            while True:
                print("\n" + "=" * 50)
                choice = input("\nOptions:\n"
                              "  1. Analyze another stock\n"
                              "  2. Save current report\n"
                              "  3. Save price chart\n"
                              "  4. Exit\n"
                              "\nEnter choice (1-4): ").strip()
                
                if choice == '1':
                    ticker = get_ticker_interactive()
                    print(f"\nAnalyzing {ticker}...")
                    report_gen = ReportGenerator(ticker)
                    report_gen.run_analysis()
                    print("\n" + report_gen.generate_text_report())
                
                elif choice == '2':
                    filename = report_gen.save_report()
                    print(f"Report saved to {filename}")
                
                elif choice == '3':
                    filename = report_gen.save_chart()
                    if filename:
                        print(f"Chart saved to {filename}")
                
                elif choice == '4':
                    print("\nThank you for using Stock Analysis Tool!")
                    break
                
                else:
                    print("Invalid choice. Please enter 1-4.")
    
    except KeyboardInterrupt:
        print("\n\nAnalysis interrupted by user.")
        sys.exit(0)
    
    except Exception as e:
        print(f"\nError during analysis: {e}")
        print("Please check if the ticker symbol is valid and try again.")
        sys.exit(1)


if __name__ == "__main__":
    main()
