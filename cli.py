#!/usr/bin/env python3
"""
Risian CLI - Command Line Interface for Agentic Actuarial Analysis
"""
import argparse
import sys
import os
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(
        description='Risian - Agentic AI for Actuarial Analysis',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli.py analyze                          # Use default data/claims.csv
  python cli.py analyze --data custom_data.csv  # Use custom data file
  python cli.py analyze --mock                   # Run without OpenAI API
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Analyze command
    analyze_parser = subparsers.add_parser('analyze', help='Run actuarial analysis')
    analyze_parser.add_argument(
        '--data', 
        default='data/claims.csv',
        help='Path to claims data CSV file (default: data/claims.csv)'
    )
    analyze_parser.add_argument(
        '--mock',
        action='store_true',
        help='Run in mock mode without OpenAI API calls'
    )
    
    # Info command
    info_parser = subparsers.add_parser('info', help='Show system information')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    if args.command == 'info':
        show_info()
    elif args.command == 'analyze':
        run_analysis(args.data, args.mock)

def show_info():
    """Show system information"""
    print("🔍 RISIAN SYSTEM INFORMATION")
    print("=" * 40)
    print(f"Python version: {sys.version}")
    print(f"Working directory: {os.getcwd()}")
    
    # Check for data file
    data_file = Path("data/claims.csv")
    if data_file.exists():
        print(f"✅ Sample data available: {data_file}")
    else:
        print(f"❌ Sample data missing: {data_file}")
    
    # Check for outputs directory
    outputs_dir = Path("outputs")
    if outputs_dir.exists():
        output_files = list(outputs_dir.glob("*"))
        print(f"📁 Output directory: {len(output_files)} files")
    else:
        print("📁 Output directory: Not created yet")
    
    # Check for OpenAI API key
    if os.getenv("OPENAI_API_KEY"):
        print("🤖 OpenAI API: Available")
    else:
        print("🤖 OpenAI API: Not configured (will use rule-based fallback)")
    
    print("=" * 40)

def run_analysis(data_path, mock_mode):
    """Run the actuarial analysis"""
    if mock_mode:
        os.environ.pop("OPENAI_API_KEY", None)
        print("🎭 Running in mock mode (no OpenAI API calls)")
    
    if not Path(data_path).exists():
        print(f"❌ Error: Data file not found: {data_path}")
        print("💡 Make sure the file exists or use --data to specify a different file")
        return 1
    
    try:
        from src.agent import run_pipeline
        results = run_pipeline(data_path)
        
        print(f"\n✨ ANALYSIS SUMMARY")
        print(f"Total Reserves: ${results['total_reserves']:,.0f}")
        print(f"Files generated in outputs/ directory")
        return 0
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("💡 Make sure you're in the project directory and dependencies are installed")
        return 1
    except Exception as e:
        print(f"❌ Analysis failed: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())